# ADR-0009 — A Child Gets a Division, Not the Parent's Tools

**Status:** Accepted
**Date:** 2026-11-04
**Decided by:** engrix

## Context

Parallel workers raise throughput, but the parent cannot see what a child did. A child returns model output written after the fact, and that text carries no authority. A confident summary of work that never happened looks like a confident summary of real work unless something mechanical sits between them.

Trusting the text removes the check. Throughput gains nothing if the parent can no longer tell a finished task from a described one. The child's tool access needs the same treatment: inheriting the parent's full pool would let a child reach tools its division never needed.

## Options considered

### Option A — Children inherit the parent's tool pool

- plus: no contract to declare and no alias to resolve
- plus: a child never fails for lack of a tool
- minus: every child can reach sensitive tools
- minus: the parent's active drawers leak into unrelated work

### Option B — A named division contract defines the child's pool

- plus: tools are scoped to the kind of work
- plus: sensitive tools can be withheld by construction
- minus: every new division needs a declared contract
- minus: an unresolved alias must be rejected, not silently ignored

## Decision

A child receives a division, not a mirror of the parent's tools. `backend/src/engrix/subagent/contracts.py:145` defines `DIVISIONS` with 13 keys: coding, analysis, qc, research, browser, documents, data, ops, devices, github, email, telegram, design. The `Division` dataclass at `:131-140` declares `core_tools`, `backup_tools`, and `read_only`. `SECURITY_MAIN_ONLY` at `:296-301` is never given to a child, and `SPAWNABLE_DIVISIONS` at `:308` holds the allowed keys.

The child's pool is a reverse lookup of the division's categories at `subagent/runner.py:2245-2251`. The alias bridge in `tools/divisions.py:59-160` maps contract vocabulary to live registry names. `division_gate()` at `tools/divisions.py:263-281` rejects unresolved aliases rather than guessing.

Read-only enforcement has two layers. The contract marks a division read-only, and a per-tool fence in `tools/division_fence.py:25` checks writes before execution at `agent/tool_exec.py:737-747`. The fence fails open by design when it cannot decide (`:13-15`), and its block message is at `:62-67`. Per-tool precision exists only for `read_only` divisions (`subagent/runner.py:362-367`); ordinary divisions rely on category granularity.

## Consequences

### Better

- A child cannot reach a tool its division does not declare.
- Sensitive tools stay with the main agent by construction.
- An unresolved contract name fails at spawn instead of widening access.

### Worse

- New divisions and renamed tools require updates to the contract and the alias bridge.
- Category granularity still lets a child see non-pool tools in the same category, except in read-only divisions.
- The per-tool fence is fail-open, so it is defence in depth, not the primary barrier.

## See also

- [ADR-0012 — Three Markers Say What the Parent Cannot Trust](ADR-0012-subagent-result-markers.md)
- [ADR-0002 — A Drawer System for Hundreds of Tools](ADR-0002-drawer-tool-system.md)
