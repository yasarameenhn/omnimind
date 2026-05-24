# 03 — Architecture

This document describes OmniMind's architecture at three levels: **System** (black box), **Component** (white box), and **Deployment** (where things run).

## 3.1 System-Level (C4 Context)

```mermaid
flowchart LR
    subgraph External
      user([User])
      pdfs[[Insurance<br/>PDFs]]
    end

    subgraph OmniMind
      app[OmniMind Agent App<br/>Jupyter / LangChain]
    end

    subgraph "Cloud Services"
      pinecone[(Pinecone<br/>Vector DB)]
      gemini[Google Gemini API]
      ddg[DuckDuckGo]
      wiki[Wikipedia API]
      arxiv[Arxiv API]
    end

    user -- asks question --> app
    app -- answer + citations --> user
    pdfs -- ingested by --> app
    app <-- vectors --> pinecone
    app <-- chat completion --> gemini
    app <-- search --> ddg
    app <-- lookup --> wiki
    app <-- papers --> arxiv
```

## 3.2 Component-Level (C4 Container)

```mermaid
flowchart TB
    subgraph Ingestion["Ingestion Pipeline (notebook 01)"]
      L[PyPDFDirectoryLoader] --> CH[RecursiveCharacterTextSplitter]
      CH --> E1[HuggingFaceEmbeddings<br/>MiniLM-L6-v2]
      E1 --> VS1[PineconeVectorStore.from_documents]
    end

    subgraph Runtime["Agent Runtime (notebook 02)"]
      direction TB
      Q[/User Query/] --> AE[AgentExecutor]
      AE --> LLM[ChatGoogleGenerativeAI<br/>gemini-2.5-flash]
      LLM -- tool_calls --> TOOLS
      subgraph TOOLS["Tool Belt"]
        T1[insurance_policy_search<br/>create_retriever_tool]
        T2[duckduckgo_search]
        T3[wikipedia]
        T4[arxiv]
        T5[SQL chain<br/>Phase 2]
      end
      T1 --> R[PineconeVectorStore<br/>as_retriever k=4]
      R --> E2[HuggingFaceEmbeddings]
      E2 --> PIN[(Pinecone Index<br/>rag-project)]
      VS1 --> PIN
      TOOLS -- observation --> AE
      AE --> ANS[/Final Answer + Citations/]
    end
```

## 3.3 Class / Object Diagram (key LangChain objects)

```mermaid
classDiagram
    class AgentExecutor {
      +agent
      +tools: List~Tool~
      +verbose: bool
      +max_iterations: int
      +invoke(input) dict
    }
    class ToolCallingAgent {
      +llm
      +tools
      +prompt: ChatPromptTemplate
    }
    class ChatGoogleGenerativeAI {
      +model: str
      +temperature: float
      +invoke(messages)
    }
    class PineconeVectorStore {
      +index_name
      +embedding
      +as_retriever(k)
      +similarity_search(query, k)
    }
    class HuggingFaceEmbeddings {
      +model_name
      +embed_query(text)
      +embed_documents(list)
    }
    class Tool {
      <<interface>>
      +name: str
      +description: str
      +invoke(args)
    }
    class RetrieverTool
    class DuckDuckGoSearchRun
    class WikipediaQueryRun
    class ArxivQueryRun

    AgentExecutor --> ToolCallingAgent
    ToolCallingAgent --> ChatGoogleGenerativeAI
    ToolCallingAgent --> Tool
    Tool <|.. RetrieverTool
    Tool <|.. DuckDuckGoSearchRun
    Tool <|.. WikipediaQueryRun
    Tool <|.. ArxivQueryRun
    RetrieverTool --> PineconeVectorStore
    PineconeVectorStore --> HuggingFaceEmbeddings
```

## 3.4 Deployment View

```mermaid
flowchart LR
    subgraph LocalMachine["Local Machine (Windows)"]
      JN[Jupyter Notebook<br/>Python 3.11 venv]
      EMB[MiniLM model<br/>cached locally]
      ENV[.env file]
    end

    subgraph Internet
      PINE[Pinecone Serverless<br/>AWS us-east-1]
      GAPI[Google Gemini API]
      DDG[DuckDuckGo]
      WIKI[Wikipedia]
      ARX[Arxiv]
    end

    JN <--> PINE
    JN <--> GAPI
    JN <--> DDG
    JN <--> WIKI
    JN <--> ARX
    JN -.reads.-> ENV
    JN -.uses.-> EMB
```

## 3.5 Agent Decision Flow

```mermaid
flowchart TD
    Q[User Query] --> A{Classify intent}
    A -->|insurance / policy / claim| T1[insurance_policy_search]
    A -->|current event / news| T2[duckduckgo_search]
    A -->|definition / concept| T3[wikipedia]
    A -->|research / paper| T4[arxiv]
    A -->|structured / records| T5[SQL tool]
    A -->|casual / simple| DIR[Answer directly from LLM]
    A -->|multi-topic| MULTI[Call multiple tools in sequence]

    T1 --> SYN[Synthesize answer + citation]
    T2 --> SYN
    T3 --> SYN
    T4 --> SYN
    T5 --> SYN
    MULTI --> SYN
    DIR --> SYN
    SYN --> OUT[Final Answer to User]
```

## 3.6 State Diagram (one query)

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Thinking : user submits query
    Thinking --> ToolCalling : LLM decides tool
    Thinking --> Answering : no tool needed
    ToolCalling --> Observing : tool returns
    Observing --> Thinking : more tools needed?
    Observing --> Answering : enough context
    Answering --> [*] : final answer streamed
```
