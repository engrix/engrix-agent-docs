# Interfaces and Reach

Four UI surfaces exist. They are one build, rendered at four sizes, and only the desktop wrapper is genuinely native code.

## One build, four renderings

| Mode | Form |
|---|---|
| **Full** | Complete workspace: chat, file explorer, artifact canvas, review diffs |
| **Panel** | 380px floating copilot panel over the workspace |
| **Bubble** | A single brand-mark button with a live status dot |
| **Desktop** | Frameless Electron window (400×640), always-on-top above other applications, global hotkey, tray icon, excluded from screen capture |

```
one build (frontend/dist)
    │
    ├─ full   workspace   ← browser, default route
    ├─ panel  380px       ← same route, ui-mode flag
    ├─ bubble button      ← same route, ui-mode flag
    └─ desktop window     ← Electron shell loads dist with ?ui=desktop
                             (frameless · always-on-top · global hotkey · tray)
```

The mode lives in one store (`store/uiModeStore.ts`), which writes a `data-ui-mode` attribute on the document root. CSS reads that attribute, so switching surfaces hides the app shell without unmounting React. Chat state and streams survive the switch; moving from full to panel never drops a session.

The desktop shell is a thin layer. It loads the identical frontend build with a `?ui=desktop` flag, never duplicates the engine, and connects to an already-running instance through a health check. The URL flag deliberately wins over any persisted preference and is never persisted itself, so a desktop window cannot reopen by accident as a browser-mode window.

## What the agent can reach

The tool inventory (see [the tool system](tool-system.md)) gives the agent real reach across environments:

- **Local machine**: sandboxed terminal, filesystem, persistent Python kernel, LSP semantic code tools, debugger, test runner
- **Browsers**: two engines. An anti-detection Firefox fork for automation and multi-account work, plus the owner's real Chrome over CDP when a task needs actual logged-in sessions, with protected-profile guards
- **Devices**: full ADB Android control (tap, swipe, type, install, scrcpy) and native Windows desktop control (see, click, and type in any window, UI Automation, pixel template matching)
- **Remote**: SSH-based VPS administration with shell, persistent PTY, remote filesystem, file transfer, systemd, and port forwarding
- **Communication**: Telegram bot channel management plus personal-account access, Gmail API and IMAP
- **Security research**: recon, scan, and exploit pipelines, OSINT, threat intel, binary reverse engineering
- **Git and GitHub**: local repository operations and full remote administration

## Surfaces for the agent's own output

The UI is not only a chat window. Two surfaces exist so the agent can hand work back in a form a person actually reads.

The **artifact panel** holds documents and live HTML pages published by the agent. The owner can open them, comment on them with paragraph anchors, and read every earlier version. The agent writes there through tools rather than asking the owner to copy files.

The **file explorer and review diffs** turn every proposed edit into a reviewable diff with an approval step instead of a silent write.

Both are backed by the engine (`publication/` for artifacts, `app/approvals.py` for edits), which is why they behave identically on every surface.

## Deployment

A portable pack bundles the source, a virtual environment, and the frontend build behind a single `engrix.exe` launcher. Drop the folder on any path and double-click it.

The engine stays a normal local process because it needs real hardware access: cameras, ADB, desktop control. Supporting services run in Docker Compose.
