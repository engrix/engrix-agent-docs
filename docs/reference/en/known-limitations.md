# Known limitations: measured defects in the engine

The other pages describe how the system works. This page describes where it breaks. This list is curated, not exhaustive. Every figure was measured from the source tree.

## Measurement ownership

| Artifact | Location | Role |
| --- | --- | --- |
| Docs claim gate | `scripts/verify_docs_claims.py` in this repository | Reproduces the published numbers from the engine and asserts each one appears in its page |
| Engine gates | `backend/src/engrix/tools/registry_check.py`, `backend/src/engrix/scripts/route_module_check.py` | Registry and route checks owned by the engine |
| Shape baseline | `backend/src/engrix/scripts/repo_shape_baseline.json` | Records current module and function debt |

The measurement script for these figures lives in this repository, not in the engine. The engine keeps its own gates under `backend/src/engrix/scripts/` and `scripts/`.

## Codebase shape

Line-count conventions: raw lines are `splitlines()` counts over matching files; non-blank lines exclude whitespace-only lines.

| Measure | Value |
| --- | --- |
| Backend Python files | 335 |
| Backend lines | 124,485 |
| Backend non-blank lines | 109,374 |
| Frontend files (`frontend/src`, ts/tsx/css) | 112 |
| Frontend lines | 40,134 |
| Frontend non-blank lines | 36,343 |
| Test files | 140 |
| Test lines | 37,577 |
| Modules over 400 lines | 105 |
| Modules over 800 lines | 37 |
| Functions over 200 lines | 29 |
| Largest module | `agent/loop.py`, 6,758 lines |
| Largest function | `loop.py::_run_agent_openai`, 5,876 lines, starting at line 523 |
| `run_agent` | starts at line 6401 |

`run_agent` is a separate function starting at line 6401. The shape baseline records `run_agent:6373`; that is the same function with a drifted line number, not a contradiction of the 5,876-line figure. The gate's `measure()` reads 99 test files and 27,362 lines from `tests/` only; the published figures above total both test directories.

The engine's shape gate (`tests/test_repo_shape_gate.py`) sets `MAX_MODULE_LINES = 400` and `MAX_FUNCTION_LINES = 200`. `scripts/repo_shape_baseline.json` records 105 modules over 400 lines, a maximum module of 6,727 lines at baseline time, and a maximum function of 5,848 lines. The gate is a ratchet: it fails on new offenders and lets existing ones grow. The debt is frozen, not scheduled.

`tests/test_scoping_unbound_local.py` exists because a local import near line 2221 of `loop.py` reclassified a module-level name as local for the whole function, and the resulting `UnboundLocalError` killed every turn until found. A 5,876-line function holds roughly 450 locals in one scope.

## Error handling

| Measure | Value |
| --- | --- |
| `except` clauses | 1,784 |
| Bare `except:` | 0 |
| Silent clauses | 1,077 |

The backend contains 1,784 `except` clauses and zero bare `except:`. Of those, 1,077 are followed by no log call or re-raise within the next five lines.

The silent count is a five-line-window heuristic: it overstates cases logged later and understates cases satisfied by a `logger.debug` that writes nothing a reader sees.

| Site | Failure |
| --- | --- |
| `loop.py:5449` | Exception reading the verification ledger assigns `_ledger = None`; the verified-before-close gate reads this as "no edits happened" and stays open, leaving a closed task with no verification and no record of why |
| `loop.py:1450` | Checkpoint write failure is swallowed; a crashed turn cannot be resumed, with no log line linking the two |

## Test suite

Measured in one process: 1,803 passed, 25 failed, 13 skipped, 9 expected failures, 879 seconds. Run individually, 19 of the 25 failures do not reproduce.

| Group | Alone | Full run |
| --- | --- | --- |
| `tests/test_desktop_batch.py` | 17 of 17 pass | 10 fail |
| `tests/test_tool_battery.py::TestKernelSuite` | 8 of 8 pass | 7 fail |

The six reproducing failures are not product bugs.

| Group | Cause |
| --- | --- |
| `tests/test_ml_pipeline.py` | A manual `.bak` config backup in the source tree trips a housekeeping test |
| `tests/test_repo_shape_gate.py` (two cases) | Baseline records `run_agent:6373`; the function now starts at 6401 |
| `tests/test_repo_shape_gate.py` (third case) | `model-chain-suite.log` at the repository root is undeclared |
| `backend/tests/test_muse_re_adoption.py` | Test asserts the pre-coalescing buffer contract; production now merges consecutive deltas to stop a replay storm |
| `backend/tests/test_ws_turn_buffer_ttl.py` | Same coalescer, same stale assertion |

Nothing schedules the suite. The repository has no `.github` directory, workflow, or hook. `scripts/test_runner.py` runs `pytest tests/` and excludes `backend/tests/`, leaving two of the six reproducing failures outside the only runner.

## Security posture

| Choice | Enforcement |
| --- | --- |
| No authentication on the local HTTP API | `config.py:504-509` refuses a non-loopback `WEB_HOST`; the server cannot start on a LAN interface |
| Credential-file read guard removed | `.env`, `.pem`, and key file contents can enter a tool result and the model context; the write fence was kept |

