# Layered memory: facts, claims, and compaction

This page answers one question: how does an agent keep the task in view when a session runs longer than the context window? The answer is several stores with different jobs, and compaction that happens at read time.

## Context

Naive chat history fails in two ways. It grows until the model loses the beginning of the task, or it gets truncated and the agent forgets what it is doing. Neither is acceptable for a session that runs for hours.

The project started with a question about context: how does an agent keep it inside one long task and across tasks. Memory is a domain layer (`memory/`) with separate stores, and each store handles one kind of forgetting.

| Store | Role |
|---|---|
| **Claims (Layer 4)** | The single source of truth for long-term memory per room. Model-authored `claim_text` with a grounding `quote` that must be a verbatim substring of the source |
| **Facts (Layer 1)** | The older regex harvest table. It is still readable for old rooms, but stopped being written in PR-2 when the claims store landed |
| **History** | Message history with tool-block sanitization and compaction built in. Long tool outputs are compressed, not the meaning |
| **Task position** | A `TASK_CONTEXT` block injected at every model turn: which task is active, which step it is on, what was decided |
| **Task summaries** | Per-task grade and summary, with the retained view in `task_summaries.segments_json` |
| **Verification state** | What was actually verified this task, and whether the evidence is still fresh, so a claim cannot silently outlive the check behind it |
| **Episode index** | Cross-session digests formatted for the prompt. Past experience is available on demand, never dumped by default |
| **Cross-room topics** | Pointers only. The index lists what other conversations covered; content is retrieved on demand from the vector store |

The stores feed one turn as follows:

```mermaid
flowchart TD
    TURN["model turn starts"]
    TASK["task_position<br/>TASK_CONTEXT block — always injected"]
    HIST["history<br/>compacted messages, tool noise stripped"]
    EP["episode index<br/>past sessions, on demand"]
    TURN --> TASK
    TURN --> HIST
    HIST -->|too deep?| COMP["compaction — compress outputs, keep the skeleton"]
    COMP --> HIST
    EP -.->|"only when relevant"| TURN
    TASK --> PROMPT["assembled prompt"]
    HIST --> PROMPT
    PROMPT --> OUT["model answers"]
    OUT -->|facts worth keeping| CLAIM["claims store (model-written, grounded)"]
    OUT -->|task closes| SUM["task summary + grade"]
    OUT -->|tool ran| VER["verification state"]
    VER -.->|"stale?"| TASK
    SUM -.->|"next session"| EP
```

The chat gets deeper and compresses more, while the task skeleton stays in the prompt. An agent in hour four of a session still receives the active task, the current step, and the decisions so far on every turn.

### Compaction is read-time

The database keeps the full tool output. `memory/history.py` applies caps when it reads history for the model, and the stored record is never rewritten to the compressed form. The UI can still show the full output the agent received while the model sees a pointer-style summary. Both views describe the same session.

The bounds are explicit. The last 5 tool-bearing turns stay fully intact. The compacted summary is capped at 220 characters. The hard cap is 40 tool blocks. Older tasks are dropped before newer ones. The token budget is 50% of the window with an 80,000-token default, and `max_messages` defaults to 20.

### What the agent sees each turn

The injected context is inspectable. Each model turn receives a structured task-context block with the active task, current step, and decisions so far, plus the compacted message history. The task-context block is re-injected every iteration, so the active task never falls out of the window. On demand the agent also receives digests of past sessions and pointers to what other rooms covered. Because the assembly is explicit, anything in it can be audited against what was injected.

### Verification state and ranking

Most memory designs store what was said. This one also stores what was checked, because an agent that remembers a conclusion but not the evidence behind it will repeat a stale conclusion. `memory/verification.py` classifies tool calls by whether they verify something, records the event, and reports whether a task's verification is still fresh. A plan closed without verification is labelled as such instead of being presented as tested.

Retrieval returns candidates and does not decide what the model sees. A rerank layer reorders chunks by query relevance through `https://api.jina.ai/v1/rerank`, with configurable candidate and keep counts and calibrated thresholds that separate a confident hit, a weak hit, and a miss. Weak hits are labelled as weak rather than presented as solid answers. A small online-learning layer (`ml/`) keeps per-session preference baselines and route selection; it closes information gaps rather than making the agent smarter.

## Options considered

Two ways to bound the context were possible:

- Truncate history at write time and store only the compressed form. This was rejected because it destroys the full tool output and leaves no way to audit what the model actually saw.
- Keep the full record in the database and compact at read time. This is the current design. The stored row is never rewritten; reading history applies the caps.

## Tradeoffs

Read-time compaction keeps the original evidence intact. The cost is that every read applies the caps again, and the limit is on block count rather than a fixed number of turns. The database becomes the audit surface: debugging what the model saw means reading rows, not trusting the compacted view.

### Schema and migrations

Schema evolution is idempotent, not versioned by a counter. `PRAGMA user_version` is not used and its live value is 0. `_migrate_schema()` checks `PRAGMA table_info` and adds missing columns in place with idempotent `ALTER` work. The constant `SUMMARY_SCHEMA_VERSION` is 2, and it versions only the compact-summary payload, not the database schema.

### Concurrency and the vector store

The infrastructure layer (`storage/`) holds a single SQLite connection in WAL mode with foreign keys, a busy timeout, and a guarded write-lock cursor. One lock serialises every `_cursor()` call in the process, reads included. The WAL checkpoint takes the same lock. WAL helps other processes and connections; it does not let threads inside one engine read while a write is held.

Single-writer is a deployment convention, not a code rule. The engine sanctions two instances when the semantic store runs in server mode through `QDRANT_URL`. Parallel instances share a server-mode Qdrant and never the same SQLite file.

### Data on disk

`memory_claims` holds the claims and their grounding quotes. `task_summaries.segments_json` holds the retained view of the task summary. `_SCHEMA` defines 18 user tables; the live database has 23. The live database is `data/db/conversation_history.sqlite3` inside the engine checkout. A 62 MB `conversation_history.sqlite3` at the engine root is a quarantined legacy copy awaiting owner approval; it is not the live store.

A third, non-persistent store exists and is not storage: `state.py` holds request state in memory with an eviction loop. It resets when the process restarts.

## History

Layer 4 was added on 2026-12-01 as the single source of truth for long-term memory per room. One claim is one row with a deterministic id, a salience, a confidence derived from that salience, and an explicit supersede chain. The older `session_facts` regex harvest stopped being written at that point; its table remains readable for old rooms.

## See also

- [Turn flow](turn-flow.md) — where the compacted history enters the prompt
- [System shape](system-shape.md) — the store in the single process
- [Epistemic limits](epistemic-limits.md) — what claims can still get wrong
- [Known limitations](../../reference/en/known-limitations.md) — the measured cost of the current design
