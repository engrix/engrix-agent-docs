# ADR-0006 — Compression That Keeps the Core

**Status:** Accepted
**Date:** 2026-10-16
**Decided by:** engrix

## Context

The original requirement was blunt: an assistant that can do anything, run anywhere, and never lose context.

Chat history alone fails at this. It either grows until the model loses the beginning in the middle, or it gets cut and the agent forgets its own task. Forgetting takes several forms: facts, the current step, what was already verified, past sessions, and sibling conversations.

The context the model sees has to shrink as a task deepens, while the core of the task stays in front of the model.

## Options considered

### Option A — Delete old history to fit the window

- plus: simple and bounded
- plus: no second view to maintain
- minus: tool outcomes and task answers disappear together
- minus: the agent loses state it needs to continue

### Option B — Compact at read time and keep the core

- plus: database history stays intact
- plus: recent work keeps full fidelity while older work becomes state summaries
- minus: two fidelities of the same session exist
- minus: caps and budgets need calibration and can fail silently

## Decision

Compaction happens when history is read for the model, not when messages are written. The raw `tool_calls` rows in the database are untouched (`backend/src/engrix/memory/history.py:88-92`). The last five tool-bearing turns stay at full fidelity (`:93`). Older turns become one-line summaries capped at 220 characters (`:95`). A hard cap of 40 tool blocks prevents a room with hundreds of turns from producing an unbounded prompt (`:80`).

Selection is budget-based, not a fixed row count. The history budget is 50% of the model window with an 80,000-token default (`:129-136`), and the oldest task is dropped first (`:108`). `config.py:431` sets `max_messages` to 20 by default.

Layer 4 is the claims store (`backend/src/engrix/storage/sqlite.py:462-489`). It is the single source of truth for long-term memory per room. A claim has model-authored `claim_text` plus a grounding `quote` that must be a verbatim substring of its source. The older regex `session_facts` harvest stopped being written after PR-2 (`:468-469`). The claims and `task_summaries.segments_json` are persisted, not held only in the compacted view.

## Consequences

### Better

- An agent in hour four still carries its task skeleton in front of it every turn.
- The full record remains in the database, so the UI can show what the model cannot see.
- A claim without a grounding quote fails the store's rule, which suppresses ungrounded long-term memory.

### Worse

- Two views of one session exist: the full record and the compacted model view. Both are truthful at different fidelities.
- Debugging what the model saw means reading the compacted prompt, not only the database. Persistent claims partly close that gap, but tool compaction is still a view-layer behavior.
- Budget constants need recalibration when model windows change; the 80,000-token value came from a measured payload, not a universal rule.
- The claims store accepts model-authored text, so grounding quality depends on the quote gate, not on mechanical extraction.

## See also

- [ADR-0005 — Two Storage Engines, Each for What It's Good At](ADR-0005-dual-storage.md)
- [ADR-0017 — The Gate Decides the Numbers](ADR-0017-the-gate-decides-the-numbers.md)
