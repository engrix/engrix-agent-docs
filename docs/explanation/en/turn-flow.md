# Turn flow: what one iteration does

This page answers one question: what happens between a message arriving on the socket and the model seeing the next iteration? Every arrow names a real file and function.

## Context

One turn is one message and all the iterations it takes to answer it. The turn runs as a background task so the socket stays free to receive stop signals and approval clicks. The loop owns the state; the transport layer only moves bytes.

### The whole path

```mermaid
flowchart TD
    U["owner types a message"] --> WS["transport/routes/realtime.py<br/>websocket_endpoint()"]
    WS --> HUB["transport/ws_hub.py<br/>replay() + register connection"]
    WS --> TASK["asyncio.create_task(<br/>run_chat_turn(session_id, content))"]
    TASK --> CONV["app/conversation.py<br/>run_chat_turn()"]
    CONV --> HIST["memory/history.py<br/>get_model_history(session_id)"]
    CONV --> LOOP["agent/loop.py<br/>run_agent()"]
    LOOP --> PROMPT["personality/prompts/main_prompt.py<br/>build_system_prompt()"]
    LOOP --> TOK["agent/tokens.py<br/>budget + trimming"]
    LOOP --> STREAM["agent/streaming.py<br/>provider stream"]
    STREAM --> EXEC["agent/tool_exec.py<br/>tool dispatch"]
    EXEC --> REG["tools/registry.py<br/>the live registry"]
    EXEC --> MEM["memory/<br/>facts, task position, verification"]
    EXEC --> STREAM
    STREAM --> EMIT["transport/ws_hub.py<br/>make_emitter() → send()"]
    EMIT --> UI["frontend renders the stream"]
```

### The path, step by step

1. The socket opens once. `transport/routes/realtime.py` exposes a single WebSocket route, `websocket_endpoint()`. On connect it calls `ws_hub.replay()`, which replays the buffer of what already streamed so a reconnecting browser does not lose the middle of an answer. It then registers the socket under the session id.

2. A turn runs as a task, not inside the request handler. Incoming content becomes `asyncio.create_task(run_chat_turn(session_id, content))`. `ws_hub._tasks[session_id]` holds the task handle, so a second message cannot start a parallel turn in the same room.

3. `app/conversation.py` decides what kind of turn this is. `run_chat_turn()` loads history through `db.get_model_history(session_id)`, handles attachments and pending files, and calls `run_agent()`. A document upload takes the sibling path `run_document_turn()`, which uses the same loop with a different entry context.

4. `agent/loop.py` runs the iteration loop. The entry point is `run_agent()`, and the provider path is `_run_agent_openai()`. It assembles the prompt, calls the provider, streams tokens, executes the tools the model asked for, and feeds the results back. Iterations come from `AGENT_MAX_ITERATIONS`, which defaults to 300. The loop stays one function because its state transitions are what the tests exercise; an earlier attempt to split it across files made the failure modes harder to follow.

5. The prompt is assembled, never concatenated. The personality module for the main prompt builds the base rules through `build_system_prompt()` and attaches tool manuals only for the categories that are currently open. `agent/tokens.py` then applies the budget: when the model window is unknown it uses a soft cap of 128,000 tokens, and the hard maximum is 1,500,000 tokens. The effective cap is the smaller of that maximum and the model's own window.

6. Tool visibility is resolved each iteration. `resolve_tool_choice()` decides the mode, then `tools_for_choice()` selects the schemas the model may see. `agent/streaming.py::_compute_current_tools_and_prompt()` applies the open-drawer split. A turn that is closing advertises no tools, so it cannot invite calls that never execute.

7. Streaming is separate from deciding. `agent/streaming.py` owns the provider differences: retry races, connect-fail cooldowns, payload-size-aware timeouts, and reasoning-trace pruning.

8. Tool execution is where memory gets written. `agent/tool_exec.py` dispatches the call, records the entry in history, and writes the state that later turns depend on. `memory/verification.py` records what was verified, `memory/task_position.py` records decisions and the active question, and `memory/fact.py` extracts facts mechanically. Execution is polled every 0.5 s so a stop signal can cancel a running batch.

9. Every iteration writes a checkpoint through `memory/turn_checkpoint.py`. A turn that is cancelled or crashes can then be recovered by the next turn. The task-context block is re-injected each iteration, so the active task never falls out of the window.

10. Everything the model says reaches the UI through one emitter. `ws_hub.make_emitter()` produces the per-session sender, and `send()` fans out to every socket registered for that session. A turn started in the desktop window and a browser tab watching the same session therefore show identical text.

### Iteration mechanics

The caps below are the mechanics the loop applies on every iteration. They are read from source, not estimated.

| Mechanic | Value | Source |
|---|---|---|
| Iteration ceiling | `AGENT_MAX_ITERATIONS`, default 300 | `config.py` |
| Incomplete-turn retries | at most 3 | `guardrails.py` |
| Content-filter ladder | 4 attempts per iteration | `_loop_helpers.py` |
| Tool batch cap | 32 calls | `agent/loop.py` |
| Execution poll | every 0.5 s | `agent/loop.py` |
| Context cap | `min(hard max, model window)` | `agent/loop.py` |

## Options considered

Two shapes were possible for the iteration engine:

- Split the loop across modules by concern. This was tried and abandoned. The failure modes became harder to follow because the state transitions were no longer in one place.
- Keep the loop in one function with explicit checkpoints. This is the current design. The tests exercise the transitions directly, and a cancelled turn can resume from its last checkpoint.

## Tradeoffs

One loop function is large, but it keeps the ordering of prompt, stream, execute, and checkpoint visible in one place. The costs are a long module and careful polling so a stop signal is not missed during a tool batch. Each cap in the table above trades a rare runaway case for a bounded failure that the owner can see.

Failure paths follow the same rule: name the stop rather than hide it. A stream that dies mid-answer retries under a cooldown while the hub's replay buffer keeps the partial text. A provider refusal is not landed as the final answer; the run ends with a specific refusal error from `stream_refusal_error_answer()`. A tool error is fed back into the next iteration. A second message mid-turn is refused because `ws_hub._tasks` already holds a running task. Context past the budget is trimmed mechanically by `agent/tokens.py`, and long tool outputs are compacted at read time by `memory/history.py` without rewriting the database.

## History

The iteration cap now ends a run through `classify("iteration_limit")`. The partial answer is finalized by `_finalize_answer_text()` rather than discarded. The cap value moved into `config.AGENT_MAX_ITERATIONS` after an earlier drift: the prompt quoted 145 and the runtime used 150, with nothing connecting them. A single source now feeds both, and the context cap was unified in `agent/loop.py:552-555` in the same fix.

## See also

- [Layered memory](layered-memory.md) — what the compacted history keeps
- [System shape](system-shape.md) — the process this loop runs in
- [Epistemic limits](epistemic-limits.md) — what the model gets wrong inside a turn
- [Tool system](../../reference/en/tool-system.md) — how a category becomes a tool schema
