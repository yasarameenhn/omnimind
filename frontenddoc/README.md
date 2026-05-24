# OmniMind Frontend Documentation

This folder contains the design and specification documents for the OmniMind React frontend.
Each phase is documented before implementation.

## Phases

| Phase | Document | Status |
|-------|----------|--------|
| 1 | [Architecture & Setup](./phase1-architecture.md) | ✅ Documented |
| 2 | [FastAPI Backend](./phase2-fastapi-backend.md) | ✅ Documented |
| 3 | [Chat UI](./phase3-chat-ui.md) | ✅ Documented |
| 4 | [Dashboard](./phase4-dashboard.md) | ✅ Documented |
| — | [Security, Rate Limiting & Load Balancing](./security.md) | ✅ Documented |

## Tech Stack Summary

| Layer | Technology |
|-------|-----------|
| Frontend framework | React 18 + Vite |
| Styling | TailwindCSS |
| UI components | shadcn/ui |
| Icons | Lucide React |
| HTTP client | Axios |
| State management | Zustand |
| Backend | FastAPI (Python) |
| Agent | LangChain AgentExecutor (existing) |
| Database | SQLite (`combined.db`) |
