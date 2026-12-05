# ADR-0010 — Every Run Is Measured

**Status:** Accepted
**Date:** 2026-11-04
**Decided by:** engrix

## Context

A child's summary is model output and cannot serve as its own proof. The parent needs a mechanical account of what the run actually did. Without one, a claim of completion is indistinguishable from a description of completion.

Counters also have to be derived from recorded events, not from fields the child writes. Otherwise the measurement can be forged by the same text it is meant to check.

## Options considered

### Option A — Trust the child's summary fields

- plus: no measurement code and no extra storage
- plus: less ceremony per child
- minus: a claim can declare its own evidence
- minus: the parent cannot compare children fairly

### Option B — Aggregate run events into counters and derive a verdict

- plus: counts come from recorded tool events
- plus: the verdict has four explicit values with fixed rules
- minus: event classification must be kept correct
- minus: a run with no evidence is reported as such, which reads as a failure to some callers

## Decision

`aggregate_run_evidence()` at `backend/src/engrix/subagent/evidence.py:43` reads verification events for a child session and run token. The SQL counters at `:75-83` sum tool calls, verify calls, successful verifies, errors, edits, and the last iteration index. A database error yields zeros, which is the safe side.

`evidence_verdict()` at `:150-190` returns one of four values: `ok`, `no_evidence`, `unverified_readonly`, and `unverified_failed_verify`. The rules are ordered: zero tool calls or edits without verifies give `no_evidence`; verifies that all fail give `unverified_failed_verify`; read-only work without verifies gives `unverified_readonly` unless the caller grants an exemption; anything else is `ok`.

The counters feed the result markers described in [ADR-0012 — Three Markers Say What the Parent Cannot Trust](ADR-0012-subagent-result-markers.md). Per-run evidence files are capped at 1,000,000 characters (`subagent/evidence_store.py:49`), so a run cannot flood the parent with raw content.

## Consequences

### Better

- The parent sees what happened, not what the child says happened.
- Twenty children can be compared on the same numbers.
- Read-only research gets an explicit label instead of a silent pass.

### Worse

- A child that genuinely did nothing is marked `no_evidence`, and the label is accurate.
- Event classification determines the verdict, so a new tool event type can be counted incorrectly until the classifier is updated.
- The evidence counters add code and a storage read to every child handback.

## See also

- [ADR-0011 — The Child Returns a Fixed Report Shape](ADR-0011-subagent-report-shape.md)
- [ADR-0012 — Three Markers Say What the Parent Cannot Trust](ADR-0012-subagent-result-markers.md)
