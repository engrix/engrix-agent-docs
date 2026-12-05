# Roadmap: what ships and what is planned

Each row states whether a subsystem exists. No row carries a delivery date; this is a personal codebase maintained in stages, so a schedule here would be a guess presented as a commitment.

## Status inventory

| Item | Status | Proof |
| --- | --- | --- |
| Core agent loop | Shipped | `backend/src/engrix/agent/loop.py` in daily use |
| Tool registry | Shipped | `EXPECTED_REGISTRY_COUNT = 557` at `backend/src/engrix/tools/registry_check.py:81` |
| Layered memory | Shipped | `backend/src/engrix/storage/sqlite.py` and `backend/src/engrix/memory/` |
| Sub-agent divisions | Shipped | 13 contracts at `backend/src/engrix/subagent/contracts.py:145-187` |
| Four UI modes | Shipped | `frontend/src/store/uiModeStore.ts:21` |
| Screen recording | Shipped | `backend/src/engrix/tools/device/screen_record_tools.py:3-20`, `frontend/src/api/http.ts:328-342` |
| Transport split | Shipped | `main.py` is 515 lines of app assembly; 53 route handlers in 13 domain modules |
| Contract gates on tools and routes | Shipped | `registry_check.py`, `check_contracts.py`, `route_module_check.py`, docs claim gate |
| Desktop overlay | Shipped | `desktop/main.js:152,158`, `backend/src/engrix/tools/desktop/desktop_control_tools.py` |
| Portable pack | Shipped | `packaging/launcher_entry.py:38-68`, `dist_exe/engrix.exe` |
| Capture engine | Partial | `backend/src/engrix/evaluation/capture.py` records what the agent saw and did; analysis on top is not built |
| ML information-gap work | Partial | `backend/src/engrix/ml/ml_online.py` and `backend/src/engrix/ml/route_baseline.py` exist; gap reduction is unfinished |
| Deeper desktop overlay | Partial | The always-on-top copilot ships; richer interaction with host applications does not |
| COM Office as tools | Shipped | `word_edit` at `tools/documents/word_tools.py:728`, `word_create` at `:705`, `excel_edit` at `tools/documents/excel_tools.py:574`, `excel_recalc` at `:600`, `EnsureDispatch("PowerPoint.Application")` at `tools/documents/pptx_tools.py:183-185`, headless launches at `tools/documents/health_tools.py:29-31` |
| Worktree arbitration for parallel children | Not started | `subagent/worktree.py:141` defines `create_worktree`, but no reference from `subagent/runner.py` or `agent/`; only `tests/test_worktree_cycle.py` exercises it |
| Tool-metric instrumentation | Not started | Selection accuracy, recovery rate, and cost per task are ideas, not implemented |
| GitHub backups | Unverified | No backing artefact was found in the engine |

## Maintenance position

The codebase is 124,485 lines of backend Python across 335 files, plus 40,134 lines of frontend across 112 files. One person maintains it. That ratio is the constraint every plan respects.

| Condition | State |
| --- | --- |
| Size debt | Frozen, not scheduled: 105 modules exceed the 400-line ceiling; the largest is 6,758 lines; the shape gate is a ratchet |
| Security layers | Open on purpose: local API has no auth because the server refuses non-loopback binding; the credential-file read guard was removed deliberately |
| Known bugs | Fixed as they surface; [known limitations](known-limitations.md) lists the measured ones, including three claims the code does not implement |

## Benchmarking the agent

No held-out task set exists, so the system has no denominator. Every claim about agent quality is an impression. `backend/src/engrix/scripts/continuity_benchmark.py` is not a benchmark harness: `scripts/continuity_benchmark.py:3-7` measures memory continuity between two tasks, not agent task success.

The design must be adversarial to its own author. A task set written by the same person who wrote the engine, using tasks the engine has already solved, produces a number that goes up and means nothing.

| Stage | Output | Reason |
| --- | --- | --- |
| Freeze a task set | Tasks with a stated expected outcome, written before the run | Without a fixed set, every later number is unfalsifiable |
| Build a harness | One command that runs the set and writes a machine-readable result | A benchmark needing a human judge will not be run |
| Establish a baseline | The first honest score, including failures | A baseline listing only successes is a marketing page |
| Classify failures | Each failure tagged by cause | The count alone does not tell you what to fix |
| Iterate against a holdout | Tune on one half, report on the other | Tuning on the whole set turns the benchmark into a memory test |

Required properties of the task set:

- Checkable answers, so a script can score them
- Tool dependence, so the set measures the agent rather than model weights
- Tasks the agent currently fails, so the first run is informative
- Tasks outside any retrieval corpus the agent can search, so it cannot retrieve the answer

## Benchmarking the tools

`tests/test_tool_battery.py` exercises tools that need no external account. It measures that a tool does not crash, not whether the tool was chosen correctly or whether the agent recovered.

| Metric | Status | What it needs |
| --- | --- | --- |
| Tool selection accuracy | Not implemented | A labelled task-to-intended-tool mapping |
| Recovery rate | Not implemented | Failure classification per call; failures are recorded but never scored |
| Cost per successful task | Not implemented | Aggregation over existing telemetry |
| Tool latency | Deliberately excluded | It mostly reflects the external service, not the tool's design |

## Open questions

Sub-agent trust has a mechanical answer for the single-child case: every run carries evidence counters, a verdict derived from those counters, secret redaction, and injection filtering. A child reporting success with zero verification is labelled unverified. Two of the three documented markers are not implemented; [known limitations](known-limitations.md) records them.

Arbitration between two children editing the same file is open. `subagent/worktree.py` exists but is not wired into the spawn path, so concurrent children can collide and a merge policy stays a human decision.

Recommendation ranking can feed on itself. If the model keeps being fed what it already uses, it never finds a better path. Any ranking signal must carry outcome quality and not usage counts alone. Usage counts are recorded today; outcome weighting is not built.

Acting inside a live document remains open. The copilot floats above every application and desktop control can click and type inside another window, but the agent cannot edit the file open inside it through COM control today.

## See also

- [System shape](../../explanation/en/system-shape.md)
- [ADR-0003: explicit tool registry](../../decisions/en/ADR-0003-explicit-tool-registry.md)
- [Interfaces: ports, routes, and surfaces](interfaces.md)
- [Tool system: 557 tools behind 27 drawers](tool-system.md)
- [Known limitations: measured defects in the engine](known-limitations.md)
