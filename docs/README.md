# OmniMind — Documentation Index

Welcome to the OmniMind project documentation. OmniMind is an **Agentic RAG** assistant built with **LangChain** that uses ReAct-style reasoning to intelligently route user queries to specialized tools.

## Documentation Map

| # | Document | What it covers |
|---|----------|---------------|
| 1 | [Overview](./01_overview.md) | Vision, goals, scope, users |
| 2 | [Requirements](./02_requirements.md) | Functional + non-functional requirements |
| 3 | [Architecture](./03_architecture.md) | High-level + component + deployment diagrams |
| 4 | [Data Flow](./04_data_flow.md) | Sequence diagrams for ingestion & query |
| 5 | [Tech Stack](./05_tech_stack.md) | Libraries, services, versions |
| 6 | [Project Structure](./06_project_structure.md) | Folder + file layout |
| 7 | [Tools Specification](./07_tools_specification.md) | Each tool: I/O, routing rules, examples |
| 8 | [Implementation Plan](./08_implementation_plan.md) | Phases, milestones, Gantt roadmap |
| 9 | [Setup Guide](./09_setup_guide.md) | Step-by-step environment + run instructions |

## TL;DR

```mermaid
flowchart LR
    U[User] --> A[OmniMind Agent<br/>Gemini 2.5 Flash]
    A -->|insurance| R[(Pinecone<br/>RAG)]
    A -->|news| D[DuckDuckGo]
    A -->|concept| W[Wikipedia]
    A -->|research| X[Arxiv]
    A -->|records| S[(SQL DB)]
    R --> A
    D --> A
    W --> A
    X --> A
    S --> A
    A --> U
```

## How to read these docs

1. Start with **Overview** to understand *what* and *why*.
2. Read **Requirements** to see *what it must do*.
3. Read **Architecture** + **Data Flow** to see *how* it works.
4. Use **Setup Guide** when you're ready to run it.

---
**Project owner:** Yasar Ameen
**Last updated:** 2026-05-23
