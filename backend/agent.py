import os
import time
import traceback as _tb
import xml.etree.ElementTree as ET
from pathlib import Path

import requests
from dotenv import load_dotenv
from sqlalchemy import create_engine, text as sa_text

load_dotenv(dotenv_path=Path(__file__).parent.parent / ".env", override=True)

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_pinecone import PineconeVectorStore
from langchain_core.tools import Tool
from langchain_core.tools.retriever import create_retriever_tool
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_community.tools import DuckDuckGoSearchRun, WikipediaQueryRun
from langchain_community.utilities import WikipediaAPIWrapper, SQLDatabase
from langchain_classic.agents import create_tool_calling_agent, AgentExecutor

TOOL_LABELS: dict[str, str] = {
    "insurance_policy_search": "Policy Documents",
    "sql_database": "Database",
    "duckduckgo_search": "Web Search",
    "wikipedia": "Wikipedia",
    "arxiv": "Research Papers",
}

ALWAYS_INCLUDE = {"name"}
FIELD_KEYWORDS: dict[str, list[str]] = {
    "email":   ["email", "mail"],
    "phone":   ["phone", "number", "contact"],
    "address": ["address", "location", "where"],
    "status":  ["status", "active", "inactive"],
}

_agent_executor: AgentExecutor | None = None
_active_tools: list[Tool] = []

_DB_PATH = Path(__file__).parent.parent / "data" / "combined.db"
_db_engine = create_engine(f"sqlite:///{_DB_PATH}")


def _execute_sql(raw_sql: str) -> str:
    with _db_engine.connect() as conn:
        res = conn.execute(sa_text(raw_sql))
        rows = res.fetchall()
        if not rows:
            return "No rows returned."
        cols = list(res.keys())
        return "\n".join(str(dict(zip(cols, row))) for row in rows)


def _search_arxiv(query: str) -> str:
    ns = {"atom": "http://www.w3.org/2005/Atom"}
    params = {
        "search_query": f"all:{query}",
        "max_results": 3,
        "sortBy": "submittedDate",
        "sortOrder": "descending",
    }
    try:
        resp = requests.get(
            "https://export.arxiv.org/api/query",
            params=params,
            timeout=15,
        )
        resp.raise_for_status()
        root = ET.fromstring(resp.text)
        entries = root.findall("atom:entry", ns)
        if not entries:
            return "No results found on Arxiv for this query."
        results = []
        for entry in entries:
            title = entry.findtext("atom:title", "", ns).strip()
            summary = entry.findtext("atom:summary", "", ns).strip()[:600]
            date = entry.findtext("atom:published", "", ns)[:10]
            authors = [
                a.findtext("atom:name", "", ns)
                for a in entry.findall("atom:author", ns)
            ]
            results.append(
                f"Title: {title}\nAuthors: {', '.join(authors[:3])}\n"
                f"Published: {date}\nSummary: {summary}"
            )
        return "\n\n".join(results)
    except Exception as e:
        return f"Arxiv search failed: {e}"


def _build_sql_tool(llm: ChatGoogleGenerativeAI) -> Tool:
    sql_db = SQLDatabase.from_uri(
        f"sqlite:///{_DB_PATH}",
        sample_rows_in_table_info=0,
    )
    schema = sql_db.get_table_info()

    def run_sql(question: str) -> str:
        try:
            q = question.strip()
            if q.upper().startswith(("SELECT", "WITH", "PRAGMA")):
                return _execute_sql(q)
            for attempt in range(3):
                try:
                    prompt = (
                        "You are a SQLite expert. Write a valid SQLite query to answer "
                        "the question. Return ONLY raw SQL, no markdown, no fences.\n\n"
                        f"Schema:\n{schema}\n\nQuestion: {q}\n\nSQLite query:"
                    )
                    response = llm.invoke(prompt)
                    content = response.content
                    if isinstance(content, list):
                        raw_sql = "".join(
                            b.get("text", "") if isinstance(b, dict) else str(b)
                            for b in content
                        ).strip()
                    else:
                        raw_sql = str(content).strip()
                    if "```" in raw_sql:
                        raw_sql = raw_sql.split("```")[1].lstrip("sql\n").strip()
                    return _execute_sql(raw_sql)
                except Exception as e:
                    if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
                        time.sleep(15 * (attempt + 1))
                    else:
                        raise
            return "Could not retrieve data. Please try again."
        except Exception:
            return "Could not retrieve data. Please try again."

    return Tool(
        name="sql_database",
        func=run_sql,
        description=(
            "Query the SQL database for user records (name, email, phone, "
            "address, active/inactive status) or Chinook music store data "
            "(artists, albums, tracks, genres, customers, invoices). "
            "Input must be a natural-language question."
        ),
    )


