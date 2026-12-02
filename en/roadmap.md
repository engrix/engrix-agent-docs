# Roadmap

Each row states what exists today and what does not. No row carries a delivery date.

| Item | Status | Where it stands |
|---|---|---|
| Core agent loop, tools, memory | Shipped | Daily production use |
| Sub-agents with division-scoped tool pools | Shipped | Thirteen divisions, admission control, mechanical evidence per run, resume on a finished child. Read-only divisions are fenced at the host |
| Four UI surfaces including desktop copilot | Shipped | All four render from one build. The desktop shell is a thin Electron wrapper with always-on-top, global hotkey, tray, and capture exclusion |
| Screen recording (button and tool) | Shipped | In-app button, used to record this repository's demo |
| Portable pack and backup repositories | Shipped | `engrix.exe` launcher and GitHub backups |
| Transport split | Shipped | `main.py` is 515 lines of app assembly with one catch-all route. The other 53 route handlers live in 13 domain modules under `transport/routes/` |
| Contract gates on tools and routes | Shipped | Registry parity, category and sub-domain contracts with a self-test, route snapshot, prompt-mirror sync, docs-claim gate |
| Capture engine | Partial | `evaluation/capture.py` records what the agent saw and did. Analysis on top of that capture is not built |
| ML to close information gaps | Partial | `ml/` online learning exists. The gap-reduction goal further down is unfinished |
| Deeper desktop overlay | Partial | Always-on-top copilot ships. Richer interaction with host applications does not |
| COM Office as tools | Not started | File-level Excel, CSV, and PDF export ships today. Controlling live Office applications is separate work |

## Recently landed

| Change | What it means |
|---|---|
| The engine stopped being one giant entry file | `main.py` is 515 lines of app assembly and a single catch-all route. The HTTP surface is 53 route handlers across 13 domain modules |
| Sub-agents became a real subsystem | `subagent/` holds contracts, evidence, report shape, artifacts, resume, watchdog, and worktrees. An earlier version of this page listed sub-agents as a concept. That row is gone because the work landed |
| The claim gates became real gates | A gate that reports PASS while measuring nothing is worse than no gate. The docs gate once printed `ALL CLAIMS MATCH` while the engine had moved on, because it checked that a document contained a string, not that the string was still true. A later version crashed before finishing. Both defects are fixed, and the gate now fails on an empty or unmeasurable scan |

Four things are still not built: analysis on top of the capture engine, the outcome weighting behind the ML goal, richer desktop overlay interaction, and COM Office control. Each stays on this page until it ships.

## Open questions

Sub-agent trust now has a mechanical answer. Every child run carries evidence counters, a verdict derived from those counters, secret redaction, and injection filtering, and a child that reports success with zero verification is labelled unverified instead of believed. The open part is arbitration one level down: two children editing the same file. `subagent/worktree.py` exists and is not wired into the spawn path, so concurrent children can still collide, and a merge policy for conflicting edits stays a human decision. Until that wiring lands, parallel coding work is safe only when each child owns a different file.

Recommendation ranking can feed on itself. The goal is a better-informed agent, which means knowing which tools mattered this week and which mistakes repeat across sessions. It fails in a specific way: if the model keeps being fed what it already uses, it never finds a better path. Any ranking signal therefore has to carry outcome quality, whether the task succeeded, and not usage counts alone. Usage counts are recorded today. The outcome weighting is not built.

Runs above other applications stop at the window. The copilot already floats above every application, and desktop control can see, click, and type inside another window. Reading the document the owner is editing and acting inside it is the next step, where COM control and desktop-control tools meet. Today the agent can drive an application's window but cannot edit the file open inside it.

Office tools would work inside live documents. Word, Excel, and PowerPoint as first-class tools would let the agent edit a spreadsheet the owner already has open, instead of only producing files. Not started. File-level export covers part of the need today and requires no Office install; COM control requires one.

Several small bugs remain across the surfaces. They are tracked and fixed as they surface. A portfolio claiming zero bugs is claiming the software has never been used.

The engine's own test suite is not quoted on this page. Its pass count belongs to the engine repository and changes with every commit, so a number written here would not stay true.
