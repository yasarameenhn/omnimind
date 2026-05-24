# OmniMind — Challenges & Project Journal

A complete record of every challenge faced, fix applied, and decision made
while building the OmniMind agent and its React frontend.

---

## Part 1 — Agent & Notebook Setup

### Challenge 1: Gemini API `RESOURCE_EXHAUSTED` (429)

**Problem:** The Gemini free tier has a limit of 20 requests/day. Multiple model
switches were needed as each model's daily quota was exhausted.

**Models tried (in order):**
1. `gemini-2.0-flash` → quota exhausted
2. `gemini-1.5-flash` → quota exhausted
3. `gemini-2.5-flash-lite` → quota exhausted
4. `gemini-3-flash-preview` → quota exhausted
5. `gemini-3.1-flash-lite` → ✅ working (500 req/day)

**Fix applied:**
- Updated `MODEL_NAME` in `.env` each time
- Added `override=True` to `load_dotenv()` in `backend/agent.py` so env
  variable changes are always picked up on server reload
- Added retry logic with exponential backoff in both the `ask()` helper
  (notebook) and the `run_sql()` function (backend)

---

### Challenge 2: Jupyter Kernel Not Starting

**Problem:** `Failed to start the Kernel 'env (Python 3.12.10)'` — VS Code
was trying to use the system Python (`C:\Python312`) instead of the
project virtual environment.

**Root cause:** `ipykernel` was installed in the venv but VS Code was not
pointing to it.

**Fix:**
```bash
.\env\Scripts\python.exe -m ipykernel install --user --name=env --display-name "env (Python 3.12.10)"
```
Then selected the correct kernel in VS Code Jupyter.

---

### Challenge 3: `ModuleNotFoundError: No module named 'ddgs'`

**Problem:** `duckduckgo-search` package internally requires `ddgs` but it
was not listed in `requirements.txt`.

**Fix:**
- Installed `ddgs` via pip: `.\env\Scripts\pip install -U ddgs`
- Added `ddgs>=9.0.0` to `requirements.txt`

---

### Challenge 4: `Agent stopped due to max iterations`

**Problem:** Complex queries (especially SQL + multi-step reasoning) caused
the agent to stop before finishing due to the default iteration limit.

**Fix applied in `AgentExecutor`:**
```python
max_iterations=10,
max_execution_time=120,
```

---

### Challenge 5: `TypeError` in SQL Tool (Chinook DB)

**Problem:** SQLAlchemy's `DecimalResultProcessor` threw a `TypeError: must
be real number, not str` when reading numeric columns that contained string
values in the Chinook database.

**Fix:**
```python
SQLDatabase.from_uri(
    "sqlite:///../data/combined.db",
    sample_rows_in_table_info=0,   # ← disables sample row fetching
)
```

---

### Challenge 6: LLM Response as List Instead of String

**Problem:** Gemini occasionally returned `response.content` as a `list` of
content blocks instead of a plain string, causing downstream errors.

**Fix:**
```python
if isinstance(content, list):
    raw_sql = "".join(
        b.get("text", "") if isinstance(b, dict) else str(b)
        for b in content
    ).strip()
else:
    raw_sql = str(content).strip()
