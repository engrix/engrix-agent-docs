# Layered Memory

This page covers the memory stores, how they feed one turn of the loop, and the storage layer underneath them.

Naive chat history fails in two ways. It grows until the model loses the beginning of the task, or it gets truncated and the agent forgets what it is doing. Neither is acceptable for a session that runs for hours.

## The origin problem

The project started with a question about context: how does an agent keep it inside one long task and across tasks. Memory is a domain layer (`memory/`) with separate stores, and each store handles one kind of forgetting.

| Store | Role |
|---|---|
| **Facts (Layer 1)** | Persistently extracted session facts. Mechanical extraction only, never model-written, with a stopword filter against confabulated entries |
| **History** | Message history with tool-block sanitization and compaction built in. Long tool outputs are compressed, not the meaning |
| **Task position** | A `TASK_CONTEXT` block injected at every model turn: which task is active, which step it is on, what was decided |
| **Task summaries** | Per-task grade and summary. A room's history grows smaller, not bigger, as work progresses |
| **Verification state** | What was actually verified this task, and whether the evidence is still fresh, so a claim cannot silently outlive the check behind it |
| **Episode index** | Cross-session digests formatted for the prompt. Past experience is available on demand, never dumped by default |
| **Cross-room topics** | Pointers only. The index lists what other conversations covered; content is retrieved on demand from the vector store |

The stores feed one turn of the loop as follows:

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
    OUT -->|facts worth keeping| FACT["facts store (mechanical extraction only)"]
    OUT -->|task closes| SUM["task summary + grade"]
    OUT -->|tool ran| VER["verification state"]
    VER -.->|"stale?"| TASK
    SUM -.->|"next session"| EP
```

The chat gets deeper and compresses more, while the task skeleton stays in the prompt. An agent in hour four of a session still receives the active task, the current step, and the decisions so far on every turn.

## Compaction is read-time, not destructive

The database keeps the full tool output. `memory/history.py` applies caps when it reads history for the model, and the stored record is never rewritten to the compressed form. The UI can still show the full output the agent received while the model sees a pointer-style summary. Both views describe the same session.

The window is bounded on purpose: a hard cap on how many tool-bearing turns stay fully intact, plus a message limit from `config.conversation.max_messages`. Older turns collapse to their skeleton rather than disappearing.

## Verification state, not just memory

Most memory designs store what was said. This one also stores what was checked, because an agent that remembers a conclusion but not the evidence behind it will repeat a stale conclusion. `memory/verification.py` classifies tool calls by whether they verify something, records the event, and reports whether a task's verification is still fresh. A plan closed without verification is labelled as such instead of being presented as tested.

## Ranking and relevance

Retrieval returns candidates. It does not decide what the model sees. A rerank layer reorders retrieved chunks by query relevance, with configurable candidate and keep counts and calibrated score thresholds that separate a confident hit, a weak hit, and a miss. Weak hits are labelled as weak rather than presented as solid answers, so the agent knows when its evidence is thin.

A small online-learning layer (`ml/`) keeps the models that hold learnable state: per-session preference baselines and route selection. It stays small on purpose. Its goal is to close information gaps, not to make the agent smarter.

## What the agent sees each turn

The injected context is inspectable. Each model turn receives a structured task-context block with the active task, current step, and decisions so far, plus the compacted message history. On demand it also receives digests of past sessions and pointers to what other rooms covered. Because the assembly is explicit, anything in it can be audited. The agent can quote the exact blocks it received, and a reader can check each claim against what was injected.

## Storage underneath

The infrastructure layer (`storage/`) holds a single SQLite connection in WAL mode with foreign keys, a busy timeout, a guarded write-lock cursor, schema versioning, and migrations. Domain code never touches raw SQL wiring.

Concurrency is handled by staying single-writer. WAL lets readers proceed while one write lock is held, and the deployment rule is one engine process per database. Parallel instances share a server-mode Qdrant and never the same SQLite file. Semantic recall runs on that separate vector store, embedded for a single instance or in server mode for parallel instances.

Next: [Sub-agents](subagents.md).
