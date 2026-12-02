# ADR-001 — One Process Serves Everything

**Status:** Accepted

This record covers how the web UI and the API are deployed together, so the two cannot drift in version.

## Problem

A web UI and its API drift apart when deployed separately. Separate deployment brings two build pipelines, CORS configuration, version skew between what the frontend expects and what the backend serves, and multi-step deployment for a single-owner product.

## Solution

The FastAPI backend serves the built frontend itself. One process, one port, one version: a deployment is a single thing to start. The React app builds into static assets that the engine serves from disk. A browser refresh picks up a new build without restarting the engine process.

## Consequences

- Version skew is structurally impossible. The UI you load is the UI this engine serves.
- Adding a UI surface costs nothing operationally. The Electron desktop shell loads the same served build with a query flag.
- One process needs startup discipline: health endpoints and graceful shutdown. That work pays off in the desktop shell and restart tooling anyway.