```

---

## Part 2 — FastAPI Backend

### Challenge 7: Backend Running as Wrong Python (System vs Venv)

**Problem:** Running `python -m uvicorn main:app` used `C:\Python312\python.exe`
(system Python) which didn't have `slowapi`, `langchain`, etc. installed.

**Fix:** Always invoke the venv Python explicitly:
```bash
C:\Users\Hp\omnimind\env\Scripts\python.exe -m uvicorn main:app --reload --port 8000
```

---

### Challenge 8: Port 8000 Already in Use

**Problem:** After multiple restart attempts, port 8000 remained occupied by
a background server process.

**Lesson learned:** Use `Ctrl+C` in the specific terminal to stop uvicorn.
Do NOT run `Stop-Process -Name python -Force` — this kills ALL Python
processes including the Jupyter kernel.

**Incident:** One `Stop-Process -Force` call killed the Jupyter kernel mid-run,
causing a kernel crash and requiring a full notebook restart.

---

### Challenge 9: `load_dotenv` Not Updating on Reload

**Problem:** When `.env` was updated to change the model name, `load_dotenv()`
did not override the already-set environment variable on uvicorn `--reload`,
so the old model kept being used.

**Fix:**
```python
load_dotenv(dotenv_path=Path(__file__).parent.parent / ".env", override=True)
```

---

### Challenge 10: Two `requirements.txt` Files

**Problem:** The project had both `requirements.txt` (root, for notebooks)
and `backend/requirements.txt` (for FastAPI), which confused the user.

**Clarification:** Both are intentional and serve different purposes. Both
are installed into the same `env/` virtualenv.

| File | Purpose |
|------|---------|
| `/requirements.txt` | Notebook dependencies (jupyter, ipykernel, langchain) |
| `/backend/requirements.txt` | FastAPI server (fastapi, uvicorn, slowapi + all langchain) |

---

## Part 3 — React Frontend

### Challenge 11: Raw Markdown Asterisks in Chat Bubbles

**Problem:** Agent responses contained `**bold text**` and `* bullet points`
rendered as raw text in the chat UI.

**Fix:** Installed `react-markdown` and replaced the plain text renderer with
a custom-styled markdown renderer in `MessageBubble.jsx`.

---

### Challenge 12: Sidebar Felt Like Manual Tool Selection

**Problem:** The sidebar had clickable tools that pre-filled sample questions,
which made the user feel like they were manually choosing the tool.

**Fix:** Redesigned sidebar to be **purely informational** — shows tool names,
icons, and a one-line description. Added a footer note:
> "OmniMind automatically picks the right tool based on your question."

---

### Challenge 13: Vite ES Module Warning

**Problem:**
```
Warning: Module type of file postcss.config.js is not specified and it
doesn't parse as CommonJS.
```

**Fix:** Added `"type": "module"` to `frontend/package.json`.

---

### Challenge 14: `.env` Not Writable (gitignored)

**Problem:** The tool was blocked from writing `frontend/.env` because the
root `.gitignore` excludes `.env` files.

**Workaround:** Used Vite's proxy config in `vite.config.js` to forward
`/api/*` requests to `http://localhost:8000` instead of relying on an env
variable for the API base URL.

---

## Part 4 — Decisions Made

| Decision | Reason |
|----------|--------|
| FastAPI over Flask | Async support, automatic `/docs`, Pydantic validation |
| Zustand over Redux | Simpler API, no boilerplate, sufficient for this app size |
| No shadcn/ui | Requires interactive CLI setup; plain Tailwind achieves the same result |
| No chart library | Tailwind CSS bar divs are sufficient for simple tool usage stats |
| `return_intermediate_steps=True` in AgentExecutor | Needed to extract which tool was used without exposing agent internals |
| Friendly tool label mapping | Internal names like `sql_database` are hidden; users see "Database" |
| SELECT-only guard on `/db/query` | Security: prevent destructive SQL from the frontend |
| Rate limit 5/min on `/chat` | Agent LLM calls are expensive and Gemini has daily limits |
| `sample_rows_in_table_info=0` in SQLDatabase | Prevents Chinook DB type errors and speeds up schema loading |

---

## Current State (as of Phase 3 complete)

| Component | Status |
|-----------|--------|
| LangChain Agent (5 tools) | ✅ Working |
| FastAPI Backend (6 endpoints) | ✅ Working |
| Rate limiting (slowapi) | ✅ Working |
| React Chat UI | ✅ Working |
| Markdown rendering in chat | ✅ Working |
| Tool auto-selection | ✅ Working |
| PII filtering | ✅ Implemented |
| Safe error messages | ✅ Implemented |
| Dashboard | ❌ Removed (not needed) |
| Nginx / load balancing | 📄 Documented only |
