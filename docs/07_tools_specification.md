# 07 — Tools Specification

Each tool below is registered with the `AgentExecutor`. The LLM reads its `name` + `description` to decide when to call it.

## 7.1 Tool Routing Decision Tree

```mermaid
flowchart TD
    Q[Incoming Query] --> C1{Insurance /<br/>policy / claim?}
    C1 -- Yes --> R1[insurance_policy_search]
    C1 -- No --> C2{Current events /<br/>news?}
    C2 -- Yes --> R2[duckduckgo_search]
    C2 -- No --> C3{Definition /<br/>concept?}
    C3 -- Yes --> R3[wikipedia]
    C3 -- No --> C4{Research /<br/>scientific?}
    C4 -- Yes --> R4[arxiv]
    C4 -- No --> C5{Structured data /<br/>records?}
    C5 -- Yes --> R5[sql_chain - Phase 2]
    C5 -- No --> R6[Answer from base LLM]
```

---

## 7.2 Tool: `insurance_policy_search` (RAG)

| Field | Value |
|-------|-------|
| **LangChain class** | `langchain.tools.retriever.create_retriever_tool` |
| **Underlying retriever** | `PineconeVectorStore.as_retriever(search_kwargs={"k": 4})` |
| **Embeddings** | `HuggingFaceEmbeddings("sentence-transformers/all-MiniLM-L6-v2")` |
| **Index** | `rag-project` (Pinecone, 384-dim, cosine) |
| **Input** | Natural-language question (string) |
| **Output** | Concatenated top-k chunks (text) |

**Description shown to the LLM:**
> Search the user's insurance policy documents. USE THIS FIRST for any question about insurance coverage, claims, premiums, deductibles, policy terms, exclusions, or conditions. Input should be a natural-language question.

**Example queries that should hit this tool:**
- "What does my policy say about hospitalization?"
- "Are pre-existing conditions covered?"
- "How do I file a claim?"
- "What is the deductible for outpatient services?"

---

## 7.3 Tool: `duckduckgo_search`

| Field | Value |
|-------|-------|
| **LangChain class** | `langchain_community.tools.DuckDuckGoSearchRun` |
| **API key required?** | No |
| **Input** | Search query (string) |
| **Output** | Top web snippets (text) |

**Description:**
> Free web search using DuckDuckGo. Use for current events, recent news, or any general-knowledge question not covered by the insurance documents.

**Example queries:**
- "Latest news on AI regulation"
- "Stock price of Apple today"
- "Best restaurants in Hyderabad"

---

## 7.4 Tool: `wikipedia`

| Field | Value |
|-------|-------|
| **LangChain class** | `langchain_community.tools.WikipediaQueryRun` |
| **Wrapper** | `WikipediaAPIWrapper(top_k_results=2, doc_content_chars_max=2000)` |
| **Input** | Topic (string) |
| **Output** | Top-2 Wikipedia article summaries |

**Description:**
> Look up Wikipedia for definitions, concepts, historical facts, or background knowledge about a topic.

**Example queries:**
- "What is reinsurance?"
- "Explain the difference between term and whole life insurance"
- "Who founded LIC?"

---

## 7.5 Tool: `arxiv`

| Field | Value |
|-------|-------|
| **LangChain class** | `langchain_community.tools.ArxivQueryRun` |
| **Wrapper** | `ArxivAPIWrapper(top_k_results=2, doc_content_chars_max=2000)` |
| **Input** | Topic / paper title / author (string) |
| **Output** | Top-2 paper abstracts |

**Description:**
> Search Arxiv for research papers and academic/scientific content. Use when the user asks about research, papers, or technical scientific topics.

**Example queries:**
- "Recent papers on retrieval augmented generation"
- "Latest research on insurance fraud detection with ML"

---

## 7.6 Tool: `sql_chain` (Phase 2 — not yet implemented)

| Field | Value |
|-------|-------|
| **LangChain class** | `langchain_community.agent_toolkits.create_sql_agent` |
| **Backend** | SQLite file `data/omnimind.db` |
| **Schema** | See `04_data_flow.md` §4.6 |
| **Input** | Natural-language question about records |
| **Output** | SQL result + natural-language summary |

**Planned example queries:**
- "How many claims were filed in 2025?"
- "List customers whose policies expire next month"
- "What is the average premium for health plans?"

---

## 7.7 Tool-Selection Test Matrix

| # | Query | Expected Tool |
|---|-------|--------------|
| 1 | "What is my deductible?" | `insurance_policy_search` |
| 2 | "Latest news on AI regulation" | `duckduckgo_search` |
| 3 | "Define 'underwriting'" | `wikipedia` |
| 4 | "Research papers on RAG" | `arxiv` |
| 5 | "Hi, how are you?" | none (direct LLM) |
| 6 | "Does my policy cover COVID and what does WHO say recently?" | `insurance_policy_search` + `duckduckgo_search` |
| 7 | "How many claims did I file?" | `sql_chain` (Phase 2) |
| 8 | "What is co-insurance vs co-pay?" | `wikipedia` (or RAG if found in docs) |
