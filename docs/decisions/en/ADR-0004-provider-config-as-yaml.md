# ADR-0004 — Providers as Configuration, Not Code

**Status:** Accepted
**Date:** 2026-10-16
**Decided by:** engrix

## Context

Model providers change constantly. New endpoints, new model names, new auth schemes, and new reasoning-effort options arrive without notice.

Hardcoded providers make every change a code change: a review, a redeploy, and a risk to the whole engine to rename an endpoint. The UI and the request path also need the same provider list. Reading config files from both sides would create two sources of truth.

## Options considered

### Option A — Providers defined in Python

- plus: one language, with type checking and editor support
- plus: runtime behavior is visible in code review
- minus: every endpoint or model change needs a code edit and redeploy
- minus: the UI needs a separate copy of the catalog

### Option B — Providers defined in YAML, exposed through one API

- plus: a provider change touches data, not engine code
- plus: the UI and the request path read one catalog
- minus: YAML errors surface at load time, not at edit time
- minus: a bad config file can remove a model without a code diff

## Decision

Every provider is a YAML file in the project's `yaml/` folder. Base URL, auth flow, model list, and per-model capabilities live in configuration, including nested reasoning-effort options. The folder is named as the source of truth at `backend/src/engrix/agent/models.py:56`.

`_load_registry()` scans `yaml/*.yaml` at `models.py:125-215`. Files whose name starts with an underscore are settings, not providers. The provider name is injected from the filename into each model, so a model cannot land in the wrong provider file. A model marked `enabled: false` is skipped entirely. Duplicate model keys across providers are namespaced so neither disappears.

The registry is loaded once and exposed through `GET /api/models` at `backend/src/engrix/transport/routes/catalog.py:51-53`. The frontend reads that endpoint. It does not read YAML itself. Twelve provider YAML files are active.

## Consequences

### Better

- Adding or retiring a provider is a config edit with no code change.
- The picker and the request path cannot disagree. Both read the same registry.
- Per-model options such as reasoning effort are data, so the picker renders whatever YAML declares.

### Worse

- A malformed or disabled model entry changes behavior without a code diff. Reviewers must read config changes carefully.
- Configuration errors surface on load, with defaults applied for missing core metadata and a warning at `models.py:176-181`.
- Provider-specific behavior that cannot be expressed as data still needs code, which creates a split between config and adapters.

## See also

- [ADR-0001 — One Process Serves Everything](ADR-0001-one-process-architecture.md)
- [ADR-0007 — One-Way Layering](ADR-0007-one-way-layering.md)
