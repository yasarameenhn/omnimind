# Phase 3 — Chat UI

## 1. Purpose

A clean, ChatGPT-style chat interface where the user can type questions,
see OmniMind's answers, and identify which tool was used for each response.

---

## 2. UI Layout

```
┌─────────────────────────────────────────────────────────┐
│  Navbar                                                 │
│  [🧠 OmniMind]                          [Dashboard →]   │
├──────────┬──────────────────────────────────────────────┤
│          │                                              │
│ Sidebar  │           Chat Window                        │
│          │                                              │
│ 🔍 RAG   │  ┌──────────────────────────────────────┐   │
│ 🗃 SQL   │  │  OmniMind                            │   │
│ 🌐 Web   │  │  Hello! I'm OmniMind. Ask me         │   │
│ 📖 Wiki  │  │  anything about your insurance       │   │
│ 📄 Arxiv │  │  policy, users, news, or research.   │   │
│          │  └──────────────────────────────────────┘   │
│          │                                              │
│          │  ┌──────────────────────────────────────┐   │
│          │  │  You                                 │   │
│          │  │  List all inactive users             │   │
│          │  └──────────────────────────────────────┘   │
│          │                                              │
│          │  ┌──────────────────────────────────────┐   │
│          │  │  OmniMind  [🗃 sql_database]          │   │
│          │  │  Here are the inactive users:        │   │
│          │  │  • Bob Smith — bob@email.com         │   │
│          │  │  • Eva Martinez — eva@email.com      │   │
│          │  │  ...                                 │   │
│          │  └──────────────────────────────────────┘   │
│          │                                              │
│          │  ┌────────────────────────────────────┐     │
│          │  │ Type your question...    [Send →]  │     │
│          │  └────────────────────────────────────┘     │
└──────────┴──────────────────────────────────────────────┘
```

---

## 3. Components

### `ChatPage.jsx`
- Top-level page component
- Renders `Sidebar`, `ChatWindow`, `InputBar`
- Holds message list in Zustand store

---

### `ChatWindow.jsx`
- Scrollable message list
- Auto-scrolls to bottom on new message
- Shows a typing indicator (`...`) while waiting for response
- Renders `MessageBubble` for each message

---

### `MessageBubble.jsx`
- Two variants: `user` (right-aligned, blue) and `agent` (left-aligned, white/gray)
- Agent messages show a **tool badge** (e.g., `🗃 sql_database`)
- Supports markdown rendering for formatted answers
- Shows timestamp on hover

**Tool badge colors:**

| Tool | Badge Color |
|------|-------------|
| `insurance_policy_search` | Purple |
| `sql_database` | Blue |
| `duckduckgo_search` | Orange |
| `wikipedia` | Green |
| `arxiv` | Red |
| _(no tool)_ | Gray |

---

### `InputBar.jsx`
- Text input + Send button
- Disabled while a response is loading
- Pressing `Enter` submits the question
- Clears input after submission

---

### `Sidebar.jsx`
- Lists all 5 active tools with icons
- Each item shows tool name and a short description
- Clicking a tool pre-fills a sample question in the InputBar

**Sample questions per tool:**

| Tool | Sample Question |
|------|----------------|
| RAG | "What does the handbook say about deductibles?" |
| SQL | "List all inactive users with their emails." |
| Web | "What are the latest AI news headlines?" |
| Wiki | "What is reinsurance?" |
| Arxiv | "Find papers on retrieval augmented generation." |

---

### `Navbar.jsx`
- Left: OmniMind logo + name
- Right: Link to Dashboard page

---

## 4. State Management (Zustand)

```js
// store/useStore.js

{
  messages: [
    {
      id: "uuid",
      role: "user" | "agent",
      content: "...",
      tool_used: "sql_database" | null,
      timestamp: "2026-05-24T..."
    }
  ],
  isLoading: false,
  addMessage: (msg) => ...,
  setLoading: (bool) => ...,
  clearChat: () => ...
}
```

---

## 5. API Call

```js
// api/client.js

export async function sendQuestion(question) {
  const res = await axios.post(`${import.meta.env.VITE_API_BASE_URL}/chat`, {
    question,
  });
  return res.data; // { answer, tool_used, query_id, timestamp, duration_ms }
}
```

---

## 6. Loading / Error States

| State | UI Behavior |
|-------|-------------|
| Loading | Show animated `...` typing indicator in chat |
| Rate limit (429) | Show red banner: "OmniMind is busy, retrying..." |
| Network error | Show red banner: "Could not reach the server." |
| Empty answer | Show: "I couldn't find an answer. Try rephrasing." |

---

## 7. Styling Notes

- Background: `bg-gray-950` (dark mode)
- User bubble: `bg-blue-600 text-white rounded-2xl`
- Agent bubble: `bg-gray-800 text-gray-100 rounded-2xl`
- Input bar: `bg-gray-900 border border-gray-700`
- Font: Inter (via Google Fonts or Tailwind default)
- Responsive: works on desktop and tablet (mobile is stretch goal)

---

## 8. File Checklist

```
frontend/src/
├── pages/ChatPage.jsx
├── components/Chat/
│   ├── ChatWindow.jsx
│   ├── MessageBubble.jsx
│   └── InputBar.jsx
├── components/Layout/
│   ├── Sidebar.jsx
│   └── Navbar.jsx
├── store/useStore.js
└── api/client.js
```

---

## Next → [Phase 4: Dashboard](./phase4-dashboard.md)
