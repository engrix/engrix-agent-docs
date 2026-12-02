# Sub-agents

A parallel worker that reports success without evidence is worse than no worker at all. It converts "I did not check" into "it is checked", which is the exact failure a verification-driven agent exists to avoid. That is why this subsystem has the shape it does.

## What exists

Sub-agents are shipped, not a concept. `subagent/` holds the whole lifecycle, and the module list is the design:

| Module | Owns |
|---|---|
| `contracts.py` | The 13 division contracts. Each declares core tools, backup tools, and whether it is read-only |
| `runner.py` | Spawn admission, per-task slot and RAM checks, child execution, stop paths |
| `evidence.py` | Mechanical evidence counting, verdicts, secret redaction, injection filtering |
| `report_form.py` | The fixed-shape report a child must return |
| `artifacts.py` | Where a child's output lands on disk, outside the disposable sandbox |
| `resume_context.py` | Handing a finished child's context back for a follow-up run |
| `watchdog.py` | Deadline enforcement |
| `worktree.py` | Git worktree isolation for concurrent coding children (decision D30). The module is built and not yet wired into the spawn path |

## Divisions: the pool is the contract

A child does not inherit the parent's tools. It gets a division, one of thirteen keys, and the division declares which categories the child may reach:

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

Read-only divisions are fenced per tool, not just per category. A read-only child cannot write even when its division happens to contain a category with write tools in it. The fence is enforced at the host, not requested in the prompt, because a prompt-level fence is a suggestion.

## Evidence, not self-report

Every child run is measured. `evidence.py` aggregates what the run actually did: how many tool calls, how many of them were verification-type calls, how many succeeded, how many edits landed, how many iterations. `evidence_verdict()` turns that into a label.

The consequence is deliberate and blunt. A child that claims success while its evidence counters are zero is reported as unverified, no matter how confident its prose sounds. Two prefixes carry this into the parent's context: a run with tool calls but no verification evidence, and a read-only run with no verification at all.

Summaries are filtered before they reach the parent. `redact_secrets()` strips credential-shaped strings, and `_is_injection_line()` drops lines that look like instructions injected by a page the child read. A child that was told by a website to report success is a failed child, and the pipeline treats it that way.

## Lifecycle and limits

Spawning is admission-controlled, not fire-and-forget:

- A global concurrency ceiling (`SUBAGENT_MAX_CONCURRENT`, default 50) across all rooms.
- A RAM headroom guard evaluated per task inside the loop, not once per call. This detail matters: evaluating it once would turn the guard into "the first batch is always allowed", which is exactly the case where a fifty-task batch takes the machine down.
- Tasks beyond either limit are rejected with a reason, never silently queued.
- A watchdog enforces the deadline. Children that overrun are stopped and their partial artifacts stay inspectable.
- `resume_context.py` continues a finished child on the same session, with the old run row preserved as an audit trail rather than overwritten.

## What the parent gets back

A fixed report shape, not free-form prose. `report_form.py` defines the fields, and the parent reads a structured handback plus the mechanical evidence stats. This is what makes parallel delegation usable at all: the parent can compare twenty children without re-reading twenty essays, and it can tell the difference between a child that verified its claim and a child that wrote confidently.

Next: [Interfaces](interfaces.md).
