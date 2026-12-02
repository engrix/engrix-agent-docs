# Roadmap

Each row states what exists today and what does not. No row carries a delivery date. This is a personal codebase maintained in stages, so a schedule written here would be a guess presented as a commitment.

## What ships today

| Item | Status | Where it stands |
|---|---|---|
| Core agent loop, tools, memory | Shipped | Daily production use |
| Sub-agents with division-scoped tool pools | Shipped | Thirteen divisions, admission control, mechanical evidence per run, resume on a finished child. Read-only divisions are fenced by tool class, not by path |
| Four UI surfaces including desktop copilot | Shipped | All four render from one build. The desktop shell is a thin Electron wrapper with always-on-top, global hotkey, tray, and capture exclusion |
| Screen recording (button and tool) | Shipped | In-app button, used to record this repository's demo |
| Portable pack and backup repositories | Shipped | `engrix.exe` launcher and GitHub backups |
| Transport split | Shipped | `main.py` is 515 lines of app assembly with one catch-all route. The other 53 route handlers live in 13 domain modules under `transport/routes/` |
| Contract gates on tools and routes | Shipped | Registry parity, category and sub-domain contracts with a self-test, route snapshot, prompt-mirror sync, docs-claim gate |
| Capture engine | Partial | `evaluation/capture.py` records what the agent saw and did. Analysis on top of that capture is not built |
| ML to close information gaps | Partial | `ml/` online learning exists. The gap-reduction goal further down is unfinished |
| Deeper desktop overlay | Partial | Always-on-top copilot ships. Richer interaction with host applications does not |
| COM Office as tools | Not started | File-level Excel, CSV, and PDF export ships today. Controlling live Office applications is separate work |

## The maintenance position

The codebase is 124,485 lines of backend Python across 335 files, plus 40,134 lines of frontend across 112 files. One person maintains it. That ratio is the constraint every plan below has to respect, and it explains why some known defects are recorded rather than fixed.

The current state is honest about three things.

The size debt is frozen, not scheduled. 105 modules exceed the 400-line ceiling the repository itself sets, and the largest is 6,758 lines. The shape gate is a ratchet: it blocks new offenders and lets existing ones grow. Splitting them all would stop all other work for a long time, so the debt is recorded in `scripts/repo_shape_baseline.json` where it can be seen and measured.

Some security layers are open on purpose. The local API has no authentication, because the server refuses to bind to anything but loopback and the check is enforced in configuration rather than documented. The credential-file read guard was removed deliberately, with the consequence written in the module header. These are not oversights. They are choices appropriate to one user on one machine, and they would be defects in a multi-tenant deployment.

Known bugs exist and are fixed as they surface. A portfolio claiming zero bugs is claiming the software has never been used. [Known limitations](architecture/known-limitations.md) lists the ones that were measured in one audit pass, including three where the documentation described a mechanism the code does not implement.

## Benchmarking the agent

No held-out task set exists today, so the system has no denominator. Every claim about agent quality is currently an impression. This is the largest gap in the project, and it is the first thing the plan below addresses.

The trap to avoid is building a benchmark that measures the wrong thing. A task set written by the same person who wrote the engine, using tasks the engine has already been seen to solve, produces a number that goes up and means nothing. The design has to be adversarial to its own author.

| Stage | What it produces | Why it is ordered here |
|---|---|---|
| Freeze a task set | 50 to 100 tasks with a stated expected outcome each, written before the run, stored in the repository | Without a fixed set, every later number is unfalsifiable |
| Build a harness | One command that runs the set, records pass or fail per task, and writes a machine-readable result | A benchmark that needs a human to judge each run will not be run |
| Establish a baseline | The first honest score, including the tasks the agent fails | A baseline that only lists successes is a marketing page |
| Classify failures | Each failure tagged by cause: wrong tool, wrong retrieval, wrong reasoning, gave up, timed out | The count alone does not tell you what to fix |
| Iterate against a holdout | Tune on one half, report on the other | Tuning on the whole set turns the benchmark into a memory test |

Four properties the set needs, each because of a specific failure mode:

