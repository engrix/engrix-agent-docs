# ADR-0013 — Admission Control Before the Machine Dies

**Status:** Accepted
**Date:** 2026-11-04
**Decided by:** engrix

## Context

A single spawn request can ask for dozens of children. If admission is checked once per call, the first batch passes unconditionally: every task in the batch is admitted while the running count stays stale. On a machine with little free RAM, that path takes the whole process down.

The parent needs a ceiling, a memory guard, and time caps, and each guard has to be evaluated at the point where a new child would start.

## Options considered

### Option A — Check limits once per request

- plus: one check and a simple code path
- plus: lower overhead for a large batch
- minus: the whole first batch bypasses the memory guard
- minus: children compete for RAM until the machine stalls

### Option B — Evaluate limits per task inside the spawn loop

- plus: each admitted child raises the running count before the next decision
- plus: rejected tasks are reported with a reason
- minus: one check per task
- minus: partial batches need a clear rejection record

## Decision

`SUBAGENT_MAX_CONCURRENT` defaults to 50 at `backend/src/engrix/subagent/runner.py:112`, an owner decision dated 2026-11-02. The ceiling is cross-room.

The RAM guard is evaluated per task inside the loop at `runner.py:1660-1676`, not once per call. A snapshot outside the loop would admit an entire batch while `active_now` stayed fixed. The first child is always allowed to avoid deadlock on a tight machine; later children are blocked when available memory falls below the configured floor. Rejections carry the reason `cap_exceeded` at `:1756`, and there is no hidden queue.

Time caps are declared in `subagent/contracts.py:71-78`. `TOTAL_TIME_CAP_S = 7_200` (two hours, an owner decision dated 2026-12-02, previously 50 minutes), `WRAP_UP_WARNING_S = 7_200`, `BARRIER_CLAMP_MAX_S = 7_200`, and `IDLE_TIMEOUT_S = 7_200`. The watchdog default is also 7200 seconds (`subagent/watchdog.py:44`).

## Consequences

### Better

- A fifty-task batch cannot bypass the memory guard by being admitted in one call.
- A rejected task is reported with a reason instead of queued without trace.
- One time value governs the contract, the barrier clamp, and the watchdog.

### Worse

- A large batch produces many explicit rejections when the machine is constrained.
- The first-child exception means a single child always starts, even under memory pressure.
- The two-hour cap is a long-lived process; bugs inside a child can hold resources for that whole window.

## See also

- [ADR-0009 — A Child Gets a Division, Not the Parent's Tools](ADR-0009-subagent-division-contracts.md)
- [ADR-0014 — An Empty Scan Is a Failure, Not a Pass](ADR-0014-empty-scan-is-a-failure.md)
