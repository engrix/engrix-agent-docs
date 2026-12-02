# Roadmap

Each item states what exists today and what does not. Nothing here is dated by promise.

| Item | Status | Where it stands |
|---|---|---|
| Core agent loop, tools, memory | **Shipped** | Daily production use |
| Sub-agents with division-scoped tool pools | **Shipped** | Thirteen divisions, admission control, mechanical evidence per run, resume on a finished child. Read-only divisions fenced at the host |
| Four UI surfaces including desktop copilot | **Shipped** | All four render from one build; the desktop shell is a thin Electron wrapper with always-on-top, global hotkey, tray, and capture exclusion |
| Screen recording (button and tool) | **Shipped** | In-app button, used to capture this repository's demo |
| Portable pack and backup repositories | **Shipped** | `engrix.exe` launcher; GitHub backups |
| Transport split | **Shipped** | `main.py` is 515 lines of app assembly with one catch-all route; the other 53 route handlers live in 13 domain modules under `transport/routes/` |
| Contract gates on tools and routes | **Shipped** | Registry parity, category and sub-domain contracts with a self-test, route snapshot, prompt-mirror sync, docs-claim gate |
| Capture engine | **Partial** | `evaluation/capture.py` records what the agent saw and did; analysis on top of that capture is not built |
| ML to close information gaps | **Partial** | `ml/` online learning exists; the gap-reduction goal below is unfinished |
| Deeper desktop overlay | **Partial** | Always-on-top copilot ships; richer interaction with host applications does not |
| COM Office as tools | **Not started** | File-level Excel, CSV, and PDF export ships today; controlling live Office applications is separate |

## Recently landed

| Change | What it means |
|---|---|
| The engine stopped being one giant entry file | `main.py` is 515 lines of app assembly and a single catch-all route. The HTTP surface is 53 route handlers across 13 domain modules |
| Sub-agents became a real subsystem | `subagent/` holds contracts, evidence, report shape, artifacts, resume, watchdog, and worktrees. The earlier roadmap line calling sub-agents "a concept, not started" is gone because the work landed |
| The claim gates became real gates | A gate that reports PASS while measuring nothing is worse than no gate. The docs gate once printed `ALL CLAIMS MATCH` while the engine had moved on, because it checked that a document contained a string instead of that the string was still correct. It later crashed before finishing. Both defects are fixed, and it now fails loudly on an empty or unmeasurable scan |

**Still not built:** analysis on top of the capture engine, richer desktop overlay interaction, and COM Office control. Each stays on this page until it ships.

## Open questions

**Can sub-agent output be trusted?** This was open; it now has a mechanical answer rather than a procedural one. Every child run carries evidence counters, a verdict derived from them, secret redaction, and injection filtering, and a child that reports success with zero verification is labelled unverified instead of believed. What remains open is arbitration one level down: two children editing the same file. The worktree module exists (`subagent/worktree.py`) but is not wired into the spawn path, so concurrent children can still collide, and a merge policy for conflicting edits is a human decision rather than something the engine should guess.

**What if frequency-based recommendations create a feedback loop?** The goal is not a smarter agent but a better-informed one: which tools mattered this week, which mistakes keep repeating across sessions. It can fail in a specific way. If the model keeps being fed what it already uses, it never discovers a better path, so any ranking signal has to include outcome quality (did the task succeed) and not just usage counts.

**How far can "runs above other applications" go?** The copilot already floats above applications. Reading the document the owner is editing and acting inside it is where COM control and desktop-control tools meet. They are designed together, not bolted on.

**Why tools for Office rather than another integration layer?** Word, Excel, and PowerPoint as first-class tools would let the agent work inside live documents, editing a spreadsheet the owner already has open, instead of only producing files. Not started. File-level export covers part of the need today.

**Why list known bugs?** Several small bugs remain across surfaces. They are tracked and fixed continuously. A portfolio claiming zero bugs is claiming zero usage.
