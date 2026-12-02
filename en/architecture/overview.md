# System Overview

## What this is

A local-first engineering agent. One FastAPI backend process serves one React frontend, and an optional Electron shell reuses that same frontend as an always-on-top desktop copilot. It runs on Windows, on the owner's machine, and it is in daily use.

The design question that shaped it: what happens when a system like this runs for eight hours straight? A one-off demo script is easy. A system that still makes correct decisions at hour eight, with a compressed context, dozens of open tool drawers, and three side quests from earlier in the session, is an architecture problem.

Every hard number on these pages is measured from the live source tree by `scripts/verify_docs_claims.py`, which fails when a document drifts from the code.

## Why the folders are separated

The engine is a Python package (`engrix/`) with a strict one-way layering. Each folder answers one question, and higher layers may depend on lower ones, never the reverse:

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

The separation is a maintenance contract, not a style preference:

- **`agent/` may call `memory/`, never `storage/` directly.** Storage details cannot leak into orchestration logic.
- **`memory/` owns the domain, `storage/` owns the mechanics.** Swapping a storage engine means touching one layer, not twenty call sites.
- **`transport/` owns HTTP and sockets; `app/` owns what a turn means.** A route handler parses a request and delegates. It never contains agent logic.
- **`bootstrap/` is the only place that knows how the pieces connect.** Every other module can be imported and tested in isolation.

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

The browser gets the full workspace. The Electron copilot loads the identical build with a query flag (`?ui=desktop`), so all UI modes share one codebase and one dist.

## The transport split, and why it happened

`main.py` used to hold every route. It is now app assembly only: it creates the FastAPI instance, mounts static directories, and includes one router per domain. The routes live in `transport/routes/`, one module per domain for sessions, filesystem, publications, realtime, subagents, recording, and the rest.

This matters because it separates a system from an intention. The split shipped. `main.py` keeps a single route of its own, the catch-all that serves the frontend, and everything else arrives through `app.include_router()`. Today that is 53 route handlers across 13 domain modules, with `main.py` at 515 lines.

## Stack

| Layer | Choice |
|---|---|
| Backend | Python 3.12, FastAPI, WebSocket chat streaming |
| Frontend | React + TypeScript + Vite |
| Desktop | Electron (frameless, always-on-top copilot window) |
| Storage | SQLite (WAL) + Qdrant (local embedded or server mode) |
| Packaging | Portable pack: source + venv + frontend build, single `engrix.exe` launcher |

## Alternatives considered

**Microservices.** Rejected. The agent needs shared in-process state (registry, drawer state, memory) and single-machine deployment. Splitting it buys distributed-systems problems nobody here has.

**PostgreSQL first.** Rejected for now. A single writer with embedded SQLite in WAL mode covers the load, and the storage layer isolates the swap decision. See [dual storage](../decisions/005-dual-storage.md).

**Vector-only memory.** Rejected. Semantic recall cannot reproduce exact facts. Mechanical extraction and vector search solve different modes of forgetting, so both stay.

Next: [Tool System](tool-system.md).
