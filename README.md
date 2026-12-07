# Agent AI Customer 360

## From questions to governed, evidence-based answers

This repository is a practical learning journey and a demo blueprint for an
agentic AI customer-360 application. It shows how separate experiments in
document retrieval, database analysis, tool calling, structured judgement,
evaluation, asynchronous orchestration, and Streamlit can be assembled into a
single governed experience.

The repository deliberately keeps examples organized by learning module. That
makes it easy to understand one concept at a time, compare implementation
patterns, and later promote the strongest experiments into production
components.

> **Demo status**
>
> The repository contains the major building blocks of the target system:
> RAG, SQL agents, stock tools, JEV/typed judgements, DeepEval, retrieval
> optimization, persistent agent sessions, and Streamlit interfaces. It does
> **not yet contain a complete production system with one unified runtime**.
> The README distinguishes implemented demonstrations, integration scaffolds,
> and recommended next steps.

---

## Table of contents

- [The story](#the-story)
- [What the repository demonstrates](#what-the-repository-demonstrates)
- [End-to-end target architecture](#end-to-end-target-architecture)
- [The governed request journey](#the-governed-request-journey)
- [RAG: grounding the answer in enterprise knowledge](#rag-grounding-the-answer-in-enterprise-knowledge)
- [DeepEval: turning quality into measurable evidence](#deepeval-turning-quality-into-measurable-evidence)
- [JEV: structured judgements and typed evaluation](#jev-structured-judgements-and-typed-evaluation)
- [Agents, tools, SQL, and asynchronous orchestration](#agents-tools-sql-and-asynchronous-orchestration)
- [Streamlit: the demonstration experience](#streamlit-the-demonstration-experience)
- [MCP readiness and RAG MCP focus](#mcp-readiness-and-rag-mcp-focus)
- [PII masking and guardrails](#pii-masking-and-guardrails)
- [Governance model](#governance-model)
- [Repository map](#repository-map)
- [Getting started](#getting-started)
- [Demo walkthrough](#demo-walkthrough)
- [Quality and coverage](#quality-and-coverage)
- [Development workflow](#development-workflow)
- [Productionization roadmap](#productionization-roadmap)
- [Known limitations](#known-limitations)

---

## The story

Imagine a customer asks:

> “How many annual-leave days can I carry forward, and has the policy changed?”

That question should not be solved by a model’s memory. It needs a governed
journey:

1. The application identifies the intent: an HR policy question.
2. An orchestrator decides that document retrieval is the right capability.
3. The RAG service finds relevant chunks from the policy PDFs.
4. The response model receives the retrieved evidence and is instructed not to
   invent facts outside it.
5. JEV-style structured questions classify properties such as urgency, category,
   sentiment, or answerability when those signals are useful.
6. DeepEval checks answer relevance, faithfulness, contextual precision, and
   contextual recall.
7. A Streamlit interface presents the answer and, where implemented, the tool
   trace for transparency.
8. Governance controls decide which data can enter the model, which tools can
   run, and what telemetry may be recorded.

The same pattern supports a database-oriented customer-360 question:

> “Show the top ten customers by revenue and include the department responsible
> for the related product.”

In that path, the orchestrator selects SQL/schema tools rather than policy
documents, uses database metadata to construct a query, and executes the
result. The value of the design is not a single prompt; it is the controlled
selection and composition of evidence, tools, agents, and evaluation.

---

## What the repository demonstrates

| Capability | Repository evidence | Current status |
| --- | --- | --- |
| PDF ingestion and chunking | `day-RAG`, `SDK/working_rag.py`, `Evals_Day-8/rag.py` | Implemented as examples |
| OpenAI embeddings | RAG and PostgreSQL ingestion scripts | Implemented |
| Persistent Chroma retrieval | `day-RAG`, `SDK`, `Evals_Day-8` | Implemented |
| PostgreSQL vector retrieval | `day-RAG/postgres_demos` and `RAG/postgres_demos` | Implemented as examples |
| Keyword retrieval with BM25 | `RAG-Optimize/bm25_keyword_search.py` | Implemented |
| Hybrid retrieval | `RAG-Optimize/hybrid-searching.py` | Partial demo combining selected candidates |
| Cross-encoder reranking | `RAG-Optimize/reranking.py`, `Evals_Day-8/rag.py` | Implemented |
| Golden-question datasets | `Evals_Day-8/dataset/dataset.jsonl` | Implemented |
| DeepEval metrics | `Evals_Day-8/rag.py`, `Evals_Day-8/test_app.py` | Implemented |
| Typed JEV-style extraction | `JEV` | Implemented through `TypeSafeClient` |
| Multi-agent orchestration | `SDK/06-simple-multiagent.py` | Implemented |
| SQLite conversation memory | `SDK/04-sqlite-based.py`, `SDK/05-adavnce-sqlite.py`, `SDK/06-simple-multiagent.py` | Implemented |
| Async tool orchestration | `day2-asyncproject` and `day-2/asyncproject` | Implemented |
| SQL/stock function tools | `day-0`, `day-2`, `day2-asyncproject` | Implemented |
| Streamlit demo | `day-0/3-streamlit.py`, `day-2/asyncproject/2-streamlit-app.py`, `my-app/app.py` | Implemented as separate demos |
| LangChain and structured output | `Lanchain-day-10` | Implemented as learning examples |
| Databricks agent learning | `Agent_learning` | Implemented notebook/code material |
| FastMCP dependency | `pyproject.toml`, `requirements.txt` | Dependency available |
| Active MCP server/client flow | `MCP` is currently empty; no FastMCP implementation found | Not implemented |
| PII masking and redaction | No ingestion, query, tool-input, or output-redaction pipeline found | Not implemented |
| Production security boundary | No centralized policy, auth, rate-limit, or audit service found | Roadmap item |

---

## End-to-end target architecture

The following diagram describes the architecture the repository is building
toward. Solid concepts correspond to existing demonstrations; the governance
and transport layers identify the missing integration work explicitly.

```mermaid
flowchart LR
    U[User] --> UI[Streamlit or Client UI]
    UI --> G1[Input Guardrails]
    G1 --> PII[PII Detection and Masking]
    PII --> O[Orchestrator Agent]

    O -->|Policy or document question| RAG[RAG Service]
    O -->|Data question| SQL[SQL and Schema Tools]
    O -->|Market data question| MARKET[Stock Tool]
    O -->|Needs typed analysis| JEV[JEV Structured Judgement]

    RAG --> INGEST[PDF Loader and Chunker]
    INGEST --> EMB[Embedding Model]
    EMB --> VDB[(Chroma or PostgreSQL Vector Store)]
    VDB --> RET[Semantic / BM25 / Hybrid Retrieval]
    RET --> RERANK[Cross-Encoder Reranking]
    RERANK --> CTX[Evidence Context]

    SQL --> DB[(PostgreSQL)]
    MARKET --> EXT[External Market Data]

    CTX --> LLM[Response Model]
    DB --> LLM
    EXT --> LLM
    JEV --> LLM
    LLM --> G2[Output Guardrails]
    G2 --> UI

    UI -. demo evidence .-> DEEPEVAL[DeepEval Quality Gates]
    G1 -. audit event .-> AUDIT[(Audit and Observability)]
    O -. trace .-> AUDIT
    G2 -. safety event .-> AUDIT
```

### Architectural boundaries

The proposed target has four intentional boundaries:

1. **Presentation boundary**
   Streamlit demonstrates chat, generated SQL, query output, and tool traces.

2. **Reasoning and orchestration boundary**
   Agents decide which specialist tool or capability is required.

3. **Evidence boundary**
   RAG, database tools, and external APIs provide evidence. The model should not
   become an unsupported source of truth.

4. **Governance boundary**
   Input classification, PII masking, authorization, safe tool execution,
   output inspection, audit, and evaluation happen consistently across every
   path.

---

## The governed request journey

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant UI as Streamlit
    participant GuardIn as Input Guardrails
    participant Orchestrator
    participant Tool as RAG / SQL / Stock Tool
    participant Model
    participant GuardOut as Output Guardrails
    participant Eval as DeepEval

    User->>UI: Natural-language question
    UI->>GuardIn: Validate, classify, and mask sensitive data
    GuardIn->>Orchestrator: Sanitized request + policy context
    Orchestrator->>Orchestrator: Select route and allowed tools
    Orchestrator->>Tool: Request controlled evidence
    Tool-->>Orchestrator: Documents, rows, or market data
    Orchestrator->>Model: Prompt + evidence + constraints
    Model-->>GuardOut: Draft answer
    GuardOut->>UI: Approved answer, citations, and disclosure
    UI-->>User: Grounded response

    opt Evaluation dataset or quality-gate run
        UI->>Eval: Question, answer, expected output, retrieved context
        Eval-->>UI: Relevancy, faithfulness, precision, recall
    end
```

---

## RAG: grounding the answer in enterprise knowledge

### The retrieval story

The RAG experiments begin with HR policy documents:

- employee termination and remuneration policy;
- enterprise policy;
- HR policy.

The documents are loaded from PDF files, split into overlapping chunks, embedded,
stored, retrieved, and supplied to a response model. Several demonstrations use
the same core loop but change the retrieval strategy or storage technology.

```mermaid
flowchart LR
    P[Policy PDF] --> L[PyMuPDF Loader]
    L --> C[Recursive Text Chunking]
    C --> E[text-embedding-3-small]
    E --> S[(ChromaDB or PostgreSQL)]
    Q[User Query] --> QE[Query Embedding]
    QE --> S
    S --> R[Top-K Relevant Chunks]
    R --> RR[Optional BM25 + Reranking]
    RR --> PR[Grounded Prompt]
    PR --> A[Answer]
```

### Implemented RAG variants

#### 1. Basic and persistent RAG

The `day-RAG` module demonstrates:

- PDF loading;
- recursive chunking;
- 300-dimension embeddings with `text-embedding-3-small`;
- persistent Chroma collections;
- nearest-neighbour retrieval;
- a response prompt instructing the model to use only retrieved context.

The `SDK/working_rag.py` version exposes retrieval as an agent function tool so a
specialist HR agent can call it during multi-agent execution.

#### 2. PostgreSQL vector RAG

The `day-RAG/postgres_demos` and `RAG/postgres_demos` modules demonstrate a
PostgreSQL-backed vector path:

- ingest chunk text and embeddings into a table;
- compare vectors with PostgreSQL vector-distance operators;
- select the nearest policy passages;
- generate a concise summary from retrieved rows.

This variant is useful when vector search and transactional business data need
to share an operational database platform.

#### 3. Retrieval optimization

`RAG-Optimize` explores three important retrieval ideas:

- **BM25 keyword search** for lexical matching;
- **vector similarity search** for semantic matching;
- **cross-encoder reranking** for query-to-document relevance.

```mermaid
flowchart TB
    Q[Query] --> B[BM25 Candidate Set]
    Q --> V[Vector Candidate Set]
    B --> U[Merge and Deduplicate]
    V --> U
    U --> X[Cross-Encoder Reranker]
    X --> K[Top-K Evidence]
```

The current `RAG-Optimize/hybrid-searching.py` sample uses a simplified vector
candidate list for the small in-memory document set. A production hybrid search
would call an actual vector index and combine scores using a documented fusion
strategy, such as reciprocal-rank fusion or normalized weighted scores.

### RAG governance principles

A governed RAG flow should enforce these rules:

- index only approved source locations;
- preserve document identity and source metadata;
- apply the user’s permissions before and during retrieval;
- remove or tokenize sensitive values before embedding;
- avoid indexing secrets or private operational payloads;
- prompt the model to answer only from retrieved evidence;
- return source citations and retrieval metadata;
- test the pipeline with answer, retrieval, and safety metrics;
- establish retention and deletion rules for vector records.

---

## DeepEval: turning quality into measurable evidence

DeepEval is the repository’s quality evidence layer. Instead of assuming a RAG
answer is good because it sounds fluent, the evaluation module compares the
question, expected answer, generated answer, and retrieved context.

### Metrics demonstrated

| Metric | What it tests |
| --- | --- |
| Answer Relevancy | Does the generated answer address the question? |
| Faithfulness | Is the answer supported by retrieved evidence? |
| Contextual Recall | Did retrieval bring back the context needed for the expected answer? |
| Contextual Precision | Are relevant chunks ranked ahead of irrelevant chunks? |
| `GEval` Correctness | Does an actual output match the intended expected output? |

The main evaluation flow in `Evals_Day-8/rag.py` performs:

```mermaid
flowchart LR
    G[Golden JSONL Questions] --> T[Test Cases]
    RAG[RAG Pipeline] --> A[Actual Answers]
    RAG --> C[Retrieval Context]
    G --> E[Expected Answers]
    A --> T
    E --> T
    C --> T
    T --> D[DeepEval]
    D --> M1[Answer Relevancy]
    D --> M2[Faithfulness]
    D --> M3[Contextual Recall]
    D --> M4[Contextual Precision]
    M1 --> R[Pass / Fail Evidence]
    M2 --> R
    M3 --> R
    M4 --> R
```

The current metrics use a threshold of `0.7` in the main RAG evaluation. Stored
DeepEval run files provide local evidence from prior demonstrations, but they
should be treated as experimental history rather than production certification.

### Golden dataset

`Evals_Day-8/dataset/dataset.jsonl` stores question and expected-answer pairs.
This is an important governance artifact because it creates a repeatable
behavioral contract for:

- prompt changes;
- embedding-model changes;
- chunk-size or overlap changes;
- retrieval-strategy changes;
- reranker changes;
- new model versions.

For production use, each golden record should eventually include:

- an identifier;
- a data classification;
- source-document references;
- expected answer and acceptance notes;
- the expected route (RAG, SQL, or tool);
- approved PII handling;
- an owner and review date.

---

## JEV: structured judgements and typed evaluation

The `JEV` folder contains focused examples built with `TypeSafeClient`. These
examples turn free-form text into controlled outputs:

- `Noul`: a true/false or binary-style judgement;
- `Choice`: a categorical classification from approved criteria;
- `Score`: an ordered rating based on supplied descriptions.

The repository uses those primitives for practical customer-360 decisions:

| Example | Structured outputs |
| --- | --- |
| Support triage | urgency, team, user mood |
| Delivery complaint | severity, escalation, department, return reason, shipping issue, requested resolution, tone |
| Product review analysis | category presence, main category, and satisfaction scores |
| RAG eligibility check | category, sentiment, urgency, and whether context can answer the query |

```mermaid
flowchart LR
    I[Unstructured Customer Text] --> T[TypeSafe Questions]
    T --> B[Noul]
    T --> C[Choice]
    T --> S[Score]
    B --> J[Typed Judgement Object]
    C --> J
    S --> J
    J --> ROUTE[Routing]
    J --> SLA[Prioritization]
    J --> ANALYTICS[Customer Analytics]
    J --> REVIEW[Human Review]
```

JEV is useful as a bridge between natural language and deterministic workflow
logic. A workflow should not infer business meaning from arbitrary model prose
when it can request explicit, schema-like results.

### JEV versus DeepEval

The two evaluation concepts serve different purposes:

- **JEV examples classify or score live application content** so a workflow can
  decide what to do next.
- **DeepEval checks the quality of a generated answer or RAG pipeline** by
  comparing it against evidence and expected behavior.

Together, they support both **runtime routing** and **offline quality control**.

---

## Agents, tools, SQL, and asynchronous orchestration

### Multi-agent demonstration

`SDK/06-simple-multiagent.py` demonstrates an orchestrator with two specialists:

- an **SQL Agent** for database work;
- an **HR Agent** for policy/document retrieval.

The orchestrator decides which specialist to invoke. Tool access includes:

- table discovery;
- schema inspection;
- query execution;
- RAG similarity search.

Conversation state is persisted through `AdvancedSQLiteSession`.

```mermaid
flowchart TB
    Q[User Question] --> O[Orchestrator Agent]
    O --> SA[SQL Agent]
    O --> HA[HR Agent]

    SA --> LT[List Tables]
    SA --> GS[Get Schema]
    SA --> EQ[Execute Query]
    LT --> DB[(PostgreSQL)]
    GS --> DB
    EQ --> DB

    HA --> SR[Similarity Search Tool]
    SR --> V[(ChromaDB)]

    SA --> OUT[Final Answer]
    HA --> OUT
    OUT --> MEM[(SQLite Conversation Memory)]
```

### Asynchronous tool calls

`day2-asyncproject` and `day-2/asyncproject` show a lower-level agent loop:

1. submit the prompt and function definitions to the model;
2. inspect returned function calls;
3. execute independent calls concurrently with `asyncio.gather`;
4. return function results to the model;
5. continue until the model produces the final output;
6. execute the generated SQL in the database path.

This pattern provides the clearest current blueprint for the Streamlit
multi-tool agent demonstration.

### Tool governance requirements

The learning examples prioritize showing the agent loop. Before production use,
the tool boundary should add:

- strict allowlists for callable tools and database operations;
- read-only database roles for analytics;
- query validation and forbidden-statement checks;
- parameterized SQL rather than string interpolation;
- per-tool timeouts and budgets;
- row limits and data-loss prevention;
- user authorization checks;
- PII filtering of tool inputs and outputs;
- structured audit logs with sensitive values excluded.

---

## Streamlit: the demonstration experience

Streamlit gives the repository a lightweight way to turn experiments into a
visible product story.

### Main agentic SQL demo

`day-2/asyncproject/2-streamlit-app.py` provides the strongest integrated UI:

- a natural-language question form;
- asynchronous agent/tool execution;
- schema and table-discovery tools;
- a stock-information tool;
- generated SQL visibility;
- a tool-calling trace;
- query-result display;
- session-state persistence for the last result.

```mermaid
flowchart LR
    U[User] --> F[Question Form]
    F --> LOOP[Async Agent Loop]
    LOOP --> T1[Schema Tool]
    LOOP --> T2[Table Tool]
    LOOP --> T3[Stock Tool]
    T1 --> LOOP
    T2 --> LOOP
    T3 --> LOOP
    LOOP --> SQL[Generated SQL]
    SQL --> DB[(PostgreSQL)]
    DB --> OUT[DataFrame]
    LOOP --> TRACE[Tool Trace]
    SQL --> UI[Streamlit Result View]
    OUT --> UI
    TRACE --> UI
```

### Other Streamlit demonstrations

- `day-0/3-streamlit.py` and `day-0/streamlit-app.py`: natural-language SQL.
- `day-0/streamlit-demo.py`: simple chat with session history.
- `my-app/app.py`: a Gemini-based document-chat interface.
- `Lanchain-day-10/streamlit_sample`: a separate weather dashboard example.

### Important integration gap

The document-chat UI in `my-app/app.py` contains a retrieval function, but the
active chat path currently does not call it or include retrieved context in the
generation prompt. The working RAG pipeline exists elsewhere in the repository
and the Streamlit UI exists as a separate demonstration. The next integration
step is to connect them through a single governed service rather than copying
RAG logic directly into the UI.

---

## MCP readiness and RAG MCP focus

Model Context Protocol (MCP) is a good fit for exposing RAG as a reusable
capability to multiple clients. In an MCP-focused design, the RAG implementation
would become a server-owned tool rather than remaining embedded inside a
specific agent or Streamlit file.

```mermaid
flowchart LR
    ST[Streamlit Client] --> MC[MCP Client]
    AG[Agent Runtime] --> MC
    IDE[Developer Tool] --> MC
    MC -->|retrieve_policy_context| MS[RAG MCP Server]
    MS --> IDX[(Approved Vector Index)]
    MS --> SRC[(Source Document Registry)]
    MS --> GOV[Authorization and PII Policy]
    GOV --> MS
```

### Current repository status

- `fastmcp` is listed in the project dependencies.
- The tracked `MCP` file is empty.
- The source currently exposes RAG as an OpenAI Agents SDK function tool, not as
  an active FastMCP server.
- No MCP client configuration, server launch script, or MCP transport is
  demonstrated in the repository.
- The Streamlit SQL demo uses OpenAI function tools directly rather than an MCP
  client.

Therefore, the repository should be described as **MCP-ready**, not as having a
completed RAG MCP implementation.

### Recommended RAG MCP contract

A focused first MCP milestone can expose a small, auditable capability:

```text
retrieve_policy_context(query, top_k, allowed_sources, user_context)
```

The server should:

1. authorize the caller;
2. validate and normalize the query;
3. detect or mask PII in the request;
4. restrict retrieval to permitted sources;
5. retrieve and rerank approved chunks;
6. return evidence, source IDs, and relevance metadata;
7. write an audit event without storing sensitive prompt content;
8. avoid returning raw data that the caller is not permitted to view.

Once that contract exists, Streamlit, agent runtimes, and developer tools can
consume the same RAG service consistently.

---

## PII masking and guardrails

### Have PII masking guardrails been implemented?

**No.**

The reviewed repository source does not contain an application-level PII
detection, masking, redaction, tokenization, or reversible-vault implementation.
No centralized input or output guardrail service is wired around:

- Streamlit input;
- RAG queries;
- indexed document chunks;
- generated embeddings;
- model prompts;
- SQL tool inputs;
- tool outputs;
- DeepEval datasets;
- application logs and traces.

Some learning material discusses platform-level concepts such as column-level
security and respecting masks, but that material is not the same as an
implemented PII guardrail in this application.

### Guardrail status

| Control | Status | Evidence / required action |
| --- | --- | --- |
| Data classification | Not implemented | Define public, internal, confidential, and restricted classes |
| PII detection | Not implemented | Add an approved detector for emails, names, IDs, phone numbers, payment data, health data, and organization-specific identifiers |
| Input masking | Not implemented | Mask or tokenize before prompts, embeddings, tools, and telemetry |
| RAG index redaction | Not implemented | Sanitize document content before chunking and embedding |
| SQL output filtering | Not implemented | Enforce column and row policies at the data layer |
| Output DLP | Not implemented | Inspect generated answers and tool data before display |
| Prompt injection defense | Partial / implicit only | Add explicit untrusted-content boundaries and tool policy |
| SQL safety | Not implemented as a complete guardrail | Add statement allowlists, validation, parameterization, and least-privilege access |
| Tool authorization | Not implemented centrally | Add per-user and per-agent capability policies |
| Audit without sensitive logs | Not implemented | Redact trace payloads and retain policy outcomes |
| Evaluation-data privacy | Not implemented | Approve, anonymize, and classify golden datasets and stored runs |

### Recommended guardrail placement

```mermaid
flowchart LR
    RAW[Raw User or Document Data] --> CLS[Data Classification]
    CLS --> DET[PII Detection]
    DET --> MASK[Mask / Tokenize / Redact]
    MASK --> POL[Policy Decision]
    POL -->|Allowed| APP[RAG, Agent, Tool, or Model]
    POL -->|Review| HITL[Human Review]
    POL -->|Denied| BLOCK[Block and Audit]
    APP --> OUT[Output DLP and Validation]
    OUT --> UI[User Interface]
    UI --> AUDIT[Privacy-Safe Audit Event]
```

### Safe minimum before demoing real customer data

Before this repository handles real customer records:

1. Replace hard-coded database connection details with environment configuration
   or a secret manager.
2. Use synthetic or fully anonymized demonstration data.
3. Add a single PII middleware that every entry point must call.
4. Prevent sensitive raw content from entering vector stores and evaluation
   artifacts.
5. Restrict the database account to the minimum permitted operations.
6. Add output checks and row/column authorization.
7. Keep trace logs metadata-rich but payload-minimal.
8. Add tests for known PII classes and prompt-injection scenarios.
9. Document data owners, retention, deletion, and incident response.
10. Require approval before uploading real documents or datasets.

---

## Governance model

Governance is part of the runtime design, not a document added after the demo.

```mermaid
mindmap
  root((AI Governance))
    Data
      Classification
      Consent
      Residency
      Retention
      Deletion
    Identity
      User authorization
      Service identity
      Least privilege
    Model
      Approved models
      Version tracking
      Prompt controls
      Cost and latency
    Retrieval
      Source allowlist
      Permission-aware search
      Citations
      Index lifecycle
    Tools
      Capability allowlist
      Parameter validation
      Safe SQL
      Time and row limits
    Quality
      Golden datasets
      DeepEval thresholds
      Regression testing
      Human review
    Safety
      PII masking
      Prompt injection
      Toxicity and DLP
      Output validation
    Observability
      Traces
      Audit events
      Cost
      Incidents
```

### Suggested responsibility matrix

| Area | Product / demo owner | Engineering | Data / knowledge owner | Security / privacy | Evaluation owner |
| --- | --- | --- | --- | --- | --- |
| Use-case scope | A | R | C | C | C |
| Approved data sources | C | R | A | C | I |
| PII policy | C | R | C | A | I |
| Tool permissions | C | R | C | A | I |
| Retrieval and model design | C | A/R | C | C | C |
| Golden datasets | C | R | A | C | R |
| Release thresholds | A | R | C | C | R |
| Incident response | C | R | I | A | C |

**A** = accountable, **R** = responsible, **C** = consulted, **I** = informed.

### Demo release gate

A reusable demo should be considered ready only when:

- the exact entry point and expected dependencies are documented;
- secrets are externalized;
- all sample data is synthetic or approved;
- PII behavior is demonstrated or explicitly marked unavailable;
- the retrieval source and index are reproducible;
- the golden evaluation set is reviewed;
- DeepEval metrics meet the declared threshold;
- tool execution is constrained;
- error handling is visible and safe;
- the README accurately states implemented and planned features.

---

## Repository map

```mermaid
flowchart TB
    ROOT[Repository] --> D0[day-0<br/>Basic chat and SQL Streamlit]
    ROOT --> D2[day-2<br/>Tool calls, orchestration, async UI]
    ROOT --> RAG[day-RAG<br/>Chroma and PostgreSQL RAG]
    ROOT --> RO[RAG-Optimize<br/>BM25, hybrid search, reranking]
    ROOT --> EVAL[Evals_Day-8<br/>Golden data and DeepEval]
    ROOT --> JEV[JEV<br/>Typed choices, scores, flags]
    ROOT --> SDK[SDK<br/>Agents, memory, RAG tools, multi-agent]
    ROOT --> LC[Lanchain-day-10<br/>Chains, parsers, runnable patterns]
    ROOT --> AL[Agent_learning<br/>Databricks notebooks and agent material]
    ROOT --> DATA[data_files<br/>SQL and CSV demonstration data]
    ROOT --> APP[my-app<br/>Gemini document-chat UI scaffold]
```

| Folder / file | Purpose |
| --- | --- |
| `day-0/` | Entry-level OpenAI, PostgreSQL, and Streamlit examples |
| `day-2/` | Function/tool-calling examples and Streamlit agent demo |
| `day2-asyncproject/` | Async version of schema, SQL, stock, and orchestration tools |
| `day-RAG/` | PDF RAG with Chroma and PostgreSQL vector-search examples |
| `RAG-Optimize/` | BM25, vector search, candidate fusion, and reranking |
| `RAG/` | Additional PostgreSQL ingestion and retrieval examples |
| `Evals_Day-8/` | Golden data, RAG execution, DeepEval cases, and local run records |
| `JEV/` | Structured classification, scoring, and RAG judgement examples |
| `SDK/` | Agents SDK examples, persistent memory, RAG tool, and orchestrator |
| `Lanchain-day-10/` | LangChain prompt, parsing, parallel, runnable, and streaming examples |
| `Agent_learning/` | Databricks-oriented notebooks and generated Python notebook exports |
| `data_files/` | Demo relational data and initialization scripts |
| `my-app/` | Streamlit document-chat scaffold |
| `requirements.txt` / `pyproject.toml` | Python dependency definitions |
| `MCP` | Reserved integration file; currently empty |

---

## Getting started

### Prerequisites

- Python 3.12 or later;
- an OpenAI-compatible API credential for the OpenAI-based examples;
- a Gemini credential for `my-app/app.py`, if that demo is used;
- PostgreSQL for the SQL and vector-database demonstrations;
- network access for embedding, response-model, and reranker downloads;
- approved synthetic demo data.

### Install with `uv`

```powershell
uv sync
```

If `uv` is not in use, install the dependency manifest with:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Environment configuration

Create a local `.env` file and provide only the variables required by the demo
you plan to run. Typical examples include:

```dotenv
OPENAI_API_KEY=replace-with-a-local-secret
API_KEY=replace-with-a-gemini-key-if-required
LANGSMITH_API_KEY=replace-if-tracing-is-enabled
WORKSPACE_URL=replace-for-databricks-examples
SP_CLIENT_ID=replace-for-databricks-examples
SP_CLIENT_SECRET=replace-for-databricks-examples
```

Do not commit `.env`. Never place real customer PII in prompts, datasets,
screenshots, vector stores, database dumps, or evaluation traces.

### Database examples

The relational scripts currently demonstrate a local PostgreSQL database. The
SQL initialization material and sample CSV files are under `data_files`.
Before running database demos, replace hard-coded connection configuration with
a local environment-managed connection string and use a least-privilege demo
account.

---

## Demo walkthrough

The following walkthrough tells the repository’s end-to-end story without
pretending that every component is one command today.

### Step 1: Ingest policy knowledge

Run the RAG ingestion path from its module directory so relative `source` and
`chromadb` paths resolve correctly:

```powershell
cd day-RAG
python 4-working-rag.py
```

Explain that PDFs are loaded, chunked, embedded, persisted, retrieved, and then
placed into a grounded prompt.

### Step 2: Improve retrieval

Show the contrast between:

```powershell
cd RAG-Optimize
python bm25_keyword_search.py
python hybrid-searching.py
python reranking.py
```

Use this stage to explain why semantic and lexical retrieval answer different
failure modes and why reranking is a final relevance stage.

### Step 3: Demonstrate structured JEV classification

```powershell
cd JEV
python 01-jev.py
python 03-official-ex.py
```

Show how free-form customer language becomes typed decisions for urgency, team
routing, severity, sentiment, reason, and resolution.

### Step 4: Demonstrate agent orchestration

```powershell
cd SDK
python 06-simple-multiagent.py
```

Ask one SQL question and one HR policy question. The orchestrator demonstrates
the separation of specialist capabilities and persistent session memory.

### Step 5: Present the Streamlit application

```powershell
streamlit run day-2\asyncproject\2-streamlit-app.py
```

Demonstrate:

- a natural-language question;
- schema/tool discovery;
- the generated SQL;
- the agent tool trace;
- the returned DataFrame.

This UI is a tool-calling and SQL demonstration. It is not yet the unified RAG
MCP client; that distinction should be explicit in the demo.

### Step 6: Evaluate the RAG experience

```powershell
cd Evals_Day-8
python rag.py
```

Review the four metrics, the threshold, and the per-test evidence. The
evaluation script rebuilds the index and processes the golden dataset, so
model/API usage and evaluation cost may apply.

### Step 7: Discuss governance honestly

Finish by showing:

- what is grounded in retrieved context;
- what is structured by JEV;
- what is measured by DeepEval;
- what is visible in Streamlit;
- what is not yet implemented: active MCP transport and application PII
  masking.

That final disclosure is part of a credible governed AI demonstration.

---

## Quality and coverage

### Current validation assets

The repository currently provides:

- golden question/answer data;
- DeepEval answer and retrieval metrics;
- stored DeepEval runs;
- focused scripts for retrieval and model behavior;
- visible Streamlit results and tool traces.

It does **not yet provide** a conventional unit/integration test suite, CI
coverage report, or enforced coverage threshold.

### Recommended quality layers

| Layer | Examples to add |
| --- | --- |
| Unit | chunk boundaries, preprocessing, BM25 ordering, tool argument validation, PII masks |
| Contract | MCP schemas, agent-tool definitions, vector-record schema, API payloads |
| Integration | PDF to Chroma, PostgreSQL vector query, MCP to RAG, Streamlit to service |
| Evaluation | DeepEval answer and retrieval regression suite |
| Security | prompt injection, excessive agency, PII leakage, unsafe SQL |
| UI | Streamlit happy path, empty result, timeout, denied tool, blocked PII |
| Operational | latency, cost, rate limits, dependency failure, index unavailability |

### Minimum DeepEval gate

For this demo, the existing threshold can serve as an initial discussion
baseline:

```text
answer relevancy >= 0.70
faithfulness >= 0.70
contextual recall >= 0.70
contextual precision >= 0.70
```

Thresholds should be reviewed with domain owners. Passing one static run is not
enough for a production release; the suite must run for every meaningful
pipeline, prompt, model, or retrieval change.

---

## Development workflow

### Working by folder

Each folder is a self-contained learning module where possible:

1. understand the module’s narrow objective;
2. run the smallest script for that objective;
3. change one concern at a time;
4. rerun the module example;
5. update the golden dataset when expected behavior intentionally changes;
6. rerun the relevant DeepEval metrics;
7. document any new dependency, environment variable, or governance decision.

### Suggested branch and pull-request practices

- use one focused branch per capability or learning module;
- do not mix RAG, UI, dependency, and database changes in one unrelated patch;
- include the demo command and observed result in the pull request;
- report DeepEval changes for prompt, model, chunking, and retrieval work;
- attach screenshots or a short recording for Streamlit behavior;
- never include secrets, PII, database exports, or raw customer traces;
- identify implemented versus planned capability in user-facing documentation;
- verify the repository URL after a rename with `git remote -v`;
- preserve evidence that a release threshold passed or failed.

---

## Productionization roadmap

### Phase 1: unify the demo boundary

- create a shared service package for RAG, tools, prompts, and result schemas;
- make paths and configuration independent of the current working directory;
- replace hard-coded connection strings;
- separate UI, orchestration, ingestion, and persistence.

### Phase 2: implement privacy and guardrails

- introduce data classification and PII masking middleware;
- sanitize RAG ingestion and retrieved content;
- apply output DLP;
- remove sensitive values from logs and evaluation artifacts;
- add safe-SQL and tool-authorization policies.

### Phase 3: implement RAG MCP

- create a FastMCP server;
- expose permission-aware retrieval tools;
- add an MCP client;
- connect Streamlit to the MCP client;
- add MCP contract and authorization tests.

### Phase 4: strengthen evaluation

- expand golden cases by route and risk level;
- add negative and adversarial tests;
- add deterministic assertions around citations and allowed sources;
- run DeepEval in CI;
- track quality, cost, and latency by model and prompt version.

### Phase 5: operate the customer-360 application

- add authentication and role-based access;
- add structured audit events;
- monitor quality, safety, tool failures, and data freshness;
- define retention and deletion for conversation and vector data;
- define incident and rollback procedures;
- require human review for high-impact actions.

```mermaid
gantt
    title Suggested path to a governed end-to-end demo
    dateFormat  X
    axisFormat  %s
    section Foundation
    Shared service and configuration       :a1, 0, 2
    Synthetic data and secret handling      :a2, 0, 2
    section Safety
    PII masking and output DLP              :b1, 2, 4
    SQL and tool policy                     :b2, 2, 4
    section Integration
    FastMCP RAG server                      :c1, 4, 6
    Streamlit MCP client                    :c2, 6, 8
    section Assurance
    Golden and security test expansion      :d1, 4, 8
    CI evaluation gate                      :d2, 8, 10
    section Release
    Audit, observability, and handover      :e1, 10, 12
```

---

## Known limitations

1. **Experimental organization**: modules are learning examples and are not yet
   a single installable application.
2. **Working-directory sensitivity**: several scripts assume execution from a
   specific module folder.
3. **No active MCP implementation**: FastMCP is installed, but an MCP server and
   client are not implemented.
4. **No application-level PII masking**: this is a current gap, not a completed
   feature.
5. **Direct generated-SQL execution**: the production-safe allowlist, validation,
   authorization, parameterization, and row-limit layers are not centralized.
6. **Hard-coded demo database details**: local connection examples should be
   moved to environment configuration or a secret store.
7. **No conventional automated test suite**: DeepEval artifacts are the main
   repeatable quality evidence today.
8. **Streamlit and RAG are separate paths**: the strongest RAG implementation is
   not yet connected to the strongest Streamlit multi-tool demonstration.
9. **Generated artifacts are present in Git**: local databases and evaluation
   results should be reviewed before they are treated as shareable assets.
10. **Model names are learning-time values**: verify availability, access,
    region, and cost before operating a demo.

---

## Closing note

The purpose of this repository is to make the complete AI application visible:
not only the prompt and the model, but also the evidence, tools, routing,
evaluation, user experience, and governance decisions around them.

The current repository proves the learning blocks. The next engineering step is
to connect those blocks behind consistent RAG, MCP, privacy, and quality
interfaces so the demonstration becomes a safe and repeatable customer-360
product.
