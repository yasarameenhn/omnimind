# Phase 1 — Architecture & Setup

## 1. Overview

OmniMind is a multi-tool AI agent. The frontend provides a chat interface and a dashboard
to interact with the agent and visualize results.

---

## 2. System Architecture

```
┌─────────────────────────────────────────────────────┐
│                  Browser (React App)                │
│                                                     │
│   ┌─────────────┐       ┌──────────────────────┐   │
│   │   Chat UI   │       │      Dashboard       │   │
│   │  (Phase 3)  │       │      (Phase 4)       │   │
│   └──────┬──────┘       └──────────┬───────────┘   │
│          │                         │                │
│          └──────────┬──────────────┘                │
│                     │ HTTP (REST)                    │
└─────────────────────┼─────────────────────────────-─┘
                      │
┌─────────────────────▼──────────────────────────────┐
│               FastAPI Backend (Phase 2)            │
│                                                     │
│   POST /chat        → AgentExecutor.invoke()        │
│   GET  /history     → Returns past queries          │
│   GET  /tools       → Returns active tool list      │
│   GET  /db/users    → Returns users table           │
│   GET  /db/tables   → Returns all DB table names    │
│   POST /db/query    → Runs a raw SQL query          │
└─────────────────────┬───────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────┐
│               OmniMind Agent (Existing)             │
│                                                     │
│   Tools:                                            │
│   - insurance_policy_search  (Pinecone RAG)         │
│   - sql_database             (SQLite)               │
│   - duckduckgo_search        (Web)                  │
│   - wikipedia                (Wiki)                 │
│   - arxiv                    (Papers)               │
└─────────────────────────────────────────────────────┘
```

---

## 3. Folder Structure

```
omnimind/
├── backend/                  ← FastAPI server (Phase 2)
│   ├── main.py               ← App entry point
│   ├── agent.py              ← Loads the OmniMind agent
│   ├── routes/
│   │   ├── chat.py           ← /chat endpoint
│   │   ├── history.py        ← /history endpoint
│   │   └── database.py       ← /db/* endpoints
│   ├── models.py             ← Pydantic request/response models
│   └── requirements.txt      ← Backend dependencies
│
├── frontend/                 ← React app (Phases 3 & 4)
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Chat/
│   │   │   │   ├── ChatWindow.jsx
│   │   │   │   ├── MessageBubble.jsx
│   │   │   │   └── InputBar.jsx
│   │   │   ├── Dashboard/
│   │   │   │   ├── Dashboard.jsx
│   │   │   │   ├── ToolUsageCard.jsx
│   │   │   │   ├── QueryHistoryTable.jsx
│   │   │   │   └── UserTable.jsx
│   │   │   └── Layout/
│   │   │       ├── Sidebar.jsx
│   │   │       └── Navbar.jsx
│   │   ├── pages/
│   │   │   ├── ChatPage.jsx
│   │   │   └── DashboardPage.jsx
│   │   ├── store/
│   │   │   └── useStore.js   ← Zustand global state
│   │   ├── api/
│   │   │   └── client.js     ← Axios API calls
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── index.html
│   ├── package.json
│   ├── tailwind.config.js
│   └── vite.config.js
│
├── data/                     ← Existing SQLite DBs
├── notebooks/                ← Existing notebooks
└── frontenddoc/              ← This folder
```

---

## 4. Data Flow — Chat Query

```
User types question
       │
       ▼
InputBar.jsx  →  POST /chat  { "question": "..." }
       │
       ▼
FastAPI /chat  →  agent_executor.invoke({"input": question})
       │
       ▼
Agent selects tool → runs tool → synthesizes answer
       │
       ▼
FastAPI returns:
{
  "answer": "...",
  "tool_used": "insurance_policy_search",
  "query_id": "uuid",
  "timestamp": "2026-05-24T..."
}
       │
       ▼
ChatWindow.jsx renders MessageBubble with answer + tool badge
```

---

## 5. Tech Stack & Rationale

| Technology | Reason |
|-----------|--------|
| **React 18 + Vite** | Fast dev server, modern React features |
| **TailwindCSS** | Utility-first, no custom CSS files needed |
| **shadcn/ui** | Pre-built accessible components (buttons, cards, tables) |
| **Lucide React** | Consistent icon set |
| **Axios** | Simple HTTP client with interceptors |
| **Zustand** | Lightweight state management (no Redux boilerplate) |
| **FastAPI** | Async Python server, auto-generates OpenAPI docs |
| **React Router v6** | Client-side routing between Chat and Dashboard pages |

---

## 6. Pages & Routes

| URL | Page | Description |
|-----|------|-------------|
| `/` | ChatPage | Main chat interface |
| `/dashboard` | DashboardPage | Query history, tool stats, user table |

---

## 7. Environment Variables

**Frontend** (`.env` in `frontend/`):
```
VITE_API_BASE_URL=http://localhost:8000
```

**Backend** (uses existing `omnimind/.env`):
```
PINECONE_API_KEY=...
GEMINI_API_KEY=...
PINECONE_INDEX_NAME=rag-project
MODEL_NAME=gemini-3-flash-preview
```

---

## 8. Setup Commands (to be run in Phase 2 & 3)

```bash
# Backend
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000

# Frontend
cd frontend
npm install
npm run dev        # runs on http://localhost:5173
```

---

## Next → [Phase 2: FastAPI Backend](./phase2-fastapi-backend.md)