- Tasks with a checkable answer. A task whose success is a judgement call cannot be scored by a script, and a benchmark that needs a human judge does not scale past a dozen runs.
- Tasks that require a tool. If a task can be answered from model weights alone, it measures the model rather than the agent.
- Tasks the agent currently fails. A set the agent already passes measures nothing after the first run.
- Tasks that cannot be memorised. The set has to stay out of any retrieval corpus the agent can search, or the agent will retrieve the answer instead of deriving it.

The intended first output is a single number with a stated confidence interval, published on this page next to the date of the run and the commit it was measured on. If the number is low, it gets published at that value.

## Benchmarking the tools

There is a tool battery today. `tests/test_tool_battery.py` exercises the tools that can run without an external account, and it is the only mechanical check of tool behaviour that exists. It measures that a tool does not crash. It does not measure whether the tool was chosen correctly, or whether the agent recovered when the tool failed.

Three metrics are missing, in order of how much they would change decisions.

| Metric | What it answers | What it needs |
|---|---|---|
| Tool selection accuracy | Given a task, did the agent pick the right tool the first time | A labelled mapping from task to intended tool, which the frozen task set can carry |
| Recovery rate | When a tool fails, how often does the agent find a working alternative instead of repeating the same call | Failure classification per call, which is recorded but never scored |
| Cost per successful task | How many tool calls and how many tokens does one completed task consume | Aggregation over the existing telemetry, no new instrumentation |

The recovery metric is the one worth building first, because the failure it measures is the most common one in practice. A tool that errors and a tool that returns an empty result are handled the same way today, and neither is scored. The engine counts failures and does not classify them, so it cannot distinguish a network timeout from a wrong argument.

A fourth metric is deliberately excluded. Tool latency is easy to measure and mostly reflects the external service rather than the tool's design, so it would rank tools by which API they happen to call.

## Recently landed

| Change | What it means |
|---|---|
| The engine stopped being one giant entry file | `main.py` is 515 lines of app assembly and a single catch-all route. The HTTP surface is 53 route handlers across 13 domain modules |
| Sub-agents became a real subsystem | `subagent/` holds contracts, evidence, report shape, artifacts, resume, watchdog, and worktrees. An earlier version of this page listed sub-agents as a concept. That row is gone because the work landed |
| The claim gates became real gates | A gate that reports PASS while measuring nothing is worse than no gate. The docs gate once printed `ALL CLAIMS MATCH` while the engine had moved on, because it checked that a document contained a string, not that the string was still true. A later version crashed before finishing. Both defects are fixed, and the gate now fails on an empty or unmeasurable scan |
| The limitations became a page | The repository described how the system works and never described how it fails. [Known limitations](architecture/known-limitations.md) now carries the measured shape debt, the test suite state, the real security exposure, and three claims the code does not implement |

## Open questions

Sub-agent trust now has a mechanical answer for the single-child case. Every child run carries evidence counters, a verdict derived from those counters, secret redaction, and injection filtering. A child that reports success with zero verification is labelled unverified instead of believed. Two of the three documented markers are not implemented, which [known limitations](architecture/known-limitations.md) records.

The open part is arbitration one level down: two children editing the same file. `subagent/worktree.py` exists and is not wired into the spawn path, so concurrent children can still collide, and a merge policy for conflicting edits stays a human decision. Until that wiring lands, parallel coding work is safe only when each child owns a different file.

Recommendation ranking can feed on itself. The goal is a better-informed agent, which means knowing which tools mattered this week and which mistakes repeat across sessions. It fails in a specific way: if the model keeps being fed what it already uses, it never finds a better path. Any ranking signal therefore has to carry outcome quality, whether the task succeeded, and not usage counts alone. Usage counts are recorded today. The outcome weighting is not built.

Runs above other applications stop at the window. The copilot already floats above every application, and desktop control can see, click, and type inside another window. Reading the document the owner is editing and acting inside it is the next step, where COM control and desktop-control tools meet. Today the agent can drive an application's window but cannot edit the file open inside it.

Office tools would work inside live documents. Word, Excel, and PowerPoint as first-class tools would let the agent edit a spreadsheet the owner already has open, instead of only producing files. Not started. File-level export covers part of the need today and requires no Office install; COM control requires one.

The engine's own test suite is not quoted on this page. Its pass count changes with every commit, so a number written here would not stay true. The suite state, including the failures that reproduce and the reason nothing runs it, is in [known limitations](architecture/known-limitations.md).
