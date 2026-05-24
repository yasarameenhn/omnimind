# 08 — Implementation Plan

## 8.1 Phases

```mermaid
flowchart LR
    P1[Phase 1<br/>Core RAG + 4 tools] --> P2[Phase 2<br/>SQL tool + memory]
    P2 --> P3[Phase 3<br/>Web UI - Streamlit/FastAPI]
    P3 --> P4[Phase 4<br/>Evaluation + observability]
    P4 --> P5[Phase 5<br/>Deployment]
```

## 8.2 Milestones (Gantt)

```mermaid
gantt
    title OmniMind Build Roadmap
    dateFormat YYYY-MM-DD
    axisFormat %b %d

    section Phase 1 - Core
    Documentation              :done,    d1, 2026-05-23, 1d
    Env + deps + structure     :done,    d2, 2026-05-23, 1d
    Ingest PDFs to Pinecone    :active,  d3, 2026-05-24, 1d
    Build agent + 4 tools      :         d4, after d3, 2d
    Manual test matrix         :         d5, after d4, 1d

    section Phase 2 - SQL & Memory
    Sample SQLite DB           :         d6, after d5, 1d
    SQL agent tool             :         d7, after d6, 2d
    Conversation memory        :         d8, after d7, 1d

    section Phase 3 - UI
    Streamlit chat UI          :         d9, after d8, 2d
    FastAPI backend (optional) :         d10, after d9, 2d

    section Phase 4 - Eval & Obs
    Eval set + scoring         :         d11, after d10, 2d
    LangSmith / tracing        :         d12, after d11, 1d

    section Phase 5 - Deploy
    Dockerize                  :         d13, after d12, 1d
    Host on Render / HF Space  :         d14, after d13, 2d
```

## 8.3 Phase 1 — Detailed Tasks (current)

| # | Task | Owner | Status | File |
|---|------|-------|--------|------|
| 1 | Project scaffolding (`.env`, `requirements.txt`, `README.md`, `.gitignore`) | Cascade | ✅ Done | repo root |
| 2 | Documentation suite (`docs/`) | Cascade | ✅ Done | `docs/` |
| 3 | PDF ingestion notebook | Cascade | ✅ Done | `notebooks/01_ingest_to_pinecone.ipynb` |
| 4 | Agent notebook with 4 tools + system prompt | Cascade | ✅ Done | `notebooks/02_omnimind_agent.ipynb` |
| 5 | Run ingestion end-to-end | Yasar | ⏳ Pending | — |
| 6 | Run agent + test routing matrix | Yasar | ⏳ Pending | — |
| 7 | Tweak chunk size / prompt if needed | Both | ⏳ Pending | — |

## 8.4 Phase 2 — Detailed Tasks (next)

| # | Task | Deliverable |
|---|------|-------------|
| 1 | Design SQL schema (customers, policies, claims, plans) | ER diagram (already in §4.6) |
| 2 | Seed `data/omnimind.db` with mock rows | Python script |
| 3 | Wire `create_sql_agent` as 5th tool | Updated notebook 02 |
| 4 | Add `ChatMessageHistory` for multi-turn conversation | Updated agent executor |
| 5 | Update routing prompt to include SQL examples | System prompt edit |

## 8.5 Definition of Done — Phase 1

- [x] All docs in `docs/` render with diagrams.
- [x] `requirements.txt` installs cleanly on a fresh venv.
- [ ] `01_ingest_to_pinecone.ipynb` runs end-to-end without errors.
- [ ] Pinecone index shows non-zero vector count after ingestion.
- [ ] `02_omnimind_agent.ipynb` answers all 5 demo queries.
- [ ] At least one insurance answer cites the source PDF.
- [ ] Verbose trace clearly shows tool routing for each demo.

## 8.6 Open Questions / Decisions to Revisit

| # | Question | Default for now |
|---|----------|-----------------|
| 1 | Add re-ranker (e.g. Cohere Rerank) on top of retriever? | No — k=4 is enough for one PDF |
| 2 | Switch to MMR retrieval? | Maybe in Phase 2 if duplicate chunks appear |
| 3 | OCR for scanned PDFs? | Out of scope unless user provides such a PDF |
| 4 | Multi-user / per-user namespaces in Pinecone? | Out of scope for v1 |
