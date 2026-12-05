# Engrix Agent

A self-hosted AI engineering agent that runs on a single machine and operates it directly.

It exists for one owner who wants an agent that can carry a real task end to end on their own machine — research, plan, edit files, run commands, and deliver a result. Its surface covers 557 tools behind on-demand category loading, layered memory that survives context compaction, sub-agents scored by counters instead of their own prose, and one React build rendered as four interfaces. Every tool runs on the owner's own credentials, so authorization never leaves the owner's hands. This repository is the public half of that system: the architecture, the measurements, and the decisions behind them. The engine source stays private, because it holds the details of a running personal system.

## Status

Active and in daily use. Version 0.1.0. The engine is not published, and this repository is not a release channel.

| Area | State |
|---|---|
| Agent loop, tool registry, memory, sub-agents | Running in daily use |
| Four UI surfaces including desktop copilot | Shipped |
| Screen recording, portable packaging | Shipped |
| Contract gates on tools, routes, and docs | Shipped |
| Live Office control through COM | Shipped |
| Capture engine analysis, richer desktop overlay | Not built |

The [roadmap](docs/reference/en/roadmap.md) lists every item with its current state and what each gap costs.

## Why it exists

Four constraints shaped the design. Each one breaks a simpler version of the system during ordinary use.

**Tool surface.** Loading 557 tool schemas into every request degrades selection quality and raises cost. Omitting them leaves the model unable to know what exists. The engine keeps a compact catalog in every request and loads a category's full schemas only when the model names that category; routing is explicit, never similarity search. Read [the tool system](docs/reference/en/tool-system.md).

**Memory.** A history that grows without limit pushes the start of the task out of the window. Compaction here happens at read time: the database keeps the full tool output and the model reads a bounded version. A structured task-context block is injected every turn, so the agent knows which task is active and which step it is on. Read [layered memory](docs/explanation/en/layered-memory.md).

**Sub-agent evidence.** A child agent that reports done without checking turns an unchecked result into a checked one. Every child run is measured mechanically: tool calls, verification calls, edits, iterations. A run that claims success with no verification call is labelled unverified, whatever its report says. Read [the sub-agent model](docs/explanation/en/sub-agent-model.md).

**Four interfaces.** The workspace, the floating panel, the bubble, and the desktop copilot are one build. A single store writes a `data-ui-mode` attribute that CSS reads, so switching surfaces never unmounts React and never drops a stream. Read [interfaces](docs/reference/en/interfaces.md).

The system, measured:

| | |
|---|---|
| Tool surface | 557 registered tools across 27 categories, 55 sub-domains, 17 always-on |
| Engine | 124,485 lines of Python across 335 files |
| Frontend | 40,134 lines of TypeScript and CSS across 112 files |
| Tests | 37,577 lines across 140 test files |
| HTTP surface | 53 route handlers in 13 domain modules; `main.py` is 515 lines of assembly |
| Sub-agents | 13 division contracts, each with its own tool pool and read-only fence |
| Interfaces | Full workspace, 380px copilot panel, browser bubble, always-on-top desktop window |

One task, recorded by the agent's own screen recorder and left uncut: research across three source types, synthesis, terminal execution, and an Excel deliverable.

