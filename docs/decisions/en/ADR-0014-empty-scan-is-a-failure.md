# ADR-0014 — An Empty Scan Is a Failure, Not a Pass

**Status:** Accepted
**Date:** 2026-11-04
**Decided by:** engrix

## Context

A gate that outputs only an exit code has an ambiguous success. `exit 0` can mean the scan found no violations, or that it scanned nothing at all.

Two gates in this repository reported success for months while scanning zero files. One had a duplicate quiet flag that suppressed the summary line its parser was reading. The other had a path pattern that never matched the layout the repository uses. Both failures looked identical to a pass.

## Options considered

### Option A — Treat zero findings as success

- plus: no extra state to track
- plus: no special case in the gate
- minus: a misconfigured scan passes forever
- minus: reviewers cannot tell coverage from luck

### Option B — Require evidence that the scan covered something

- plus: a gate that measures nothing fails loudly
- plus: the failure names the missing coverage
- minus: gates must record what they scanned
- minus: an intentionally empty input needs an explicit exempt path

## Decision

An empty scan is a failure. A gate must distinguish "no findings" from "nothing scanned" and fail on the second case. This rule applies to claim checks, parity checks, and any other gate whose result is a count.

The rule belongs with the registry contract in [ADR-0003 — An Explicit, Verified Tool Registry](ADR-0003-explicit-tool-registry.md), but it is recorded separately because it is one decision, not a side effect of registration. A green gate is only meaningful when its coverage is visible.

## Consequences

### Better

- The two historical silent passes cannot recur unnoticed.
- Reviewers can tell a real pass from a gate that never matched a file.
- The failure points at a configuration error, not at a code violation.

### Worse

- Every gate needs to record and report its scan count.
- An empty input set must be declared as an explicit case or the gate will fail for the wrong reason.
- Adding the check to existing gates is work that produces no visible feature.

## See also

- [ADR-0003 — An Explicit, Verified Tool Registry](ADR-0003-explicit-tool-registry.md)
- [ADR-0017 — The Gate Decides the Numbers](ADR-0017-the-gate-decides-the-numbers.md)
