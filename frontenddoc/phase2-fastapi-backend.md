# Phase 2 — FastAPI Backend

## 1. Purpose

Wrap the existing OmniMind LangChain agent in a REST API so the React frontend can call it
over HTTP. Also expose database endpoints for the Dashboard.

---

## 2. Endpoints

### POST `/chat`
Send a question to the agent, receive an answer.

**Request:**
```json
{
  "question": "List all inactive users with their email addresses."
}
```

**Response:**
```json
{
  "answer": "Here are the inactive users: ...",
  "tool_used": "sql_database",
  "query_id": "a1b2c3d4",
  "timestamp": "2026-05-24T04:00:00Z",
  "duration_ms": 1823
}
```

---

### GET `/history`
Returns a list of past queries and answers (stored in memory or SQLite).

**Response:**
```json
[
  {
    "query_id": "a1b2c3d4",
    "question": "List all inactive users",
    "answer": "...",
    "tool_used": "sql_database",
    "timestamp": "2026-05-24T04:00:00Z"
  }
]
```

---

### GET `/tools`
Returns the list of active tools and their descriptions.

**Response:**
```json
[
  { "name": "insurance_policy_search", "description": "Search insurance policy documents." },
  { "name": "sql_database",            "description": "Query user and music store data." },
  { "name": "duckduckgo_search",       "description": "Web search." },
  { "name": "wikipedia",               "description": "Wikipedia lookup." },
  { "name": "arxiv",                   "description": "Research paper search." }
]
```

---

### GET `/db/tables`
Returns a list of all table names in `combined.db`.

**Response:**
```json
["users", "Album", "Artist", "Customer", "Employee", "Genre", "Invoice", ...]
```

---

### GET `/db/users`
Returns all rows from the `users` table.

**Query params:** `?status=active` or `?status=inactive` (optional filter)

**Response:**
```json
[
  { "id": 1, "name": "Alice Johnson", "email": "alice@email.com", "status": "active" },
  ...
]
```

---

### POST `/db/query`
Runs an arbitrary SQL SELECT query on `combined.db`.

**Request:**
```json
{
  "sql": "SELECT name, email FROM users WHERE status = 'inactive'"
}
```

**Response:**
```json
{
  "columns": ["name", "email"],
  "rows": [
    ["Bob Smith", "bob.smith@email.com"],
    ["Eva Martinez", "eva.martinez@email.com"]
  ],
  "row_count": 10
}
```

---

## 3. File Structure

```
backend/
├── main.py          ← FastAPI app, CORS, router registration
├── agent.py         ← Loads .env, initializes llm + tools + agent_executor
├── models.py        ← Pydantic schemas for request/response
├── history.py       ← In-memory query history store
├── routes/
│   ├── chat.py      ← POST /chat
│   ├── history.py   ← GET /history
│   ├── tools.py     ← GET /tools
│   └── database.py  ← GET /db/tables, GET /db/users, POST /db/query
└── requirements.txt
```

---

## 4. Pydantic Models

```python
# models.py

class ChatRequest(BaseModel):
    question: str

class ChatResponse(BaseModel):
    answer: str
    tool_used: str | None
    query_id: str
    timestamp: str
    duration_ms: int

class SQLQueryRequest(BaseModel):
    sql: str

class SQLQueryResponse(BaseModel):
    columns: list[str]
    rows: list[list]
    row_count: int

class ToolInfo(BaseModel):
    name: str
    description: str

class HistoryEntry(BaseModel):
    query_id: str
    question: str
    answer: str
    tool_used: str | None
    timestamp: str
```

---

## 5. CORS Configuration

The FastAPI server must allow requests from the React dev server (`localhost:5173`)
and any production domain.

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## 6. Agent Initialization Strategy

The agent is **initialized once at startup** (not per-request) to avoid re-loading
the embedding model and Pinecone connection on every call.

```python
# agent.py — loaded once when FastAPI starts
agent_executor = None

def get_agent():
    global agent_executor
    if agent_executor is None:
        agent_executor = build_agent()   # loads llm, tools, pinecone, etc.
    return agent_executor
```

---

## 7. Tool Detection

After the agent runs, we inspect the intermediate steps to determine which tool was used:

```python
result = agent_executor.invoke({"input": question, "return_intermediate_steps": True})
steps = result.get("intermediate_steps", [])
tool_used = steps[0][0].tool if steps else None
```

---

## 8. Requirements

```
fastapi>=0.110.0
uvicorn>=0.29.0
python-dotenv>=1.0.0
langchain>=0.3.0
langchain-community>=0.3.0
langchain-google-genai>=2.0.0
langchain-pinecone>=0.2.0
langchain-huggingface>=0.1.0
langchain-classic>=0.1.0
pinecone>=5.0.0
sentence-transformers>=3.0.0
sqlalchemy>=2.0.0
ddgs>=9.0.0
wikipedia>=1.4.0
arxiv==1.4.8
```

---

## 9. Running the Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

API docs auto-generated at: `http://localhost:8000/docs`

---

## Next → [Phase 3: Chat UI](./phase3-chat-ui.md)
