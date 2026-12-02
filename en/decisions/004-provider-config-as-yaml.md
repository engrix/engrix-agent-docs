# ADR-004 — Providers as Configuration, Not Code

**Status:** Accepted

This record covers where a model provider is defined, and what a provider change is allowed to touch.

## Problem

Model providers change constantly. New endpoints, new model names, new auth schemes, and new reasoning-effort options arrive without notice. Hardcoded providers make every such change a code change: a code review, a redeploy, and a risk to the whole engine just to rename an endpoint.

## Solution

Every provider is a YAML file. Base URL, auth flow, model list, and per-model capabilities live entirely in configuration, including nested reasoning-effort options.

The engine loads the registry at startup and exposes the result to the UI through one API. The frontend never reads the config files itself, so there is exactly one source of truth.

## Consequences

- Adding or retiring a provider means editing a YAML file, with zero code changes.
- The UI's model picker and the engine's request path cannot disagree. Both read the same registry.
- Per-model options such as reasoning effort levels are data, not UI code. The picker renders whatever the YAML declares.
