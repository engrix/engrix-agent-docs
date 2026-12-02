# System Overview

## What this is

This page covers what the system is, the package layout, the HTTP transport split, and the stack. It ends with the alternatives that were rejected.

The engine is a local-first engineering agent. One FastAPI backend process serves one React frontend, and an optional Electron shell reuses that same frontend as an always-on-top desktop copilot. It runs on Windows, on the owner's machine, and it is in daily use.

The design target is a session that runs for eight hours. A demo script only has to survive one exchange. A long session has to keep making correct decisions with a compressed context, many open tool drawers, and several unfinished tasks from earlier in the same session.

Every measured number on these pages comes from the live source tree. `scripts/verify_docs_claims.py` re-measures it and fails when a document drifts from the code.

## Why the folders are separated

The engine is a Python package (`engrix/`) with one-way layering. A higher layer may import a lower one, and a lower layer never imports upward:

```
engrix/
├── config.py        configuration & paths (depends on nothing)
├── paths.py         filesystem layout, one accessor per data location
├── storage/         INFRASTRUCTURE: SQLite connections, schema, migrations
├── memory/          DOMAIN: what the agent "knows" (history, facts, tasks)
├── knowledge.py     semantic retrieval (vector store)
├── formatting/      output rendering
├── curation/        knowledge curation pipeline
├── routing/         category drawer state & routing hints
├── personality/     persona & prompt assembly
├── tools/           the executable capability surface
├── ml/              online learning & ranking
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

- `agent/` may call `memory/`, never `storage/` directly. Storage details cannot leak into orchestration logic.
- `memory/` owns the domain and `storage/` owns the mechanics. Swapping a storage engine means touching one layer instead of twenty call sites.
- `transport/` owns HTTP and sockets, and `app/` owns what a turn means. A route handler parses a request and delegates; it never contains agent logic.
- `bootstrap/` is the only place that knows how the pieces connect. Every other module can be imported and tested in isolation.

## One process, many surfaces

The backend serves the built frontend itself, so a deployment is one process, one port, one version:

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

The browser gets the full workspace. The Electron copilot loads the identical build with a query flag (`?ui=desktop`), so every UI mode shares one codebase and one dist.

## The transport split, and why it happened

`main.py` used to hold every route. It now does app assembly only: it creates the FastAPI instance, mounts static directories, and includes one router per domain. The route handlers live in `transport/routes/`, one module per domain for sessions, filesystem, publications, realtime, subagents, recording, and the rest.

`main.py` keeps one route of its own, the catch-all that serves the frontend. Everything else arrives through `app.include_router()`. The current count is 53 route handlers across 13 domain modules, with `main.py` at 515 lines.

## Stack

| Layer | Choice |
|---|---|
| Backend | Python 3.12, FastAPI, WebSocket chat streaming |
| Frontend | React + TypeScript + Vite |
| Desktop | Electron (frameless, always-on-top copilot window) |
| Storage | SQLite (WAL) + Qdrant (local embedded or server mode) |
| Packaging | Portable pack: source + venv + frontend build, single `engrix.exe` launcher |

## Alternatives considered

- Microservices: rejected. The agent needs shared in-process state (registry, drawer state, memory) and single-machine deployment. Splitting it would add distributed-systems failure modes that this deployment does not need.
- PostgreSQL first: rejected for now. A single writer with embedded SQLite in WAL mode covers the load, and the storage layer isolates the swap decision. See [dual storage](../decisions/005-dual-storage.md).
- Vector-only memory: rejected. Semantic recall cannot reproduce exact facts. Mechanical extraction and vector search solve different kinds of forgetting, so both are kept.

Next: [Tool System](tool-system.md).
