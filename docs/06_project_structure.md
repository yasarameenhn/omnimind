# 06 — Project Structure

## 6.1 Folder Tree

```
omnimind/
├── .env                              # API keys (git-ignored)
├── .env.example                      # Template for collaborators
├── .gitignore
├── README.md                         # Top-level project README
├── requirements.txt                  # All Python dependencies
│
├── insurenc-ploicies/                # Input PDFs (source data)
│   └── Insurance_Handbook_20103.pdf
│
├── notebooks/                        # Executable code
│   ├── 01_ingest_to_pinecone.ipynb       # Run once — builds the index
│   └── 02_omnimind_agent.ipynb           # Run anytime — chats with the agent
│
└── docs/                             # You are here
    ├── README.md                     # Documentation index
    ├── 01_overview.md
    ├── 02_requirements.md
    ├── 03_architecture.md
    ├── 04_data_flow.md
    ├── 05_tech_stack.md
    ├── 06_project_structure.md
    ├── 07_tools_specification.md
    ├── 08_implementation_plan.md
    └── 09_setup_guide.md
```

## 6.2 Visual Layout

```mermaid
flowchart LR
    root[omnimind/]
    root --> env[.env / .env.example / .gitignore]
    root --> req[requirements.txt]
    root --> readme[README.md]
    root --> pdfs[insurenc-ploicies/<br/>raw PDFs]
    root --> nb[notebooks/]
    root --> docs[docs/]

    nb --> nb1[01_ingest_to_pinecone.ipynb]
    nb --> nb2[02_omnimind_agent.ipynb]

    docs --> d0[README.md - index]
    docs --> d1[01_overview]
    docs --> d2[02_requirements]
    docs --> d3[03_architecture]
    docs --> d4[04_data_flow]
    docs --> d5[05_tech_stack]
    docs --> d6[06_project_structure]
    docs --> d7[07_tools_specification]
    docs --> d8[08_implementation_plan]
    docs --> d9[09_setup_guide]
```

## 6.3 File Responsibilities

| Path | Type | Purpose |
|------|------|---------|
| `.env` | secrets | Holds `PINECONE_API_KEY`, `PINECONE_INDEX_NAME`, `GEMINI_API_KEY`, `MODEL_NAME`. **Never commit.** |
| `.env.example` | template | Same keys with placeholder values. Safe to commit. |
| `.gitignore` | config | Excludes `.env`, `venv/`, `__pycache__`, `.ipynb_checkpoints` |
| `requirements.txt` | deps | Pinned minimum versions for reproducible installs |
| `README.md` | docs | Quickstart + repo overview |
| `insurenc-ploicies/` | data | Drop new policy PDFs here — re-run notebook 01 to index |
| `notebooks/01_ingest_to_pinecone.ipynb` | pipeline | One-shot ingestion: load → chunk → embed → upsert |
| `notebooks/02_omnimind_agent.ipynb` | runtime | Build agent + run interactive queries |
| `docs/` | docs | Full project documentation (this folder) |

## 6.4 Naming Conventions

- **Notebooks**: `NN_short_snake_case.ipynb` where `NN` is execution order.
- **Docs**: `NN_short_snake_case.md` where `NN` matches topic order.
- **Folders**: lowercase, hyphen or underscore separated.
- **Env vars**: `UPPER_SNAKE_CASE`.
