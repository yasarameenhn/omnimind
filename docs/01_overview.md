# 01 — Project Overview

## 1.1 What is OmniMind?

**OmniMind** is an intelligent, general-purpose AI assistant built using **LangChain's Agentic RAG architecture**. It can answer questions about a user's insurance policies *and* about the wider world, by deciding at runtime which specialized tool to call.

Instead of being a single-purpose chatbot, OmniMind acts like a **router + reasoner**: it inspects each question, picks the right tool, runs it, and synthesizes the final answer.

## 1.2 Vision

> Build a personal AI assistant that gives **accurate, cited** answers about insurance policies from private documents, while also being capable of handling general knowledge, current events, and research queries — all from a single chat interface.

## 1.3 Goals

- **G1.** Answer insurance-policy questions strictly from indexed PDF content (no hallucination).
- **G2.** Fall back to public knowledge tools (web, Wikipedia, Arxiv) for non-insurance questions.
- **G3.** Use a free / low-cost stack (HuggingFace embeddings, DuckDuckGo, Gemini free tier).
- **G4.** Keep the entire system reproducible from two Jupyter notebooks.
- **G5.** Allow future extension (e.g. SQL tool, web UI) without rewriting the core.

## 1.4 Non-Goals (v1)

- ❌ Multi-user authentication / accounts
- ❌ Production web UI (CLI / notebook only for v1)
- ❌ Streaming voice interface
- ❌ Fine-tuning the base LLM

## 1.5 Target Users

| User | Need |
|------|------|
| **Policy holder** | Quickly understand coverage, claim steps, exclusions |
| **Insurance agent** | Look up policy clauses without reading the full PDF |
| **Developer/Student** | Learn an end-to-end Agentic RAG implementation |

## 1.6 Use-Case Diagram

```mermaid
flowchart TB
    user((User))
    subgraph OmniMind System
      uc1[Ask insurance question]
      uc2[Ask general knowledge question]
      uc3[Ask about current events]
      uc4[Ask about research papers]
      uc5[Ask casual question]
    end
    user --> uc1
    user --> uc2
    user --> uc3
    user --> uc4
    user --> uc5
    uc1 -.routes to.-> RAG[(Pinecone RAG)]
    uc2 -.routes to.-> WK[Wikipedia]
    uc3 -.routes to.-> DDG[DuckDuckGo]
    uc4 -.routes to.-> AR[Arxiv]
    uc5 -.no tool.-> LLM[Gemini directly]
```

## 1.7 Success Metrics

| Metric | Target |
|--------|--------|
| Tool-routing accuracy on a 20-query test set | ≥ 90% |
| Insurance answer cites a real chunk from the PDF | 100% |
| Average query latency (Gemini Flash) | ≤ 5 s |
| Cost per 100 queries (embeddings + LLM) | ≈ \$0 (free tiers) |

## 1.8 Key Design Decisions

| Decision | Rationale |
|----------|-----------|
| **Pinecone** over Chroma | Cloud-hosted, no local DB to manage, free tier sufficient |
| **HuggingFace MiniLM** embeddings | Free, local, 384-dim — fast & adequate for policy text |
| **Gemini 2.5 Flash** LLM | Free tier + native tool-calling support in LangChain |
| **Tool-calling agent** over ReAct text agent | More reliable function-calling on Gemini |
| **Jupyter notebooks** for v1 | Easy to teach, demo, and iterate |
