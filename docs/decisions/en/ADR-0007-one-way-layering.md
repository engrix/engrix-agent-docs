# ADR-0007 — One-Way Layering

**Status:** Accepted
**Date:** 2026-10-16
**Decided by:** engrix

## Context

A grown codebase drifts into cycles. UI code imports storage, storage imports the agent loop, and eventually everything imports everything. Each feature then costs more than the last, and changes break unrelated paths without an obvious cause.

The trigger was a structural reorganization. The questions were where files belong and which parts of the resulting direction could be enforced by a gate.

## Options considered

### Option A — Package by feature without a declared direction

- plus: each feature keeps its own files together
- plus: no import churn during early growth
- minus: cycles appear as soon as features share infrastructure
- minus: no single place decides where a fix belongs

### Option B — Declared one-way dependency chain

- plus: one correct layer for each logical change
- plus: named gates catch the violations that have already happened
- minus: a large migration to move existing files
- minus: most of the direction stays a review rule, not a failing build

## Decision

The engine declares this dependency order: `config → paths → storage → memory → knowledge → formatting → curation → routing → personality → tools → ml → agent → subagent → publication → evaluation → transport → app → bootstrap → main`. Higher layers may import lower ones, never the reverse.

The shipped gates are narrow:

- `scripts/route_module_check.py:39` forbids a route module from importing `engrix.main`.
- `scripts/module_binding_check.py` fails when a module-level name is used but never bound. It exists because an import once landed inside a docstring and every gate passed while the chat path raised `NameError`.

The general import direction is **not** machine-checked. A one-off audit during the migration found two back-edges, both router modules importing from the agent loop. They were dissolved by moving the routers down a layer. A new back-edge would be caught in review, not by a failing build.

The storage boundary is often misstated. Agent modules import the legacy facade `engrix.storage.db`, including `agent/loop.py:14`, `agent/models.py:14`, `agent/tokens.py:14`, `agent/streaming.py:16`, `agent/tool_exec.py:15`, `agent/guardrails.py:14`, `agent/_loop_helpers.py:20`, and `agent/preflight.py:178,258`. No module under `agent/` or `app/` imports `engrix.storage.sqlite` directly. The `memory/` layer does: it imports `_cursor` straight from `engrix.storage.sqlite`, so the rule the facade announces is not yet true of the layer the facade points at. The actual rule is: never import `engrix.storage.sqlite` directly; new code must import `engrix.memory.*`; the facade is scheduled for removal (`storage/db.py:1-3`).

## Consequences

### Better

- Every change has one correct layer to land in.
- The two failure classes that already bit the codebase are now gates rather than habits.
- The facade keeps old callers working while new code moves to `engrix.memory.*`.

### Worse

- Most of the declared direction relies on review, not on a failing build.
- The facade is debt. It allows new code to keep importing the old shape until the cleanup wave removes it.
- The migration was a sequence of move-verify-commit steps, each checked against the live registry.

## See also

- [ADR-0005 — Two Storage Engines, Each for What It's Good At](ADR-0005-dual-storage.md)
- [ADR-0003 — An Explicit, Verified Tool Registry](ADR-0003-explicit-tool-registry.md)
