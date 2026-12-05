# ADR-0002 — A Drawer System for Hundreds of Tools

**Status:** Accepted
**Date:** 2026-10-16
**Decided by:** engrix

## Context

A large tool inventory has to stay reachable without putting every schema in every request. Two obvious designs fail at this scale.

Putting all schemas in the prompt explodes the token cost, blurs similar tool names, and degrades selection quality. The model drowns in its own catalog.

Similarity search over tool descriptions guesses which tools might matter. Guesses fail in ways that are hard to debug, and the model never sees the full catalog, so it cannot ask for a tool it does not know exists.

The model's per-request view has to stay bounded while the inventory keeps growing. That constraint rules out both designs.

## Options considered

### Option A — All schemas on every request

- plus: no router call and no missing tool
- plus: simple request path
- minus: token cost grows with the inventory
- minus: similar names blur and selection quality drops

### Option B — Similarity retrieval over tool descriptions

- plus: small prompt for a large inventory
- plus: no manual category maintenance
- minus: retrieval guesses, and wrong guesses are hard to debug
- minus: the model cannot name a tool it never saw

### Option C — Explicit drawers loaded on demand

- plus: bounded prompt with a visible full catalog
- plus: selection is a named, checkable decision
- minus: one extra router call when a drawer is needed
- minus: vague trigger examples cause wrong drawer choices

## Decision

The inventory uses a three-layer drawer taxonomy. The full catalog is always listed with names, counts, and trigger examples. Full schemas load only when a drawer is opened.

The three layers are always-on tools, categories, and subdomains. Always-on tools cover planning, search, and self-management; every request needs them. Categories are opened explicitly by the model through the router, which loads their schemas for the session; the `code_workspace` family opens five drawers at once (`backend/src/engrix/tools/tool_categories.py:598-599`). Subdomains split oversized categories, so a small job does not drag in an entire browser drawer (`tool_categories.py:621`). The definitions live in `TOOL_CATEGORIES` at `tool_categories.py:70`, `ALWAYS_ON_TOOLS` at `:1025`, and `SUBDOMAINS` at `:621`. Routing is explicit: the model names a drawer and the router resolves that name. No similarity guessing is involved.

The measured shape is 557 registered tools, 27 categories, 17 always-on, 55 sub-domains under 9 parents, and 539 categorized tools. The arithmetic closes as `539 + 17 + 1 = 557`, where one is the by-design tool `open_tool_category`. The hot/cold rule has no schema-version counter, so its live value is 0. The `code_workspace` family opens five drawers, and the hot rule uses a category seen in the last three tasks. Full descriptions are shown only for hot categories and categories already open (`:1225-1227`); cold categories keep their name and examples. Measured counts live in the claim gate, not in this record; a decision states the shape, and a measurement belongs to the verifier.

## Consequences

### Better

- The request payload stays bounded as tools are added.
- Adding a tool changes only the drawer that holds it.
- A wrong drawer choice is traceable to a trigger example, not to a hidden retrieval score.

### Worse

- A drawer decision costs an extra router call.
- The menu must stay accurate. Vague trigger examples make the model open the wrong drawer, and the failure reads like a reasoning error.
- Category definitions need upkeep whenever the inventory changes shape.

## See also

- [ADR-0003 — An Explicit, Verified Tool Registry](ADR-0003-explicit-tool-registry.md)
- [ADR-0009 — A Child Gets a Division, Not the Parent's Tools](ADR-0009-subagent-division-contracts.md)
