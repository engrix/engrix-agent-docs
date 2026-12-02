# Engrix Agent

A self-hosted AI engineering agent that runs on one machine and does real work on it: 557 tools behind an on-demand loading scheme, layered memory that survives context compression, sub-agents judged by counters instead of their own prose, and one React build rendered as four different interfaces.

This repository documents how the system is built and why. The engine source stays private; the architecture, the measurements, and the recorded evidence of it running are what is published here.

## The system, measured

| | |
|---|---|
| Tool surface | 557 registered tools across 27 categories, 55 sub-domains, 13 always-on |
| Engine | 124,485 lines of Python across 335 files |
| Frontend | 40,134 lines of TypeScript and CSS across 112 files |
| Tests | 27,362 lines across 99 test files |
| HTTP surface | 53 route handlers in 13 domain modules; `main.py` is 515 lines of assembly |
| Sub-agents | 13 division contracts, each with its own tool pool and read-only fence |
| Interfaces | Full workspace, 380px copilot panel, browser bubble, always-on-top desktop window |

Every number above is read from the live engine source by [`scripts/verify_docs_claims.py`](scripts/verify_docs_claims.py). If the engine moves and this page does not, the script fails.

## The agent at work

The full workspace while a task is running. Not a mockup: this is the interface the owner works in.

![Engrix Agent executing a task](assets/agent-working.png)

The same window before a task begins:

![Engrix Agent at chat start](assets/chat-start.png)

## An unedited task, start to finish

Eight minutes and thirty-four seconds of one task, recorded by the agent's own screen recorder: research across three source types, synthesis, terminal execution, and an Excel deliverable. No cuts, no audio, no second take.

[![Watch the recording](assets/demo-poster.jpg)](https://engrix.github.io/engrix-agent-docs/)

▶ **[Watch the recording](https://engrix.github.io/engrix-agent-docs/)** — 8m34s, 1× speed.

The recording button is itself one of the agent's tools. That is the pattern the whole system follows: the agent operates the same machine it runs on.

## What makes this hard

Anyone can wire a language model to a shell. These are the four problems that decide whether the result survives a full working day.

**A tool surface that outgrows the prompt.** Dumping 557 tool schemas into every request makes the model drown: similar names blur, selection quality drops, cost climbs. Hiding them means the model cannot know what exists. The engine keeps a compact catalog in every request and loads a category's full schemas only when the model asks for it by name. Routing is explicit, never similarity search. Read [the tool system](en/architecture/tool-system.md).

**Memory that compresses without losing the task.** A chat history that grows until the model forgets its own opening is useless for hour-long sessions. Compaction here is read-time only: the database keeps the full tool output, and the model reads a bounded version of it. A structured task-context block is injected on every turn, so the agent always knows which task is active and which step it is on. Read [layered memory](en/architecture/memory.md).

**Parallel workers whose output can be trusted.** A child agent that reports "done" without evidence converts *unchecked* into *checked*, which is the one failure a verification-driven agent cannot afford. Every child run is measured mechanically: tool calls, verification calls, edits, iterations. A run that claims success with zero verification is labelled unverified, whatever its prose says. Read [sub-agents](en/architecture/subagents.md).

**Four interfaces without four codebases.** The workspace, the floating panel, the bubble, and the desktop copilot are one build. A single store writes a `data-ui-mode` attribute that CSS reads, so switching surfaces never unmounts React and never drops a stream. Read [interfaces](en/architecture/interfaces.md).

## How the claims stay honest

`scripts/verify_docs_claims.py` reads the engine source, measures each fact, and asserts the measured value appears in the document that cites it. It compares documents to the registry, the file tree, and the route table, never to another document.

The gate has its own history worth stating. An earlier version printed `ALL CLAIMS MATCH` while the engine had moved on, because it asserted a document *contained* a hardcoded string rather than asserting that string was still correct. A later version crashed before finishing. Both are fixed, and the failure mode is now explicit: a claim that cannot be measured is not published as a claim.

The engine's own test suite is not quoted here. That number belongs to the engine repository's CI, changes with every commit, and a portfolio that quotes it is quoting a measurement it cannot keep current.

## Status

| Area | State |
|---|---|
| Agent loop, tool registry, memory, sub-agents | Running in daily use |
| Four UI surfaces including desktop copilot | Shipped |
| Screen recording, portable packaging | Shipped |
| Contract gates on tools, routes, and docs | Shipped |
| Capture engine analysis, richer desktop overlay, live Office control | Not built |

The [roadmap](en/roadmap.md) carries the same table with the reasoning behind each gap. Nothing on this page is aspirational.

## Security posture

A tool surface this broad is only defensible if access is narrow by construction. `WEB_HOST` must stay loopback (`127.0.0.1`, `localhost`, or `::1`); the server refuses to start on any other address, because the REST and WebSocket surfaces carry no auth layer and the approval endpoint executes irreversible actions. That check lives in the config class and raises at startup.

Write actions stage as reviewable diffs with an approval step. `ENGRIX_AUTO_APPROVE` defaults to `1`, which executes staged proposals immediately so the model sees the result in the same turn; this is a single-owner system where the owner is also the operator, and setting the variable to `0` restores the manual queue. Sub-agents get a narrower surface than the parent: each division declares its own tool pool, and read-only divisions are fenced per tool at the host rather than by instruction in a prompt.

The source stays private because it contains the details of a running personal system, not because there is something to hide.

## Documentation

Two languages, identical content:

| Section | English | Indonesian |
|---|---|---|
| Overview, flow, tools, memory, sub-agents, interfaces | [en/architecture/](en/architecture/overview.md) | [id/architecture/](id/architecture/overview.md) |
| Design decisions, one problem per record | [en/decisions/](en/decisions/001-one-process-architecture.md) | [id/decisions/](id/decisions/001-one-process-architecture.md) |
| Roadmap and current gaps | [en/roadmap.md](en/roadmap.md) | [id/roadmap.md](id/roadmap.md) |

If you read one page, read [the flow of one turn](en/architecture/flow.md). It follows a single message through the real modules and function names, so every step can be checked against the source.