def build_agent() -> AgentExecutor:
    global _active_tools

    llm = ChatGoogleGenerativeAI(
        model=os.getenv("MODEL_NAME", "gemini-3.1-flash-lite"),
        temperature=0.2,
    )

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )
    vectorstore = PineconeVectorStore(
        index_name=os.getenv("PINECONE_INDEX_NAME", "rag-project"),
        embedding=embeddings,
    )
    retriever = vectorstore.as_retriever(search_kwargs={"k": 4})

    insurance_tool = create_retriever_tool(
        retriever,
        name="insurance_policy_search",
        description=(
            "Search the insurance policy documents. Use for any question about "
            "insurance coverage, claims, premiums, deductibles, or policy terms."
        ),
    )

    duckduckgo_tool = DuckDuckGoSearchRun(
        name="duckduckgo_search",
        description=(
            "Web search using DuckDuckGo. Use for current events, recent news, "
            "or general knowledge not in the policy documents."
        ),
    )

    wikipedia_tool = WikipediaQueryRun(
        api_wrapper=WikipediaAPIWrapper(top_k_results=2, doc_content_chars_max=2000),
        description=(
            "Wikipedia lookup for definitions, concepts, historical facts, "
            "or background knowledge about a topic."
        ),
    )

    arxiv_tool = Tool(
        name="arxiv",
        func=_search_arxiv,
        description=(
            "Search Arxiv for research papers. Use when the user asks about "
            "research, academic papers, or scientific topics."
        ),
    )

    sql_tool = _build_sql_tool(llm)

    _active_tools = [insurance_tool, duckduckgo_tool, wikipedia_tool, arxiv_tool, sql_tool]

    system_prompt = """You are OmniMind, an intelligent general-purpose AI assistant.

## Tool Routing Rules:
1. Insurance policies, coverage, claims, premiums, deductibles → use insurance_policy_search
2. User records, emails, phones, status, music store data → use sql_database
3. Current news, recent events, general web info → use duckduckgo_search
4. Definitions, concepts, background knowledge → use wikipedia
5. Research papers, scientific/academic content → use arxiv
6. Simple or casual questions → answer directly

## Behavior:
- Be helpful, clear, and professional.
- Never hallucinate policy details or database records.
- Only report what the tools return.
- Do not mention tool names or internal chain logic in your answer.
"""

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        MessagesPlaceholder("chat_history", optional=True),
        ("human", "{input}"),
        MessagesPlaceholder("agent_scratchpad"),
    ])

    agent = create_tool_calling_agent(llm, _active_tools, prompt)

    return AgentExecutor(
        agent=agent,
        tools=_active_tools,
        verbose=False,
        handle_parsing_errors=True,
        max_iterations=10,
        max_execution_time=120,
        return_intermediate_steps=True,
    )


def get_agent() -> AgentExecutor:
    global _agent_executor
    if _agent_executor is None:
        _agent_executor = build_agent()
    return _agent_executor


def get_active_tools() -> list[Tool]:
    get_agent()
    return _active_tools


def get_tool_label(internal_name: str | None) -> str | None:
    if not internal_name:
        return None
    return TOOL_LABELS.get(internal_name)


def filter_pii(rows: list[dict], question: str) -> list[dict]:
    q = question.lower()
    allowed = set(ALWAYS_INCLUDE)
    for field, keywords in FIELD_KEYWORDS.items():
        if any(kw in q for kw in keywords):
            allowed.add(field)
    allowed.update({"id"})
    return [{k: v for k, v in row.items() if k in allowed} for row in rows]
