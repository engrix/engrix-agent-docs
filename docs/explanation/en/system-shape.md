# System shape: one process, one store, one build

This page answers one question: why is the engine built as one process, one database, and one frontend build? The shape is a set of constraints, not an accident of growth.

## Context

The engine is a local-first engineering agent. One FastAPI backend process serves one React frontend. An optional Electron shell reuses that same frontend as an always-on-top desktop copilot. It runs on Windows, on the owner's machine, and it is in daily use.

The design target is a long-running session. A demo only has to survive one exchange. A long session has to keep making correct decisions with a compressed context, many open tool drawers, and several unfinished tasks from earlier in the session.

Every measured number on these pages comes from the live source tree. `scripts/verify_docs_claims.py` re-measures it and fails when a document drifts from the code.

### The package layout

The engine is a Python package (`engrix/`) with one-way layering. A higher layer may import a lower one. A lower layer never imports upward:

```
engrix/
├── config.py        configuration and paths (depends on nothing)
├── paths.py         filesystem layout, one accessor per data location
├── storage/         INFRASTRUCTURE: SQLite connections, schema, migrations
├── memory/          DOMAIN: what the agent "knows" (history, facts, tasks)
├── knowledge.py     semantic retrieval (vector store)
├── formatting/      output rendering
├── curation/        knowledge curation pipeline
├── routing/         category drawer state and routing hints
├── personality/     persona and prompt assembly
├── tools/           the executable capability surface
├── ml/              online learning and ranking
├── agent/           the orchestration loop (planning, execution, verification)
├── subagent/        child runs: contracts, evidence, reports, lifecycle
├── publication/     the artifact store behind the panel
├── evaluation/      capture engine — what the agent actually saw and did
├── transport/       HTTP routes and the WebSocket hub
├── app/             conversation orchestration, approvals, request models
├── bootstrap/       wiring: connects everything at startup
└── main.py          FastAPI entry point (app assembly only)
```

Four rules define the layering:

- New domain code imports `engrix.memory.*`. No module under `agent/` or `app/` imports `engrix.storage.sqlite` directly. Older modules still import the compatibility facade `engrix.storage.db`. The facade keeps legacy callers working, but new code must not use it and it is scheduled for removal.
- `memory/` owns the domain and `storage/` owns the mechanics. Swapping a storage engine means touching one layer, not twenty call sites.
- `transport/` owns HTTP and sockets. `app/` owns what a turn means. A route handler parses a request and delegates; it never contains agent logic.
- `bootstrap/` is the only place that knows how the pieces connect. Every other module can be imported and tested in isolation.

### One process, many surfaces

The backend serves the built frontend itself. A deployment is one process, one port, one version. The default `WEB_PORT` is 8420 and the host is loopback only (`config.py:479,486`). Those two settings are defaults, not a public binding:

```mermaid
flowchart LR
    subgraph clients["Clients"]
        B["Browser — full workspace"]
        D["Electron copilot — always-on-top"]
    end
    subgraph engine["One process (port 8420)"]
        M["FastAPI main.py"]
        TR["transport/ routes + ws_hub"]
        APP["app/ conversation"]
        A["agent/ orchestration loop"]
        T["tools/ 27 drawers"]
        SA["subagent/ child runs"]
        MEM["memory/ + storage/ + knowledge/"]
    end
    subgraph externals["Reach"]
        GH["GitHub"]
        BR["Browsers"]
        VP["VPS over SSH"]
        DV["Android + desktop"]
        EM["Email + Telegram"]
    end
    B --> M
    D --> M
    M --> TR
    TR --> APP
    APP --> A
    A --> T
    A --> SA
    A --> MEM
    T --> externals
```

The browser gets the full workspace. The Electron copilot loads the identical build with a query flag (`?ui=desktop`). Every UI mode shares one codebase and one dist.

### The transport split

`main.py` used to hold every route. It now does app assembly only: it creates the FastAPI instance, mounts static directories, and includes one router per domain. The route handlers live in `transport/routes/`, one module per domain for sessions, filesystem, publications, realtime, subagents, recording, and the rest. `main.py` keeps one route of its own, the catch-all that serves the frontend. Everything else arrives through `app.include_router()`.

### Stack

| Layer | Choice |
|---|---|
| Backend | Python 3.12, FastAPI, WebSocket chat streaming |
| Frontend | React + TypeScript + Vite |
| Desktop | Electron (frameless, always-on-top copilot window) |
| Storage | SQLite (WAL) + Qdrant (local embedded or server mode) |
| Packaging | Portable pack: source + venv + frontend build, single `engrix.exe` launcher |

## Options considered

The shape encodes decisions. Each decision has its own record, so the reasoning lives with the decision rather than in this page:

- One process instead of microservices — [ADR-0001: one-process architecture](../../decisions/en/ADR-0001-one-process-architecture.md)
- SQLite plus a vector store — [ADR-0005: dual storage](../../decisions/en/ADR-0005-dual-storage.md)
- One-way layering — [ADR-0007: one-way layering](../../decisions/en/ADR-0007-one-way-layering.md)
- One build for four surfaces — [ADR-0008: four surfaces, one build](../../decisions/en/ADR-0008-four-surfaces-one-build.md)

## Tradeoffs

One process and one build remove version skew and distributed failure modes. The cost is a single process that needs disciplined startup and shutdown, and a large loop module that carries most of the state transitions.

One store keeps the deployment small. The cost is a write path that must stay single-writer, and a vector store that runs as a separate service when more than one instance is needed.

The shape also sets hard limits that the agent works inside:

- The model is never swapped automatically. A content-filter refusal is handled in context, not by switching to another model.
- A missing API key is a fatal stop, not a retry. Retrying without a key can only fail.
- A failed stream has no fallback. When all retries are exhausted, the run returns an error.
- The server has no auth layer. Its approval and WebSocket endpoints execute irreversible actions, so it binds to loopback only.
- Tool calls run in batches capped at 32. Calls above the cap are rejected with a reason, not executed blindly.

## History

The current transport surface is 53 route handlers across 13 domain modules, with `main.py` at 515 lines. The route table moves independently of the tool registry, so the gate measures both from source rather than trusting the prose.

## See also

- [Tool system](../../reference/en/tool-system.md) — the registry with 27 drawers and its explicit category routing
- [Turn flow](turn-flow.md) — what one iteration does inside that process
- [Layered memory](layered-memory.md) — what the single store keeps
- [Known limitations](../../reference/en/known-limitations.md) — where the shape still breaks
