# ADR-0008 — Four Surfaces from One Build

**Status:** Accepted
**Date:** 2026-10-16
**Decided by:** engrix

## Context

An agent that lives on a desktop needs surfaces with conflicting requirements. Deep work wants a full workspace. Background work wants a small companion window that stays available above other applications.

Building these as separate apps, a web app plus a desktop app, means duplicated frontend logic, doubled maintenance, and surfaces that drift apart. A feature shipped on one surface would have to be rebuilt on the other.

## Options considered

### Option A — Separate web and desktop frontends

- plus: each surface can diverge freely
- plus: no shared mode state to manage
- minus: duplicated logic for streaming chat, approvals, and uploads
- minus: features land at different times on different surfaces

### Option B — One build, four runtime modes

- plus: a feature built once ships everywhere
- plus: the Electron shell stays thin
- minus: one build has to satisfy four layouts
- minus: mode selection needs a precedence rule

## Decision

One frontend build serves four modes. `UiMode` is `"full" | "panel" | "bubble" | "desktop"` at `frontend/src/store/uiModeStore.ts:21`. The URL flag wins over localStorage and is not persisted (`uiModeStore.ts:25-28`). The selected mode is written to `data-ui-mode` on the document root (`:48`), so CSS can hide or reshape the shell without unmounting React state. The panel is 380px wide (`frontend/src/styles/copilot.css:92`).

The Electron shell is thin. It loads `${BASE_URL}/?ui=desktop` (`desktop/main.js:251`), sets always-on-top (`:152`) and skips the taskbar (`:140`). It checks the engine's health on `/api/status` (`:61`) and connects to an already-running instance instead of duplicating it. The product is named "Engrix Copilot" (`desktop/package.json:3`).

## Consequences

### Better

- A feature built once, such as streaming chat, file approval, or uploads, is available on every surface at once.
- The desktop window behaves like a copilot window: always visible, no focus theft, no business logic of its own.
- Switching between full and panel does not break a session, because React state stays mounted.

### Worse

- Layout rules for four modes live in one codebase, so a CSS change can affect a surface it was not meant for.
- The URL mode cannot be persisted by design, which is correct for the desktop window but limits user preference.
- The desktop shell needs the engine served locally. That dependency is satisfied by the one-process architecture in [ADR-0001 — One Process Serves Everything](ADR-0001-one-process-architecture.md).

## See also

- [ADR-0001 — One Process Serves Everything](ADR-0001-one-process-architecture.md)
