# The Flow of One Turn

This page follows one message through the modules that handle it, from the WebSocket route to the frontend render. Every arrow names a real file and function.

## The whole path

```mermaid
flowchart TD
    U["owner types a message"] --> WS["transport/routes/realtime.py<br/>websocket_endpoint()"]
    WS --> HUB["transport/ws_hub.py<br/>replay() + register connection"]
    WS --> TASK["asyncio.create_task(<br/>run_chat_turn(session_id, content))"]
    TASK --> CONV["app/conversation.py<br/>run_chat_turn()"]
    CONV --> HIST["memory/history.py<br/>get_model_history(session_id)"]
    CONV --> LOOP["agent/loop.py<br/>run_agent()"]
    LOOP --> PROMPT["personality/main_prompt.py<br/>build_system_prompt()"]
    LOOP --> TOK["agent/tokens.py<br/>budget + trimming"]
    LOOP --> STREAM["agent/streaming.py<br/>provider stream"]
    STREAM --> EXEC["agent/tool_exec.py<br/>tool dispatch"]
    EXEC --> REG["tools/registry.py<br/>the live registry"]
    EXEC --> MEM["memory/<br/>facts, task position, verification"]
    EXEC --> STREAM
    STREAM --> EMIT["transport/ws_hub.py<br/>make_emitter() → send()"]
    EMIT --> UI["frontend renders the stream"]
```

## Step by step

1. The socket opens once. `transport/routes/realtime.py` exposes a single WebSocket route, `websocket_endpoint()`. On connect it calls `ws_hub.replay()`, which replays the buffer of what already streamed so a reconnecting browser does not lose the middle of an answer. It then registers the socket under the session id.

2. A turn runs as a task, not inside the request handler. Incoming content becomes `asyncio.create_task(run_chat_turn(session_id, content))`. The socket stays free to receive stop signals and approval clicks while the turn runs. `ws_hub._tasks[session_id]` holds the task handle, so a second message cannot start a parallel turn in the same room.

3. `app/conversation.py` decides what kind of turn this is. `run_chat_turn()` loads history through `db.get_model_history(session_id)`, handles attachments and pending files, and calls `run_agent()`. A document upload takes the sibling path `run_document_turn()`, which uses the same loop with a different entry context.

4. `agent/loop.py` runs the iteration loop. `run_agent()` assembles the prompt, calls the provider, streams tokens, executes the tools the model asked for, and feeds the results back, up to `AGENT_MAX_ITERATIONS`. It stays one function because the loop's state transitions are what the tests exercise. An earlier attempt to split it across files made the failure modes harder to follow.

5. The prompt is assembled, never concatenated. `personality/main_prompt.py::build_system_prompt()` builds the base rules and attaches tool manuals only for the categories that are currently open. `agent/tokens.py` then applies the budget: a soft cap (`_CONTEXT_TOKEN_SOFT_CAP`, 128000 tokens) when the model's window is unknown, otherwise the model's own context length, capped by `_CONTEXT_TOKEN_HARD_MAX` (1,500,000 tokens).

6. Streaming is separate from deciding. `agent/streaming.py` owns the provider differences: retry races, connect-fail cooldowns, payload-size-aware timeouts, and reasoning-trace pruning. `_compute_current_tools_and_prompt()` decides which tools the model may see on this iteration, given the open drawers.

7. Tool execution is where memory gets written. `agent/tool_exec.py` dispatches the call, records the entry in history, and writes the state that later turns depend on. `memory/verification.py` records what was verified, `memory/task_position.py` records decisions and the active question, and `memory/fact.py` extracts facts mechanically.

8. Everything the model says reaches the UI through one emitter. `ws_hub.make_emitter()` produces the per-session sender, and `send()` fans out to every socket registered for that session. A turn started in the desktop window and a browser tab watching the same session therefore show identical text.

## Where a turn can fail, and what catches it

| Failure | What happens |
|---|---|
| Provider stream dies mid-answer | `streaming.py` retries under a cooldown; the hub's replay buffer keeps the partial text so the UI does not go blank |
| The provider answers with a refusal mid-stream | A successful stream whose final text is a refusal routes through the content-filter ladder (`agent/content_filter_policy.py`, `agent/cf_paraphrase.py`). The refusal is detected in `loop.py`, a bounded paraphrase retry of at most 4 attempts per iteration re-asks the model, and a non-refusal answer replaces the refusal |
| The model loops on the same tool | The iteration cap ends the turn; the partial answer is finalized by `_finalize_answer_text()` rather than discarded |
| A tool raises | The error is captured into the tool result and fed back to the model, which can correct course on the next iteration |
| The owner sends a second message mid-turn | `ws_hub._tasks` already holds a running task for that session, so the second one is refused instead of racing |
| Context grows past the budget | `tokens.py` trims mechanically; long tool outputs are compacted at read time by `memory/history.py` and never rewritten in the database |

## Why this page exists

Every arrow above names a function that exists in the engine, and `scripts/verify_docs_claims.py` asserts that each named module still resolves on disk. If a module is renamed or moved, this page fails the gate rather than describing a system that no longer exists.

Next: [Layered Memory](memory.md).
