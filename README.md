# OmniMind 🧠

An **Agentic RAG** assistant built with **LangChain**, using ReAct-style reasoning to route queries across multiple specialized tools.

## Architecture

OmniMind is a LangChain `AgentExecutor` that decides which tool(s) to call for each query:

| Tool | Purpose |
|------|---------|
| **RAG Retriever** (Pinecone) | Insurance policy coverage, claims, premiums, terms |
| **DuckDuckGo Search** | Current events, general web knowledge |
| **Wikipedia** | Definitions, concepts, background knowledge |
| **Arxiv** | Research papers, scientific/academic content |
| **SQL Database** | Structured records, statistics, tabular lookups |

- **LLM**: Google Gemini (`gemini-2.5-flash`)
- **Embeddings**: HuggingFace `sentence-transformers/all-MiniLM-L6-v2` (free, local, 384 dims)
- **Vector store**: Pinecone (serverless)

## Project Structure

```
omnimind/
├── .env                          # API keys (not committed)
├── .env.example                  # Template
├── requirements.txt
├── README.md
├── insurenc-ploicies/            # Insurance policy PDFs
│   └── Insurance_Handbook_20103.pdf
└── notebooks/
    ├── 01_ingest_to_pinecone.ipynb   # Chunk + embed PDFs into Pinecone
    └── 02_omnimind_agent.ipynb       # Build & run the ReAct agent
```

## Setup

1. **Create a virtual environment** (recommended):
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

2. **Install dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```

3. **Configure `.env`** — copy `.env.example` to `.env` and fill in your keys:
   - `PINECONE_API_KEY` — from https://app.pinecone.io
   - `PINECONE_INDEX_NAME` — e.g. `rag-project`
   - `GEMINI_API_KEY` — from https://aistudio.google.com/apikey
   - `MODEL_NAME` — e.g. `gemini-2.5-flash`

## Usage

### Step 1 — Ingest insurance PDFs into Pinecone
Open and run **`notebooks/01_ingest_to_pinecone.ipynb`**.
This will:
- Load all PDFs from `insurenc-ploicies/`
- Split them into chunks
- Embed with HuggingFace MiniLM
- Upsert vectors into your Pinecone index (creates the index if missing)

### Step 2 — Run the OmniMind agent
Open and run **`notebooks/02_omnimind_agent.ipynb`**.
Try queries like:
- *"What does my health insurance cover for hospitalization?"* → RAG
- *"What is reinsurance?"* → Wikipedia
- *"Latest news on AI regulation"* → DuckDuckGo
- *"Recent research papers on retrieval augmented generation"* → Arxiv

## Notes

- Pinecone index is created with **384 dimensions** and **cosine** similarity to match MiniLM.
- The SQL tool is stubbed for later — will be added once a sample DB is ready.
