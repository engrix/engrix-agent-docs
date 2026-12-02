# Engrix Agent

A self-hosted AI engineering agent that runs on a single machine and operates it directly. Its surface covers 557 tools behind on-demand category loading, layered memory that survives context compression, sub-agents scored by counters instead of their own prose, and one React build rendered as four interfaces.

This repository documents how the system is built and why. The engine source is private. The architecture, the measurements, and a recording of the system running are published here.

## The system, measured

| | |
|---|---|
| Tool surface | 557 registered tools across 27 categories, 55 sub-domains, 17 always-on |
| Engine | 124,485 lines of Python across 335 files |
| Frontend | 40,134 lines of TypeScript and CSS across 112 files |
| Tests | 37,577 lines across 140 test files |
| HTTP surface | 53 route handlers in 13 domain modules; `main.py` is 515 lines of assembly |
| Sub-agents | 13 division contracts, each with its own tool pool and read-only fence |
| Interfaces | Full workspace, 380px copilot panel, browser bubble, always-on-top desktop window |

[`scripts/verify_docs_claims.py`](scripts/verify_docs_claims.py) reads these numbers from the engine source and checks each one against the page that cites it. When the engine changes and a page does not, the script fails.

## The agent at work

![Engrix Agent executing a task](assets/agent-working.png)

The full workspace while a task runs.

![Engrix Agent at chat start](assets/chat-start.png)

The same window at the start of a conversation.

## An unedited task, start to finish

One task, recorded by the agent's own screen recorder and left uncut: research across three source types, synthesis, terminal execution, and an Excel deliverable.

[![Watch the recording](assets/demo-poster.jpg)](https://engrix.github.io/engrix-agent-docs/)

[Watch the recording](https://engrix.github.io/engrix-agent-docs/), 8m34s at 1× speed.

The recorder is one of the agent's own tools, so it captures the same machine the agent operates.

## What makes this hard

Four constraints shaped the design. Each one breaks a simpler version of the system during ordinary use.

**Tool surface.** Loading 557 tool schemas into every request degrades selection quality and raises cost. Omitting them leaves the model unable to know what exists. The engine keeps a compact catalog in every request and loads a category's full schemas only when the model names that category; routing is explicit, never similarity search. Read [the tool system](en/architecture/tool-system.md).

**Memory.** A history that grows without limit pushes the start of the task out of the window. Compaction here happens at read time: the database keeps the full tool output and the model reads a bounded version. A structured task-context block is injected every turn, so the agent knows which task is active and which step it is on. Read [layered memory](en/architecture/memory.md).

**Sub-agent evidence.** A child agent that reports done without checking turns an unchecked result into a checked one. Every child run is measured mechanically: tool calls, verification calls, edits, iterations. A run that claims success with no verification call is labelled unverified, whatever its report says. Read [sub-agents](en/architecture/subagents.md).

**Four interfaces.** The workspace, the floating panel, the bubble, and the desktop copilot are one build. A single store writes a `data-ui-mode` attribute that CSS reads, so switching surfaces never unmounts React and never drops a stream. Read [interfaces](en/architecture/interfaces.md).

## How the claims stay honest

`scripts/verify_docs_claims.py` measures each fact from the engine source and asserts that the measured value appears in the document citing it. Documents are compared to the registry, the file tree, and the route table, never to another document.

The gate can fail. Editing a measured value in a page makes it report a stale claim and exit non-zero instead of passing. A fact that cannot be measured is not published as a claim.

The engine's test suite is not quoted here. That count belongs to the engine's CI and changes with every commit.

## Status

| Area | State |
|---|---|
| Agent loop, tool registry, memory, sub-agents | Running in daily use |
| Four UI surfaces including desktop copilot | Shipped |
| Screen recording, portable packaging | Shipped |
| Contract gates on tools, routes, and docs | Shipped |
| Capture engine analysis, richer desktop overlay, live Office control | Not built |

The [roadmap](en/roadmap.md) lists every item with its current state and what each gap costs.

## Security posture

The tool surface is broad, so access is narrowed by construction. `WEB_HOST` must stay loopback (`127.0.0.1`, `localhost`, or `::1`), and the server refuses to start on any other address. The REST and WebSocket surfaces carry no auth layer, and the approval endpoint executes irreversible actions, so that check sits in the config class and raises at startup.

Write actions stage as reviewable diffs with an approval step. `ENGRIX_AUTO_APPROVE` defaults to `1`, which runs staged proposals immediately so the model sees the result in the same turn. This is a single-owner system, and setting the variable to `0` restores the manual queue. Sub-agents get a narrower surface than the parent: each division declares its own tool pool, and read-only divisions are fenced per tool at the host rather than by prompt instruction.

The source stays private because it contains the details of a running personal system.

## Documentation

Two languages, identical content:

| Section | English | Indonesian |
|---|---|---|
| Overview, flow, tools, memory, sub-agents, interfaces | [en/architecture/](en/architecture/overview.md) | [id/architecture/](id/architecture/overview.md) |
| What the agent gets wrong, and what is measured about it | [en/architecture/epistemic-limits.md](en/architecture/epistemic-limits.md) | [id/architecture/epistemic-limits.md](id/architecture/epistemic-limits.md) |
| Where the engine breaks: size debt, test state, real exposure, unimplemented claims | [en/architecture/known-limitations.md](en/architecture/known-limitations.md) | [id/architecture/known-limitations.md](id/architecture/known-limitations.md) |
| Design decisions, one problem per record | [en/decisions/](en/decisions/001-one-process-architecture.md) | [id/decisions/](id/decisions/001-one-process-architecture.md) |
| Roadmap and current gaps | [en/roadmap.md](en/roadmap.md) | [id/roadmap.md](id/roadmap.md) |

[The flow of one turn](en/architecture/flow.md) follows a single message through the real modules and function names, so each step can be checked against the source.
