# Phase 4 — Dashboard

## 1. Purpose

A visual overview page showing query history, tool usage statistics,
and a live view of the SQL database (users table + Chinook tables).

---

## 2. UI Layout

```
┌─────────────────────────────────────────────────────────────┐
│  Navbar  [🧠 OmniMind]                        [← Chat]      │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────┐ ┌──────────────┐ ┌───────────────────┐  │
│  │ Total Queries│ │ Tools Used   │ │  Avg Response Time│  │
│  │     24       │ │     5        │ │     1.8s          │  │
│  └──────────────┘ └──────────────┘ └───────────────────┘  │
│                                                             │
│  ┌───────────────────────────┐  ┌───────────────────────┐  │
│  │   Tool Usage (Bar Chart)  │  │  Query History Table  │  │
│  │                           │  │                       │  │
│  │  RAG    ████████ 8        │  │  # | Question | Tool  │  │
│  │  SQL    ██████   6        │  │  1 | List ... | SQL   │  │
│  │  Web    ████     4        │  │  2 | What is | Wiki   │  │
│  │  Wiki   ███      3        │  │  3 | Latest  | Web    │  │
│  │  Arxiv  ██       2        │  │  ...                  │  │
│  └───────────────────────────┘  └───────────────────────┘  │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Users Table  [Filter: All ▾]  [🔍 Search...]        │  │
│  │                                                      │  │
│  │  ID | Name          | Email              | Status   │  │
│  │  1  | Alice Johnson | alice@email.com    | ✅ Active │  │
│  │  2  | Bob Smith     | bob@email.com      | ❌ Inactive│ │
│  │  ...                                                 │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

---

## 3. Components

### `DashboardPage.jsx`
- Top-level page, fetches all data on mount
- Renders stat cards, tool chart, history table, user table

---

### `StatCard.jsx`
- Reusable card showing a number + label
- Props: `{ title, value, icon }`
- Three instances: Total Queries, Tools Used, Avg Response Time

---

### `ToolUsageChart.jsx`
- Horizontal bar chart (built with plain Tailwind divs — no chart library needed)
- Data from `GET /history` — count occurrences of each `tool_used`
- Shows tool name, bar width proportional to count, count number

---

### `QueryHistoryTable.jsx`
- Table of past queries from `GET /history`
- Columns: `#`, `Question` (truncated to 60 chars), `Tool Used` (badge), `Time`, `Duration`
- Sorted newest first
- Paginated (10 rows per page)

---

### `UserTable.jsx`
- Table of users from `GET /db/users`
- Columns: `ID`, `Name`, `Email`, `Phone`, `Status`
- Status shown as colored badge: green = Active, red = Inactive
- Filter dropdown: All / Active / Inactive
- Search input: filters by name or email (client-side)
- Calls `GET /db/users?status=active` or `GET /db/users?status=inactive` on filter change

---

## 4. Data Fetching

All data is fetched on `DashboardPage` mount using `useEffect`:

```js
// On mount
useEffect(() => {
  fetchHistory();   // GET /history
  fetchTools();     // GET /tools
  fetchUsers();     // GET /db/users
}, []);
```

Stored in Zustand:
```js
{
  history: [...],
  tools: [...],
  users: [...],
  dashboardLoading: false
}
```

---

## 5. Stat Card Calculations

| Stat | Calculation |
|------|-------------|
| Total Queries | `history.length` |
| Tools Used | `new Set(history.map(h => h.tool_used)).size` |
| Avg Response Time | `mean(history.map(h => h.duration_ms)) / 1000` → display as `"1.8s"` |

---

## 6. Tool Badge Colors (same as Chat UI)

| Tool | Color |
|------|-------|
| `insurance_policy_search` | Purple |
| `sql_database` | Blue |
| `duckduckgo_search` | Orange |
| `wikipedia` | Green |
| `arxiv` | Red |

---

## 7. Styling Notes

- Same dark theme as Chat UI (`bg-gray-950`)
- Stat cards: `bg-gray-900 rounded-xl p-6 border border-gray-800`
- Tables: `bg-gray-900` with `hover:bg-gray-800` row highlight
- Charts: pure Tailwind — colored `div` bars with `w-[X%]` dynamic width
- Status badges: `bg-green-900 text-green-300` / `bg-red-900 text-red-300`

---

## 8. File Checklist

```
frontend/src/
├── pages/DashboardPage.jsx
├── components/Dashboard/
│   ├── Dashboard.jsx
│   ├── StatCard.jsx
│   ├── ToolUsageChart.jsx
│   ├── QueryHistoryTable.jsx
│   └── UserTable.jsx
└── store/useStore.js        (extend with dashboard state)
```

---

## 9. Routing

```jsx
// App.jsx
<Routes>
  <Route path="/"          element={<ChatPage />} />
  <Route path="/dashboard" element={<DashboardPage />} />
</Routes>
```

---

## Summary — All 4 Phases Complete

| Phase | What gets built |
|-------|----------------|
| 1 | Architecture, folder structure, data flow, tech stack |
| 2 | FastAPI backend with 6 endpoints wrapping the OmniMind agent |
| 3 | React Chat UI — chat window, tool badges, sidebar, input bar |
| 4 | React Dashboard — stat cards, tool chart, query history, users table |
