# ADR-0001 — One Process Serves Everything

**Status:** Accepted
**Date:** 2026-10-16
**Decided by:** engrix

## Context

A web UI and its API drift apart when they deploy separately. Separate deployment brings two build pipelines, CORS configuration, version skew between what the frontend expects and what the backend serves, and a multi-step release for a single-owner product.

One process can remove those failure modes. The engine already owns the HTTP surface, and the frontend already builds to static files. The question was whether to keep the two deployable units or merge them.

## Options considered

### Option A — Separate web and API services

- plus: each side can deploy and scale on its own schedule
- plus: a frontend bug fix does not restart the backend
- minus: two pipelines, two version numbers, and CORS configuration
- minus: version skew becomes possible and hard to detect

### Option B — One process serves the API and the built app

- plus: one artifact, one port, one version
- plus: a browser refresh picks up a new build without a backend restart
- plus: extra surfaces can reuse the same served build
- minus: a backend restart takes the UI down with it
- minus: startup must be disciplined, including health checks and graceful shutdown

## Decision

The FastAPI backend serves the built frontend itself. The app is created at `backend/src/engrix/main.py:296`. The build directory is resolved at `:465`, assets are mounted at `:468`, and a catch-all route serves the app at `:470`. The index response carries no-cache headers at `:504`, so a refresh loads the current build. A single `uvicorn.run` call starts everything at `:515`. Defaults are `127.0.0.1:8420` (`backend/src/engrix/config.py:479,486`).

The Electron shell loads the same served build. There is no second frontend artifact.

## Consequences

### Better

- Version skew is structurally impossible. The UI you load is the UI this engine serves.
- Adding a UI surface costs nothing operationally. Each surface selects a mode from the same build.
- One deployment step replaces a sequence of coordinated steps.

### Worse

- The catch-all route is registered only when the built frontend directory exists. A missing build leaves the UI unserved and logs a warning at `main.py:510`.
- One process is one failure domain. Backend downtime is also UI downtime.
- Startup order and shutdown hygiene matter more than they would in a split deployment.

## See also

- [ADR-0008 — Four Surfaces from One Build](ADR-0008-four-surfaces-one-build.md)