| Finding | Evidence |
| --- | --- |
| A fetched page can reach a shell | The only defense is one prompt line at `personality/prompts/core/core_rules.py:638`; `[BEGIN EXTERNAL CONTENT]` has exactly one hit across the backend and no code emits the markers |
| Tool results are appended verbatim | Results get a `[received ...]` header; there is no structural barrier between a hostile page and a write |
| Sandbox whitelist spans two drives | `.env:154` sets `SANDBOX_WHITELIST_DIRS=C:\, D:\, ...`; the terminal guard treats whitelist entries like the sandbox |
| Secret redaction misses the main path | `redact_secrets` is defined at `subagent/evidence.py:302` and called at eight sites; `agent/tool_exec.py` does not call it |
| Tool results persist unredacted | Arguments and results are capped at 2,400 characters and written to SQLite unredacted, then served at up to 32,000 characters per call; arguments are filtered by key name only |
| Audit log writes raw commands | `tools/terminal/terminal_tools.py` logs `command={command!r}` at 11 call sites into a rotating log of roughly 60 MB |

## Data layer limits

| Limit | Evidence |
| --- | --- |
| 28 `_cursor()` call sites above the memory layer | The declared layer chain `storage → memory` permits the memory layer's own 124 sites. Outside `storage/` and `memory/`: `agent/loop.py:342,5853,5897`, `agent/pattern_miner.py:78,130`, `agent/preflight.py:189` (raw `SELECT` at `:191`), `agent/_loop_helpers.py:821`, `tools/memory/memory_tools.py:165`, `tools/search/search_tools.py:286`. Nine of the 28 are `with db._cursor()` blocks. The breakdown is `agent` 7, `tools` 5, `publication` 13, `subagent` 2, `ml` 1. |
| One in-process lock serialises every database read and write | `_db_write_lock` in `storage/sqlite.py:898-900,929-930` covers every `_cursor()` operation |
| DDL owned by at least four modules | `memory/telemetry.py:43-73`, `memory/subagent_runs.py:73-81`, `storage/sqlite.py:592+`, plus `memory/turn_checkpoint.py:67` and `memory/categories.py:74` |
| Long-term memory claims written by the model | `memory_claims` table at `storage/sqlite.py:462-489` |
| No schema version counter | No `PRAGMA user_version` is set; the live value is 0. `SUMMARY_SCHEMA_VERSION = 2` at `backend/src/engrix/memory/compact_summary.py:61` versions the summary payload only |
| Semantic store needs a container in production | `knowledge.py:281` uses an `AsyncQdrantClient` URL when `config.qdrant.url` is set; local mode is fallback |

The `_cursor()` sites in the storage layer hold the same lock, so a raw `SELECT` here means a direct call from a module outside `storage/`, not an unlocked access.

## Runtime limits

| Limit | Evidence |
| --- | --- |
| The model is never swapped automatically | `agent/models.py:316-320`; cross-provider content-filter fallback was removed |
| A missing API key is a FATAL stop | `agent/loop.py:589-610` returns `StopReason.API_KEY_MISSING` classified as FATAL |
| No auth layer | `config.py:504-509`; approval and WebSocket endpoints execute irreversible actions |
| Tool batches capped at 32 | `_BATCH_EXEC_CAP = 32` at `agent/loop.py:187` |

## Claims the code does not implement

| Claim | What the code does |
| --- | --- |
| Three evidence markers distinguish unverified, unchecked, and mismatched child reports | Only `MARKER_NO_EVIDENCE` is assigned, at `evidence.py:431`, `report_form.py:86`, and `runner.py:969`; the other two have zero assignment sites |
| A wall-clock budget wraps the run up early | `TIME_CAP` appears zero times in `agent/loop.py`; emitters are in `subagent/watchdog.py:39,116,157`, `subagent/report_form.py:423`, `agent/stop_reasons.py:69`, and `subagent/contracts.py:71,125` |
| Read-only divisions cannot write | `publish_artifact` and `deliver_file` are always-on tools and absent from `WRITE_TOOL_NAMES` at `tools/divisions.py:292`, so a read-only child can still publish and deliver files |

The division fence is the security model for parallel children. It is enforced by tool class, not by path: a `coding` child writes anywhere inside the two-drive whitelist.

## Detail conventions

Raw lines are `splitlines()` counts over matching source files; non-blank lines are those with content after trimming. The silent-`except` count uses a five-line window: an error logged ten lines later counts as silent, while a `logger.debug` satisfies the check.

## What is measured

| Claim | Measured | How |
| --- | --- | --- |
| Tool and category counts | Yes | Live registry via the docs gate |
| Line counts, module sizes, function spans | Yes | AST walk over the source tree |
| Subagent evidence counters | Yes | SQL over the evidence table, per run |
| Test suite status | On demand | A full run takes 879 seconds; nothing schedules it |
| Tool correctness | Partly | `tests/test_tool_battery.py` exercises tools that need no external account |
| Task success rate | No | No held-out task set exists, so there is no denominator |
| Tool selection accuracy | No | The router logs choices and nothing scores them |
| Recovery after a failed tool call | No | Failures are counted, not classified |

## See also

- [System shape](../../explanation/en/system-shape.md)
- [ADR-0003: explicit tool registry](../../decisions/en/ADR-0003-explicit-tool-registry.md)
- [Interfaces: ports, routes, and surfaces](interfaces.md)
- [Tool system: 557 tools behind 27 drawers](tool-system.md)
- [Roadmap: what ships and what is planned](roadmap.md)
