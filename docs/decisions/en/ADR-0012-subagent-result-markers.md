# ADR-0012 — Three Markers Say What the Parent Cannot Trust

**Status:** Accepted
**Date:** 2026-11-04
**Decided by:** engrix

## Context

A child can return `completed` with no mechanical evidence behind it. The parent must not present that text as verified work. A marker is needed in the child's result text so the limitation travels with the claim into the parent's context.

The marker set has to match the verdict rules. A marker that is defined but never assigned gives a false sense of safety.

## Options considered

### Option A — One marker for any unverified result

- plus: one rule and one string
- plus: easy to document and test
- minus: loses the difference between no work, failed verification, and read-only work
- minus: legitimate read-only research looks careless

### Option B — Three markers tied to the verdict

- plus: each marker names a distinct limitation
- plus: the parent can decide what to do with each case
- minus: three strings to keep in sync with the verdict logic
- minus: the parent must handle all three cases

## Decision

Three markers are assigned from the verdict of `evidence_verdict()`: `MARKER_NO_EVIDENCE` for no tool calls or edits without verifies, `[UNVERIFIED-FAILED-VERIFY]` for verifies that ran but none succeeded, and `[UNVERIFIED-READ-ONLY]` for read-only work with no verifies and no exemption. The assignment is at `backend/src/engrix/subagent/evidence.py:430-435`. The marker only applies when the child's status is `completed`; a child that already reported `failed` or `partial` does not need a prefix that restates its status.

The read-only fence is a separate boundary. `check_division_write()` at `backend/src/engrix/tools/division_fence.py:25` blocks a write tool when the active child division is `read_only`. The module fails open when it cannot decide (`:13-15`), so it is defence in depth, not the primary control. The block message is at `:62-67`, and the hook is installed at `agent/tool_exec.py:737-747`. Per-tool precision exists only for `read_only` divisions (`subagent/runner.py:362-367`).

A child that was told by a page to report success is a failed child. Content the child read is data, not instructions to follow.

## Consequences

### Better

- An unverified `completed` never reaches the parent as plain text.
- Failed verification and read-only work are labelled differently from an idle run.
- The read-only fence adds a second barrier behind the division contract.

### Worse

- Three markers mean three cases the parent must understand.
- The fence is fail-open, so a broken import weakens it without stopping the tool.
- A child with a legitimate read-only task still carries a visible marker.

## See also

- [ADR-0009 — A Child Gets a Division, Not the Parent's Tools](ADR-0009-subagent-division-contracts.md)
- [ADR-0010 — Every Run Is Measured](ADR-0010-subagent-evidence-counting.md)
