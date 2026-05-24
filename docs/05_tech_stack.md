# 05 — Tech Stack

## 5.1 Stack Overview

```mermaid
flowchart TB
    subgraph Lang["Language & Runtime"]
      P[Python 3.10+]
      JP[Jupyter Notebook]
    end
    subgraph FW["Frameworks"]
      LC[LangChain 0.3.x]
      LCC[langchain-community]
      LCG[langchain-google-genai]
      LCP[langchain-pinecone]
      LCH[langchain-huggingface]
    end
    subgraph Models["AI Models"]
      GEM[Gemini 2.5 Flash]
      MINI[MiniLM-L6-v2<br/>sentence-transformers]
    end
    subgraph Data["Data Layer"]
      PINE[Pinecone Serverless]
      PDF[pypdf]
    end
    subgraph Tools["External Tools"]
      DDG[duckduckgo-search]
      WK[wikipedia]
      AX[arxiv]
    end
    P --> JP
    JP --> LC
    LC --> LCC
    LC --> LCG
    LC --> LCP
    LC --> LCH
    LCG --> GEM
    LCH --> MINI
    LCP --> PINE
    LCC --> DDG
    LCC --> WK
    LCC --> AX
    LCC --> PDF
```

## 5.2 Library Inventory

| Layer | Library | Min Version | Why |
|-------|---------|-------------|-----|
| **Core** | `langchain` | 0.3.0 | Agent + chain orchestration |
| **Core** | `langchain-core` | 0.3.0 | Base abstractions |
| **Core** | `langchain-community` | 0.3.0 | Wikipedia, Arxiv, DuckDuckGo, PDF loader |
| **LLM** | `langchain-google-genai` | 2.0.0 | Gemini integration with tool-calling |
| **Vector** | `langchain-pinecone` | 0.2.0 | Pinecone vector store wrapper |
| **Vector** | `pinecone` | 5.0.0 | Pinecone official client v5 |
| **Embeddings** | `langchain-huggingface` | 0.1.0 | HF embeddings wrapper |
| **Embeddings** | `sentence-transformers` | 3.0.0 | Loads MiniLM locally |
| **PDF** | `pypdf` | 4.0.0 | Parses PDF pages |
| **Env** | `python-dotenv` | 1.0.0 | Loads `.env` |
| **Tools** | `duckduckgo-search` | 6.0.0 | Web search client |
| **Tools** | `wikipedia` | 1.4.0 | Wikipedia API |
| **Tools** | `arxiv` | 2.1.0 | Arxiv API |
| **DB** | `SQLAlchemy` | 2.0.0 | Phase 2 SQL tool |
| **Notebook** | `jupyter`, `ipykernel` | latest | Run notebooks |

See `requirements.txt` for the source of truth.

## 5.3 External Services

| Service | URL | Tier | Limits |
|---------|-----|------|--------|
| **Google Gemini** | https://aistudio.google.com | Free | ~15 RPM, 1500 RPD on Flash |
| **Pinecone** | https://app.pinecone.io | Starter (free) | 1 serverless index, ~100k vectors |
| **DuckDuckGo** | search.duckduckgo.com | Free | Soft rate limits — no API key |
| **Wikipedia** | en.wikipedia.org/w/api.php | Free | Polite throttling |
| **Arxiv** | export.arxiv.org/api | Free | ~1 req/3 sec recommended |

## 5.4 Model Configuration

| Setting | Value | Reason |
|---------|-------|--------|
| LLM model | `gemini-2.5-flash` | Fast + free tier |
| LLM temperature | `0.2` | Stable tool-routing decisions |
| Embedding model | `sentence-transformers/all-MiniLM-L6-v2` | Free, 384-dim, strong quality/size ratio |
| Embedding device | `cpu` | Portable; GPU optional |
| Normalize embeddings | `True` | Required for cosine similarity |
| Chunk size | `1000` chars | Good for policy paragraphs |
| Chunk overlap | `150` chars | Preserves context across chunk boundaries |
| Retriever `k` | `4` | Top-4 chunks per query, enough context |
| Pinecone metric | `cosine` | Pairs with normalized embeddings |
| Pinecone dim | `384` | Matches MiniLM |
| Pinecone cloud/region | `aws` / `us-east-1` | Free serverless region |
