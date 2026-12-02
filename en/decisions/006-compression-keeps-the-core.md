# ADR-006 — Compression That Keeps the Core (Memory Design)

**Status:** Accepted

This record covers what the agent keeps when a conversation grows past what a model can hold.

## Problem

The original requirement was blunt:

> *"An assistant that can do anything, run anywhere, and never lose context."*

Chat history alone fails at this. It either bloats until the model loses the beginning in the middle, or it gets cut and the agent forgets its own task. Forgetting also takes at least five forms: forgetting facts, forgetting the current step, forgetting what was already verified, forgetting past sessions, and forgetting what sibling conversations covered.

## Solution

The design treats never forgetting as a set of layered stores, each owning one kind of forgetting. All of them follow one principle: compress aggressively, but always keep the core.

| Kind of forgetting | Store |
|---|---|
| Facts stated in-session | Mechanical fact extraction (zero hallucination, stopword-filtered) |
| Where am I in the task | A task-position block injected at **every** model turn |
| What was already checked | Verification state, with freshness — a conclusion cannot outlive its evidence |
| What happened in past sessions | Episode index formatted on demand |
| What other conversations covered | Pointer-only topic index; content retrieved from the vector store when needed |

Long tool outputs in history are compacted at read time rather than deleted. The same layer that appends messages owns the caps applied when history is read for the model. The model's view stays coherent, while the database keeps the full record the UI can still show.

Inside one task room, the context the model sees shrinks over time as the chat deepens. The core of the task stays in front of the model.

The verification store is the part most memory designs skip. An agent that remembers a conclusion but not the evidence behind it will repeat a stale conclusion. So the record of what was checked is treated as memory too, carrying a staleness signal instead of a permanent tick.

## Consequences

- An agent in hour four still carries its task's skeleton in front of it every turn.
- Hallucinated memories are structurally suppressed. Facts enter only through mechanical extraction, never through the model summarizing itself freely.
- Cross-session experience compounds. New tasks start with more context because past task summaries are one retrieval away.
- The cost of read-time compaction is two views of the same session: the full record and the compacted model view. Both are truthful at different fidelities. It does mean that debugging what the model saw requires reading the compacted view, not the database.