[![Watch the recording](assets/demo-poster.jpg)](https://engrix.github.io/engrix-agent-docs/)

[Watch the recording](https://engrix.github.io/engrix-agent-docs/), 8m34s at 1× speed. [Download the file](assets/demo.mp4). The recorder is one of the agent's own tools, so it captures the same machine the agent operates.

## How the claims stay honest

[`scripts/verify_docs_claims.py`](scripts/verify_docs_claims.py) reads each fact from the engine source and asserts that the measured value appears in the document citing it. Documents are compared to the registry, the file tree, and the route table, never to another document.

The gate can fail. Editing a measured value in a page makes it report a stale claim and exit non-zero instead of passing. A fact that cannot be measured is not published as a claim.

The engine's test suite is not quoted here. That count belongs to the engine's own CI and changes with every commit.

## Security posture

The tool surface is broad, so access is narrowed by construction. `WEB_HOST` must stay loopback (`127.0.0.1`, `localhost`, or `::1`), and the server refuses to start on any other address. The REST and WebSocket surfaces carry no auth layer, and the approval endpoint executes irreversible actions, so that check sits in the config class and raises at startup.

Write actions stage as reviewable diffs with an approval step. `ENGRIX_AUTO_APPROVE` defaults to `1`, which runs staged proposals immediately so the model sees the result in the same turn. This is a single-owner system, and setting the variable to `0` restores the manual queue. Sub-agents get a narrower surface than the parent: each division declares its own tool pool, and read-only divisions are fenced per tool at the host rather than by prompt instruction.

The source stays private because it contains the details of a running personal system.

## Quick start

This repository is documentation, so there is nothing to install. Clone it and run the check that needs no private engine:

```bash
git clone git@github-engrix:engrix-agent-docs.git
cd engrix-agent-docs
python scripts/check_docs_structure.py
```

That check resolves every internal link, scans for placeholders, verifies that every decision record has its required sections, and confirms the Indonesian and English editions state the same numbers.

If you also have the engine checkout, run the claim gate that measures the published numbers against the real source:

```bash
ENGRIX_REPO=/path/to/engrix-agent python scripts/verify_docs_claims.py
```

On Windows PowerShell, set the variable first: `$env:ENGRIX_REPO = "D:\path\to\engrix-agent"`.

## Documentation

Two languages, identical content. Every document exists in both editions.

| Section | What it answers | English | Indonesian |
|---|---|---|---|
| Learn | How do I check a claim myself? | [tutorials/en/](docs/tutorials/en/verify-a-claim.md) | [tutorials/id/](docs/tutorials/id/verifikasi-satu-klaim.md) |
| Do | How do I run the gate, or propose a decision? | [how-to/en/](docs/how-to/en/run-the-claim-gate.md) | [how-to/id/](docs/how-to/id/jalankan-pintu-klaim.md) |
| Look up | What exactly is the tool surface, the interface set, the known defects? | [reference/en/](docs/reference/en/tool-system.md) | [reference/id/](docs/reference/id/sistem-tool.md) |
| Understand | Why is the system shaped this way, and what does it get wrong? | [explanation/en/](docs/explanation/en/system-shape.md) | [explanation/id/](docs/explanation/id/bentuk-sistem.md) |
| Decide | Which decisions were made, and why? | [decisions/en/](docs/decisions/en/ADR-0001-one-process-architecture.md) | [decisions/id/](docs/decisions/id/ADR-0001-satu-proses-melayani-semua.md) |

The [documentation map](docs/index.md) lists every document. The [documentation standard](docs/DOCS-STANDARD.md) is the single source of the rules this repository follows.

## Architecture decisions

One decision per record. The number identifies the decision in both language editions.

| ADR | Decision |
|---|---|
| [ADR-0001](docs/decisions/en/ADR-0001-one-process-architecture.md) | One process serves everything |
| [ADR-0002](docs/decisions/en/ADR-0002-drawer-tool-system.md) | A drawer system for hundreds of tools |
| [ADR-0003](docs/decisions/en/ADR-0003-explicit-tool-registry.md) | An explicit, verified tool registry |
| [ADR-0004](docs/decisions/en/ADR-0004-provider-config-as-yaml.md) | Providers as configuration, not code |
| [ADR-0005](docs/decisions/en/ADR-0005-dual-storage.md) | Two storage engines, each for what it is good at |
| [ADR-0006](docs/decisions/en/ADR-0006-compression-keeps-the-core.md) | Compression that keeps the core |
| [ADR-0007](docs/decisions/en/ADR-0007-one-way-layering.md) | One-way layering |
| [ADR-0008](docs/decisions/en/ADR-0008-four-surfaces-one-build.md) | Four surfaces from one build |
| [ADR-0009](docs/decisions/en/ADR-0009-subagent-division-contracts.md) | A child gets a division, not the parent's tools |
| [ADR-0010](docs/decisions/en/ADR-0010-subagent-evidence-counting.md) | Every run is measured |
| [ADR-0011](docs/decisions/en/ADR-0011-subagent-report-shape.md) | The child returns a fixed report shape |
| [ADR-0012](docs/decisions/en/ADR-0012-subagent-result-markers.md) | Three markers say what the parent cannot trust |
| [ADR-0013](docs/decisions/en/ADR-0013-subagent-admission-control.md) | Admission control before the machine dies |
| [ADR-0014](docs/decisions/en/ADR-0014-empty-scan-is-a-failure.md) | An empty scan is a failure, not a pass |
| [ADR-0015](docs/decisions/en/ADR-0015-bilingual-publication-layout.md) | Two language editions, one number per decision |
| [ADR-0016](docs/decisions/en/ADR-0016-raw-audit-records-are-not-kept.md) | Raw audit records are not kept |
| [ADR-0017](docs/decisions/en/ADR-0017-the-gate-decides-the-numbers.md) | The gate decides the numbers |

## Contributing

Maintained by [engrix](https://github.com/engrix). Corrections, clarifications, and new decision records are welcome — read [CONTRIBUTING.md](.github/CONTRIBUTING.md) first.

Any change to a published number must land with the gate that proves it, and any change to one language edition must land in the other in the same commit. Report a factual error in a page as an issue; report a security problem privately by email to `engrix@users.noreply.github.com` — see [SECURITY.md](.github/SECURITY.md).

## License

[MIT](LICENSE), covering the documentation and the media files in this repository.
