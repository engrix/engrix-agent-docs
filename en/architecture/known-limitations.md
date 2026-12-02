# Known Limitations

The rest of this repository describes how the system works. This page describes where it breaks. Every figure below was measured from the source tree, and the script that produces them lives in the engine repository so a number here can be re-derived instead of trusted.

The reason to publish this page is narrow. A repository that documents only its successes is asking a reader to take the author's word for the parts that were left out. The parts left out are usually the interesting ones.

## The shape of the codebase

| Measure | Value |
|---|---|
| Backend Python files | 335 |
| Backend lines | 124,485 |
| Frontend files (`frontend/src`, ts/tsx/css) | 112 |
| Frontend lines | 40,134 |
| Test files | 140 |
| Test lines | 37,577 |
| Test lines per 100 source lines | 30.2 |
| Modules over 400 lines | 105 |
| Modules over 800 lines | 37 |
| Functions over 200 lines | 29 |
| Largest module | `agent/loop.py`, 6,758 lines |
| Largest function | `loop.py::_run_agent_openai`, 5,876 lines, starting at line 523 |

The engine enforces its own size ceiling. `tests/test_repo_shape_gate.py` sets `MAX_MODULE_LINES = 400` and `MAX_FUNCTION_LINES = 200`, and `scripts/repo_shape_baseline.json` records the current state: 105 modules over 400 lines, a maximum module of 6,727 lines at the time the baseline was written, and a maximum function of 5,848 lines.

The gate is a ratchet. It fails when a new offender appears and passes when an existing one grows, because existing offenders are listed in the baseline. That is a deliberate trade: blocking every commit until 105 modules are split would stop all work. The cost is that the debt is frozen rather than scheduled.

One consequence is already recorded in the test suite. `tests/test_scoping_unbound_local.py` exists because of a specific failure: a local import around line 2221 of `loop.py` reclassified a module-level name as local for the entire function scope, and the resulting `UnboundLocalError` killed every turn until it was found. A function of 5,876 lines has roughly 450 locals in one scope. The test is a general AST detector for that class of bug, which is the right response. The condition that produces the bug is the function's size.

## Error handling

The backend contains 1,784 `except` clauses and zero bare `except:`. The absence of bare excepts is real and mechanical: a search for the exact pattern returns nothing.

Of those 1,784 clauses, 1,077 are followed by no log call and no re-raise within the next five lines. That count is a heuristic on a five-line window, so it overstates the problem: an error logged ten lines later is counted as silent. It also understates it, because a `logger.debug` call satisfies the check while writing nothing a reader would ever see.

The placement matters more than the count. `loop.py:5448` catches an exception while reading the verification ledger and assigns `_ledger = None`. The gate that requires a task to be verified before it can be closed then reads that as "no edits happened this task" and stays open. The failure mode is a closed task with no verification and no record of why the check did not run.

`loop.py:1450` swallows a checkpoint write failure. The checkpoint is what makes a crashed turn resumable, so the loss surfaces later as a turn that cannot be resumed, with no log line connecting the two events.

## The test suite

The full suite, measured in one process:

| Result | Count |
|---|---|
| Passed | 1,803 |
| Failed | 25 |
| Skipped | 13 |
| Expected failures | 9 |
| Duration | 879 seconds |

Run individually, 19 of the 25 failures do not reproduce. `tests/test_desktop_batch.py` passes 17 of 17 alone and fails 10 times inside the full run. `tests/test_tool_battery.py::TestKernelSuite` passes 8 of 8 alone and fails 7 times inside the full run. Both groups depend on wall-clock timing and shared kernel state, so the full run is measuring the harness as much as the code.

The six that reproduce are not product bugs:

| Group | Cause |
|---|---|
| `tests/test_ml_pipeline.py` | A manual `.bak` backup of a config file sits in the source tree, and a housekeeping test forbids that |
| `tests/test_repo_shape_gate.py` (two cases) | The baseline records `run_agent:6373` and the function now starts at 6401. Same function, drifted line number, baseline not regenerated |
| `tests/test_repo_shape_gate.py` (third case) | `model-chain-suite.log` sits at the repository root and is not declared |
| `backend/tests/test_muse_re_adoption.py` | The test asserts the pre-coalescing buffer contract. Production now merges consecutive deltas to stop a replay storm, so two identical events become one |
| `backend/tests/test_ws_turn_buffer_ttl.py` | Same coalescer, same stale assertion |

The real defect is not the 25. It is that nothing runs the suite. The repository has no `.github` directory, no workflow, and no hook. `scripts/test_runner.py` runs `pytest tests/` and does not include `backend/tests/`, so two of the six reproducing failures sit outside the only runner that exists. A suite that nobody runs cannot report a regression, and a baseline file that is never regenerated turns a real failure into a permanent expected one.

