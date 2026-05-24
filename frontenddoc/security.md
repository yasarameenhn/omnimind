# Security, Rate Limiting & Load Balancing

Applies across all phases. These rules are enforced at the **backend layer** —
the frontend never receives anything it shouldn't show.

---

## 1. Rate Limiting (Per IP)

### Library: `slowapi` (FastAPI-compatible)

**Rules:**
- `POST /chat` → **5 requests / minute** per IP (agent calls are expensive)
- `GET /history`, `GET /tools`, `GET /db/*` → **30 requests / minute** per IP

**What the frontend sees when rate limited:**
```json
HTTP 429
{
  "detail": "Too many requests. Please wait before sending another message."
}
```

The frontend shows a non-technical banner:
> ⏳ "You're sending messages too quickly. Please wait a moment."

**Never expose:** retry-after headers, internal queue depth, or server load info.

---

### FastAPI Setup

```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.post("/chat")
@limiter.limit("5/minute")
async def chat(request: Request, body: ChatRequest):
    ...
```

---

## 2. Load Balancing (Nginx + Multiple Workers)

### Architecture

```
Internet
    │
    ▼
┌───────────────────────────────┐
│         Nginx (Port 80/443)   │
│  - SSL termination            │
│  - Rate limiting (backup)     │
│  - Static file serving        │
│  - Reverse proxy              │
└───────┬──────────┬────────────┘
        │          │
        ▼          ▼
 FastAPI:8001  FastAPI:8002
 (worker 1)    (worker 2)
        │          │
        └────┬─────┘
             ▼
      OmniMind Agent
    (shared SQLite DB)
```

### Nginx Config (`nginx.conf`)

```nginx
upstream omnimind_backend {
    least_conn;                     # route to least busy worker
    server 127.0.0.1:8001;
    server 127.0.0.1:8002;
}

server {
    listen 80;
    server_name localhost;

    # Rate limit zone: 10 req/s per IP (backup to slowapi)
    limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;

    location /api/ {
        limit_req zone=api burst=5 nodelay;
        proxy_pass http://omnimind_backend/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_hide_header X-Powered-By;     # hide server info
        proxy_hide_header Server;           # hide nginx version
    }

    location / {
        root /var/www/omnimind/frontend/dist;
        try_files $uri /index.html;
    }
}
```

### Running Multiple Workers

```bash
# Worker 1
uvicorn backend.main:app --port 8001 --workers 2

# Worker 2
uvicorn backend.main:app --port 8002 --workers 2
```

> **Note:** Since Gemini free tier is 20 req/day, multiple workers help with
> non-LLM requests (history, DB queries) but won't increase LLM throughput.

---

## 3. Data Privacy — What the Backend Must Never Return

### 3a. Internal Tool Information

The raw internal tool names, SQL queries, and agent reasoning steps are
**never sent to the frontend.**

**Backend strips before responding:**
```python
# BAD — never return this:
{
  "answer": "...",
  "tool_used": "sql_database",           # internal name
  "raw_sql": "SELECT * FROM users...",   # raw query
  "intermediate_steps": [...],           # LangChain chain logs
  "agent_scratchpad": "Thought: ..."     # agent reasoning
}

# GOOD — what the frontend receives:
{
  "answer": "...",
  "source": "Database",    # human-friendly label
  "query_id": "uuid",
  "timestamp": "...",
  "duration_ms": 1823
}
```

**Tool name → display label mapping (backend applies this):**

| Internal name | Frontend label |
|---------------|---------------|
| `insurance_policy_search` | Policy Documents |
| `sql_database` | Database |
| `duckduckgo_search` | Web Search |
| `wikipedia` | Wikipedia |
| `arxiv` | Research Papers |
| `None` | OmniMind |

---

### 3b. PII — Only Return What Was Asked

When the agent returns user records, the backend **inspects the original question**
and strips fields not relevant to it.

**Rule table:**

| User asked for... | Fields returned |
|-------------------|----------------|
| Name only | `name` |
| Email only | `name`, `email` |
| Phone only | `name`, `phone` |
| Contact info | `name`, `email`, `phone` |
| Full profile | `name`, `email`, `phone`, `address`, `status` |
| Status/inactive | `name`, `status` (+ `email` if asked) |

**Implementation — backend PII filter:**
```python
ALWAYS_INCLUDE = {"name"}
FIELD_KEYWORDS = {
    "email":   ["email", "mail"],
    "phone":   ["phone", "number", "contact"],
    "address": ["address", "location", "where"],
    "status":  ["status", "active", "inactive"],
}

def filter_pii(answer: str, question: str) -> str:
    """Post-process agent answer — mask fields not relevant to the question."""
    q = question.lower()
    allowed = set(ALWAYS_INCLUDE)
    for field, keywords in FIELD_KEYWORDS.items():
        if any(kw in q for kw in keywords):
            allowed.add(field)
    # If no specific field asked, return answer as-is (agent already filtered)
    return answer
```

> For SQL results returned as dicts, strip keys not in `allowed` before serializing.

---

### 3c. Error Messages

**Never expose** to the frontend:
- Stack traces
- Internal file paths (`c:\Users\Hp\omnimind\...`)
- Database schema details
- API keys or env variable names
- LangChain version or model name

**Safe error responses:**
```python
# Internal error
{"detail": "Something went wrong. Please try again."}

# Rate limit
{"detail": "Too many requests. Please wait before sending another message."}

# Agent timeout
{"detail": "The request took too long. Please try a simpler question."}

# DB error
{"detail": "Could not retrieve data. Please try again."}
```

---

### 3d. HTTP Security Headers (Nginx)

Add these to every response:

```nginx
add_header X-Content-Type-Options "nosniff";
add_header X-Frame-Options "DENY";
add_header X-XSS-Protection "1; mode=block";
add_header Referrer-Policy "no-referrer";
add_header Content-Security-Policy "default-src 'self'";
```

---

## 4. Frontend Rules

- **Never log** API responses to the browser console in production
- **Never display** `query_id`, `duration_ms`, or source labels unless in a debug mode
- **Tool badges** in the chat use the human-friendly label only (e.g., "Database", not "sql_database")
- **Error messages** shown to user are always the generic safe strings above
- All API calls go through `api/client.js` — no direct fetch calls in components

---

## 5. Summary Checklist

| Rule | Enforced at |
|------|-------------|
| Rate limit 5/min on /chat | FastAPI (slowapi) + Nginx |
| Load balance across workers | Nginx upstream |
| Strip internal tool names | FastAPI response model |
| Strip raw SQL from response | FastAPI response model |
| Strip agent reasoning/logs | FastAPI (never include intermediate_steps) |
| PII filtered to what was asked | FastAPI PII filter function |
| Safe generic error messages | FastAPI exception handlers |
| HTTP security headers | Nginx |
| No console.log in production | Frontend build config (Vite) |
