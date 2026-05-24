# 02 — Requirements

## 2.1 Functional Requirements (FR)

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-1 | The system shall ingest one or more insurance PDF files from a configured folder. | Must |
| FR-2 | The system shall split PDFs into overlapping text chunks suitable for retrieval. | Must |
| FR-3 | The system shall embed chunks using a HuggingFace sentence-transformers model. | Must |
| FR-4 | The system shall store and retrieve vectors from a Pinecone serverless index. | Must |
| FR-5 | The agent shall route insurance-related questions to the RAG retriever first. | Must |
| FR-6 | The agent shall use DuckDuckGo for current events / general web queries. | Must |
| FR-7 | The agent shall use Wikipedia for definitions and background knowledge. | Must |
| FR-8 | The agent shall use Arxiv for research / scientific queries. | Must |
| FR-9 | The agent shall support a SQL tool for structured-data lookups. | Should (Phase 2) |
| FR-10 | The agent shall answer casual / simple questions without invoking any tool. | Must |
| FR-11 | The agent shall be able to combine results from multiple tools for multi-topic queries. | Should |
| FR-12 | Every insurance answer shall cite the source policy document. | Must |
| FR-13 | The agent shall refuse to hallucinate policy details when retrieval returns no useful chunk. | Must |

## 2.2 Non-Functional Requirements (NFR)

| ID | Category | Requirement |
|----|----------|-------------|
| NFR-1 | **Performance** | Average end-to-end latency ≤ 5 seconds per query (Gemini Flash). |
| NFR-2 | **Cost** | Stay within free tiers of Pinecone + Gemini + HuggingFace (local). |
| NFR-3 | **Reproducibility** | A fresh clone + `pip install -r requirements.txt` + `.env` must run end-to-end. |
| NFR-4 | **Security** | API keys must live only in `.env` (git-ignored). Never logged. |
| NFR-5 | **Extensibility** | Adding a new tool must not require changing the agent loop — just append to the `tools` list. |
| NFR-6 | **Observability** | The agent must print verbose Thought / Action / Observation traces for debugging. |
| NFR-7 | **Determinism** | LLM temperature ≤ 0.3 for stable, repeatable tool routing. |
| NFR-8 | **Portability** | Must run on Windows 10/11 + Python 3.10+. |

## 2.3 Requirements Mind-Map

```mermaid
mindmap
  root((OmniMind))
    Functional
      Ingestion
        Load PDFs
        Chunk text
        Embed chunks
        Upsert to Pinecone
      Agent
        Route queries
        Call tools
        Combine results
        Cite sources
      Tools
        RAG
        DuckDuckGo
        Wikipedia
        Arxiv
        SQL [Phase 2]
    Non-Functional
      Performance
        Latency <= 5s
      Cost
        Free tier only
      Security
        .env only
        no key logging
      Extensibility
        Pluggable tools
      Observability
        Verbose traces
```

## 2.4 Constraints

- **C-1.** Must use **LangChain** as the orchestration framework.
- **C-2.** LLM provider is **Google Gemini** (`gemini-2.5-flash`).
- **C-3.** Vector store is **Pinecone** (serverless, AWS us-east-1).
- **C-4.** Embeddings model is **`sentence-transformers/all-MiniLM-L6-v2`** (384 dim, cosine).
- **C-5.** All v1 interaction happens inside **Jupyter notebooks**.

## 2.5 Assumptions

- The user has a Pinecone account and an API key.
- The user has a Google AI Studio API key for Gemini.
- The insurance PDFs are text-based (not scanned images). For scanned PDFs, OCR is out of scope for v1.
- Internet access is available at query time (for DuckDuckGo, Wikipedia, Arxiv, Pinecone, Gemini).

## 2.6 Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|-----------|
| Scanned PDFs (no extractable text) | RAG returns empty | Add OCR step (`pytesseract`) in Phase 2 |
| DuckDuckGo rate-limiting | Search tool fails | Catch + fall back to "no result" gracefully |
| Gemini quota exhausted | Agent stops responding | Switch to Groq / OpenAI via env var |
| Wrong tool routing | Bad answers | Tighten tool descriptions; lower temperature |
| Pinecone index dimension mismatch | Upsert fails | Index is created from code with `dimension=384` |