## Security posture

This system runs for one person on one machine, over loopback, with no multi-tenant surface. Several layers are open on purpose and are not defects. Separating those from the ones that are genuinely exposed is the useful work.

### Deliberate choices

The local HTTP API has no authentication. That decision is enforced rather than documented: `config.py:503` raises `ValueError` when `WEB_HOST` is not a loopback address, with the reason stated in the message. The server cannot start on a LAN interface even if the setting is changed by mistake.

The credential-file read guard was removed on purpose, and the consequence is written at the top of the module that removed it: the contents of `.env`, `.pem`, and key files can enter a tool result, and therefore the model context. The write fence over the same files was kept.

### Real exposure

A fetched page can reach a shell. The defense is one prompt line at `personality/prompts/core/core_rules.py:638`, which tells the model that content inside `[BEGIN EXTERNAL CONTENT]` markers is untrusted data. A search across the entire backend for that marker string returns exactly one hit: that line. No code emits the markers. Tool results are stamped with a `[received ...]` header and appended verbatim.

The fence around writes is two entire drives. `.env:154` sets `SANDBOX_WHITELIST_DIRS=C:\, D:\, ...`, and the terminal guard treats every whitelist entry exactly like the sandbox. Combined with the previous paragraph, the path from a hostile web page to an irreversible write on either drive has no structural barrier, only an instruction the model is asked to follow.

Secret redaction exists and does not cover the main path. `redact_secrets` is defined at `subagent/evidence.py:302` and called at eight sites: the subagent transcript, the broadcast log, the evidence store, the resume context, `evaluation/capture.py`, `memory/verification.py`, and `tools/output_caps.py`. `agent/tool_exec.py` does not call it. Tool results and arguments are bounded to 2,400 characters and written to SQLite unredacted, then served to the interface at up to 32,000 characters per call. Arguments are filtered by key name only, so a secret passed inside a `command` or `content` string survives.

The audit log has the same gap. `tools/terminal/terminal_tools.py` writes `command={command!r}` at 43 call sites into a rotating log that retains roughly 60 MB. A command carrying a bearer token is written to disk verbatim.

## Claims the code does not implement

Three places where the documentation describes a mechanism that does not exist.

| Claim | Where it is stated | What the code does |
|---|---|---|
| Three evidence markers distinguish unverified, unchecked, and mismatched child reports | `subagent/contracts.py:117-119`, and the parent prompt | Only `MARKER_NO_EVIDENCE` is ever assigned, at `evidence.py:431`, `report_form.py:86`, and `runner.py:969`. `MARKER_UNPROVEN` and `MARKER_CLAIM_MISMATCH` have zero assignment sites |
| A wall-clock budget wraps the run up early | `agent/stop_reasons.py:69` defines `TIME_CAP`, and `:184` describes it | `TIME_CAP` appears zero times in `agent/loop.py`. The only emitters are in `subagent/runner.py`. The main loop is bounded by iteration count alone |
| Read-only divisions cannot write | The division contract and the child prompt | `publish_artifact` and `deliver_file` are always-on tools and are absent from `WRITE_TOOL_NAMES` at `tools/divisions.py:292`, so a read-only child can still publish to the document panel and push files to the owner |

The third one is the most consequential, because the division fence is the entire security model for parallel children. It is enforced by class of tool, not by path: a `coding` child writes anywhere inside the whitelist, which is both drives.

## What is measured

The distinction that matters when reading any claim in this repository:

| Claim | Measured | How |
|---|---|---|
| Tool count and category count | Yes | Read from the live registry by the docs gate |
| Line counts, module sizes, function spans | Yes | AST walk over the source tree |
| Subagent evidence counters | Yes | SQL over the evidence table, per run |
| Test suite status | Yes, on demand | A full run takes 879 seconds and nothing schedules it |
| Tool correctness | Partly | `tests/test_tool_battery.py` exercises the tools that can run without external accounts |
| Task success rate | No | No held-out task set exists, so there is no denominator |
| Tool selection accuracy | No | The router logs its choices and nothing scores them |
| Recovery after a failed tool call | No | Failures are counted, not classified |

## How to read this page

The defects here were found in one audit pass by reading the source. That is not the same as a complete list, and the author of this page is the author of the system it criticises, which is a reason to check the claims rather than accept them.

Every figure is re-derivable. The measurement script, the shape baseline, and the docs gate are all in the repository, and the gate fails when a published number stops matching the code.

The work these findings feed into is on the [roadmap](../roadmap.md).

## Related reading

- [What the agent gets wrong](epistemic-limits.md) covers the epistemic side: what the system cannot know about its own answers.
- [Sub-agents](subagents.md) describes the evidence model whose markers this page corrects.
- [The flow of one turn](flow.md) shows where tool results enter the context, which is the path the exposure section follows.
