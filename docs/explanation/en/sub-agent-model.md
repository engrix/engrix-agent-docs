# Sub-agent model: divisions, evidence, and reports

This page answers one question: how does the parent know whether a child run actually did what it claims? The answer is mechanical evidence, a fixed report shape, and a fence that does not trust the child's prompt.

## Context

A parallel worker that reports success without evidence is worse than no worker at all. It turns "I did not check" into "it is checked", which is the failure a verification-driven agent exists to prevent. The subsystem is built around that constraint.

`subagent/` holds the whole lifecycle across these modules:

| Module | Owns |
|---|---|
| `contracts.py` | The 13 division contracts. Each declares core tools, backup tools, and whether it is read-only |
| `runner.py` | Spawn admission, per-task slot and RAM checks, child execution, stop paths |
| `evidence.py` | Mechanical evidence counting, verdicts, secret redaction, injection filtering |
| `report_form.py` | The fixed-shape report a child must return |
| `artifacts.py` | Where a child's output lands on disk, outside the disposable sandbox |
| `resume_context.py` | Handing a finished child's context back for a follow-up run |
| `watchdog.py` | Deadline enforcement |
| `worktree.py` | Git worktree isolation for concurrent coding children. The module is built and not yet wired into the spawn path |

## Options considered

Two ways to decide a child's verdict were possible:

- Trust the child's own prose and let the parent read it. This was rejected because a confident child and a verified child write the same kind of paragraph.
- Count what the run actually did and label the report from those counters. This is the current design. Tool calls, verification calls, edits, and iterations come from the mechanical record, not from the child.

## Tradeoffs

Counting is honest but coarse. A child that verified the wrong thing still gets a verification count, so the label means "checked something", not "checked correctly". The parent reads a structured handback plus the evidence stats, which lets it compare twenty children without re-reading twenty essays.

### Divisions: the pool is the contract

A child does not inherit the parent's tools. It receives a division, one of thirteen keys, and the division declares which categories the child may reach:

| Division | Shape |
|---|---|
| `coding` | filesystem, git, and test runner, plus LSP and terminal as backup |
| `analysis` | read-only: LSP, code search, debugger, read |
| `qc` | read-only: tests, diagnostics, diffs, read |
| `research` | web search, extraction, crawl, knowledge base, past sessions |
| `browser` | navigation, text, click and fill, screenshots, devtools |
| `documents` | PDF, DOCX, and XLSX read, create, edit |
| `data` | SQL, CSV/XLSX/PDF export, Python kernel |
| `ops` | VPS shell, systemd, server status, background processes |
| `devices` | ADB control, desktop input and capture |
| `github` | repo read, search, tree, history, PRs, issues, branches, gists |
| `email` | Gmail and IMAP read, send, draft, label |
| `telegram` | bot posting plus personal-account access |
| `design` | HTML and SVG render, image operations, charts, mockups |

The child pool is a reverse lookup of the division's categories, not a mirror of the parent. `SECURITY_MAIN_ONLY` is never given to children; those destructive tools stay with the main agent.

The host fence sits at category granularity. A child can see non-pool tools that share a category with its pool. Per-tool precision exists only for `read_only` divisions through `division_fence.py`, installed in `agent/tool_exec.py` before dispatch. That hook is fail-open by design: an import failure or an empty division lets the tool run, because the primary fence is the division contract and its prompt. For ordinary divisions, the prompt instruction is the focus.

### Evidence, not self-report

Every child run is measured. `evidence.py` aggregates what the run did: how many tool calls, how many were verification-type calls, how many succeeded, how many edits landed, how many iterations. `evidence_verdict()` turns those counts into a label.

A child that claims success while its evidence counters are zero is reported as unverified, whatever its prose says. Three markers carry that result into the parent's context:

- `MARKER_NO_EVIDENCE` — completed with zero verification evidence
- `[UNVERIFIED-FAILED-VERIFY] ` — completed but the verify step failed
- `[UNVERIFIED-READ-ONLY] ` — a read-only run with no verification at all

Summaries are filtered before they reach the parent. `redact_secrets()` strips credential-shaped strings, and `_is_injection_line()` drops lines that look like instructions injected by a page the child read. A child told by a website to report success is a failed child, and the pipeline reports it that way.

### The report contract

The parent receives a fixed shape rather than free-form prose. The brief says to fill seven labelled lines in this order:

```
status: completed | partial | failed | needs_decision
claim: what you did, several short lines
evidence: commands, exit codes, changed paths, measured numbers
problems: errors, what is still broken, what is unsure
assumptions: decisions made alone because the brief was silent
unchecked: what you did NOT verify, and why
confidence: certain | probable | unverified | cannot_determine
```

The answer must be Technical English under 8,000 characters. The host caps the summary at 32,768 characters with a 400-character tail reserve. A per-run evidence file is capped at 1,000,000 characters; going over is rejected with a marker rather than silently truncated.

### Lifecycle and limits

Spawning is admission-controlled:

- The global ceiling `SUBAGENT_MAX_CONCURRENT` defaults to 50. It is a ceiling, not a promise. The owner set this value on 2026-11-02 after a load test.
- A RAM headroom guard is evaluated per task inside the loop. Evaluating it once per call would let the first batch through and let a fifty-task batch exhaust the machine. One child is always admitted to avoid deadlock.
- Tasks beyond either limit are rejected with a reason, never silently queued.
- The watchdog enforces the deadline. Four caps share the same 7200-second value: `TOTAL_TIME_CAP_S` (7200), `WRAP_UP_WARNING_S`, `BARRIER_CLAMP_MAX_S`, and `IDLE_TIMEOUT_S`. The owner moved this from 50 minutes on 2026-12-02 because the earlier cap cut work short. There is no early wrap-up nudge. The watchdog default is also 7200 seconds.
- Children that overrun are stopped, and their partial artifacts stay inspectable.
- `resume_context.py` continues a finished child on the same session, with the old run row preserved as an audit trail rather than overwritten.

## History

The evidence model replaced an earlier design where a child's own summary was taken at face value. The division contracts were then added so that a child's tool reach is declared explicitly rather than inherited. The time caps were raised from 50 minutes to two hours after the owner recorded that the shorter cap was cutting legitimate work.

## See also

- [Layered memory](layered-memory.md) — the verification state behind the counters
- [System shape](system-shape.md) — the process children run in
- [Explicit tool registry](../../decisions/en/ADR-0003-explicit-tool-registry.md) — why reach is declared
- [Tool system](../../reference/en/tool-system.md) — categories and always-on tools
