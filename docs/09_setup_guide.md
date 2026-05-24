# 09 — Setup Guide

This guide takes a fresh clone of the repo to a working OmniMind agent.

## 9.1 Setup Flow

```mermaid
flowchart TD
    A[Clone / open repo] --> B[Create Python venv]
    B --> C[pip install -r requirements.txt]
    C --> D[Fill .env with API keys]
    D --> E[Drop PDFs into insurenc-ploicies/]
    E --> F[Run notebook 01<br/>ingest to Pinecone]
    F --> G[Run notebook 02<br/>chat with OmniMind]
    G --> H{Works?}
    H -- Yes --> DONE([Done])
    H -- No --> TS[Troubleshoot - see 9.6]
    TS --> G
```

## 9.2 Prerequisites

- **Python 3.10+** (3.11 recommended)
- **pip** + **venv**
- Internet connection
- A **Pinecone** account → API key
- A **Google AI Studio** account → Gemini API key

## 9.3 Step-by-Step

### Step 1 — Create a virtual environment (Windows PowerShell)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

If activation fails due to execution policy:
```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

### Step 2 — Install dependencies

```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 3 — Configure `.env`

Copy the template and fill in real values:
```powershell
Copy-Item .env.example .env
notepad .env
```

Required keys:
```
PINECONE_API_KEY=pcsk_...
PINECONE_INDEX_NAME=rag-project
GEMINI_API_KEY=AIza...
MODEL_NAME=gemini-2.5-flash
```

### Step 4 — Add insurance PDFs

Drop any number of policy PDFs into `insurenc-ploicies/`. The ingestion notebook will pick up every `.pdf` in that folder.

### Step 5 — Register the venv as a Jupyter kernel (optional but recommended)

```powershell
python -m ipykernel install --user --name omnimind --display-name "Python (omnimind)"
```

### Step 6 — Run the ingestion notebook

```powershell
jupyter notebook
```

Open `notebooks/01_ingest_to_pinecone.ipynb`, select kernel **"Python (omnimind)"**, and **Run All**. On the first run, uncomment the `%pip install` line.

You should see:
- `Loaded N pages from PDFs ...`
- `Split into M chunks`
- `Embedding dimension: 384`
- `Upsert complete!`
- A 3-result similarity-search preview at the end.

### Step 7 — Run the agent notebook

Open `notebooks/02_omnimind_agent.ipynb`, **Run All**, and inspect the verbose traces for each demo query.

## 9.4 Verifying the Pinecone Index

After step 6, log into https://app.pinecone.io and confirm:
- Index name: `rag-project`
- Dimension: `384`
- Metric: `cosine`
- Vector count: > 0

## 9.5 Verifying Gemini

The agent notebook runs a smoke test:
```python
llm.invoke("Say 'OmniMind online' in exactly 3 words.")
```
If you see a response, the Gemini key works.

## 9.6 Troubleshooting

| Symptom | Likely cause | Fix |
|---------|--------------|-----|
| `PineconeApiException: 401` | Wrong API key | Re-check `PINECONE_API_KEY` in `.env` |
| `Index dimension mismatch` | Index was created with different dim | Delete the index in Pinecone console; notebook 01 will recreate it at 384 |
| `google.api_core ... PermissionDenied` | Wrong Gemini key or model unavailable | Re-check `GEMINI_API_KEY`; try `gemini-1.5-flash` |
| `ModuleNotFoundError: langchain_pinecone` | Deps not installed | Re-run `pip install -r requirements.txt` inside the activated venv |
| `pypdf` extracts empty text | Scanned PDF (images only) | Out of scope for v1 — needs OCR |
| DuckDuckGo returns empty | Rate-limited | Wait a minute and retry |
| Notebook can't find `.env` | Wrong working dir | The notebooks load `../.env` — make sure you launch Jupyter from the repo root |

## 9.7 Daily Use After Setup

Once everything is configured, daily workflow is just:

```powershell
.\venv\Scripts\Activate.ps1
jupyter notebook
```

Then open `notebooks/02_omnimind_agent.ipynb` and ask questions via the `ask("...")` helper.

Only re-run notebook 01 when you **add new PDFs**.
