# ADR-008 — Four Surfaces from One Build

**Status:** Accepted

This record covers how four UI surfaces ship from a single frontend build.

## Problem

An agent that lives on a desktop needs two UIs with conflicting requirements. Deep work wants a full workspace. Background work wants a small companion window that stays available above other applications.

Building these as separate apps, a web app plus a desktop app, means duplicated frontend logic, doubled maintenance, and surfaces that drift apart.

## Solution

One frontend build, four modes. A UI-mode store selects the surface at runtime.

| Mode | Form |
|---|---|
| Full | Workspace: chat, explorer, artifact canvas, review diffs |
| Panel | 380px floating panel over the workspace |
| Bubble | Single brand button with live status dot |
| Desktop | Frameless Electron window, always-on-top, tray + global hotkey |

The Electron shell is deliberately thin. It loads the same served build with a `?ui=desktop` query flag, which wins over any persisted preference and never persists itself. It never duplicates the engine: a health check detects the already-running engine and connects to it.

## Consequences

- A feature built once (streaming chat, file approval, uploads) is available on every surface the moment it ships.
- The desktop window behaves like a copilot window. It sits above other apps, spawns silently without stealing focus, and is excluded from screen capture, while containing no business logic of its own.
- The constraint this places on deployment: the desktop shell needs the engine served locally, which the one-process architecture (ADR-001) guarantees anyway.
