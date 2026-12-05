# Interfaces: ports, routes, and surfaces

One engine serves four UI modes, an HTTP API, and a WebSocket endpoint. The surfaces are one React build; only the desktop shell is native code.

## WebSocket message types

The endpoint is `/ws/{session_id}` at `backend/src/engrix/transport/routes/realtime.py:395`. Nine message types are dispatched at `realtime.py:449-665`.

| # | Type | Line |
| --- | --- | --- |
| 1 | `chat_message` | `realtime.py:451` |
| 2 | `approve_edit` | `realtime.py:502` |
| 3 | `reject_edit` | `realtime.py:517` |
| 4 | `gate_answer` | `realtime.py:529` |
| 5 | `stop_request` | `realtime.py:542` |
| 6 | `browser_live_start` | `realtime.py:579` |
| 7 | `browser_live_stop` | `realtime.py:621` |
| 8 | `browser_input` | `realtime.py:641` |
| 9 | `ping` | `realtime.py:665` |

## HTTP transport

| Definition | Value | Source |
| --- | --- | --- |
| Route handlers | 53 | route decorators across `backend/src/engrix` |
| Domain route modules | 13 | `backend/src/engrix/transport/routes/` |
| Assembly file | `main.py` is 515 lines | `backend/src/engrix/main.py:470` |
| Catch-all SPA route | `/{full_path:path}`, last registered | `backend/src/engrix/main.py:470` |
| Static mount `/assets` | frontend build assets | `backend/src/engrix/main.py:468` |
| Static mounts `/files/exports`, `/files/recordings`, `/files/uploads` | agent output files | `backend/src/engrix/main.py:385-390` |
| Model catalogue | `GET /api/models` | `backend/src/engrix/transport/routes/catalog.py:51-53` |

Address and bounds:

| Definition | Value | Source |
| --- | --- | --- |
| Default host | `127.0.0.1` | `backend/src/engrix/config.py:479` |
| Default port | `8420` | `config.py:484-486` |
| Desktop health check | `GET /api/status` | `desktop/main.js:61` |
| Auth layer | none | `config.py:504-509` |

The startup error at `config.py:504-509` reads: "This server has no auth layer; approval/WS endpoints execute irreversible actions." The loopback guard prevents the server from binding to an address other than `127.0.0.1`, `localhost`, or `::1`. Approval and WebSocket endpoints are not read-only.

## Four UI modes

| Mode | Form | Source |
| --- | --- | --- |
| `full` | Workspace: chat, file explorer, artifact canvas, review diffs | `frontend/src/store/uiModeStore.ts:21` |
| `panel` | 380px floating copilot panel (`frontend/src/styles/copilot.css:92`) | `uiModeStore.ts:21` |
| `bubble` | Brand-mark button with a live status dot | `uiModeStore.ts:21` |
| `desktop` | Frameless Electron window, 400x640 (`desktop/main.js:134-135`), `setAlwaysOnTop` at `desktop/main.js:152` | `uiModeStore.ts:21` |

The panel and bubble are CSS visibility states of the same React tree, not separate applications. `CopilotOverlay.tsx:135-150` keeps the bubble mounted in every mode and hides it with `.is-panel` CSS while the panel is open. Switching modes does not unmount the tree or drop a stream.

![Engrix agent working in the full workspace mode](../../../assets/agent-working.png)

The workspace screenshot shows the full mode: chat, file explorer, artifact canvas, and review diffs in one React tree.

![Engrix chat at first start](../../../assets/chat-start.png)

The chat screenshot shows the starting state of a conversation before the agent produces its first turn.

## Desktop shell

| Definition | Value | Source |
| --- | --- | --- |
| Product name | `Engrix Copilot` | `desktop/package.json:3` |
| Window size | 400×640 | `desktop/main.js:134-135` |
| Frameless | yes | `desktop/main.js:2`, `:167` |
| Always-on-top | `setAlwaysOnTop(true, "floating")` | `desktop/main.js:152` |
| Build source | the same `frontend/dist` as the browser | `main.js:465-470` |

The desktop shell loads the same build with a `?ui=desktop` flag. It checks the engine on `/api/status` before attaching to a running instance.

## Security boundary

The server has no auth layer. `backend/src/engrix/config.py:504-509` states: "This server has no auth layer; approval/WS endpoints execute irreversible actions." The config refuses a non-loopback `WEB_HOST`, so the surface stays local. Approval and WebSocket endpoints are not read-only.

## Agent reach

The tool inventory (see [the tool system](tool-system.md)) reaches these environments.

| Domain | Reach |
| --- | --- |
| Local machine | Sandboxed terminal, filesystem, persistent Python kernel, LSP, debugger, test runner |
| Browsers | Anti-detection Firefox fork and the owner's Chrome over CDP with profile guards |
| Devices | ADB Android control and Windows desktop control with UI Automation |
| Remote | SSH VPS administration with shell, PTY, transfer, systemd, port forwarding |
| Communication | Telegram bot and personal-account access, Gmail API and IMAP |
| Security research | Recon, scan, exploit pipelines, OSINT, threat intel, binary reverse engineering |
| Git and GitHub | Local repository operations and remote administration |

## Output surfaces

| Surface | Backing |
| --- | --- |
| Artifact panel with versions and paragraph-anchored comments | `publication/` |
| File explorer and reviewable diffs with an approval step | `app/approvals.py` |

Both are engine-backed, so they behave identically on every UI mode.

## Deployment

A portable pack bundles the source, a virtual environment, and the frontend build behind a single `engrix.exe` launcher. The engine stays a local process for hardware access: cameras, ADB, desktop control. Supporting services run in Docker Compose.

## See also

- [ADR-0008: four surfaces, one build](../../decisions/en/ADR-0008-four-surfaces-one-build.md)
- [System shape](../../explanation/en/system-shape.md)
- [Tool system: 557 tools behind 27 drawers](tool-system.md)
- [Known limitations: measured defects in the engine](known-limitations.md)
