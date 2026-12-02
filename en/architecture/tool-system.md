# The Tool System

This page covers how 557 registered tools are exposed to the model through a category menu, and how the registry that defines them is verified.

The model never sees all 557 tools at once. Each request carries a fixed, small view of the inventory, and the rest is loaded on demand.

The arithmetic closes exactly: `registered = categorized + always-on + 1 meta-tool`. `open_tool_category`, the drawer-opener itself, lives outside the categories by design. Every count on this page is measured from the live registry by `scripts/verify_docs_claims.py`, which fails the document when a number drifts.

## The problem with both obvious answers

If every tool schema goes into every request, the prompt grows until selection quality drops. Similar names blur together, the model picks the wrong `read_*`, and token cost scales with inventory size rather than with the task.

If the tools are hidden entirely, the model cannot know they exist. It will reach for a generic shell command where a purpose-built tool would have been safer and cheaper.

The engine uses a third option: a small, constant view that still tells the model everything that exists.

## Three layers

The catalog stays visible, and only the category a task needs is loaded.

| Layer | What it is | Count |
|---|---|---|
| **Always-on** | Planning, search, and self-management tools every request needs | 17 |
| **Categories** | The drawers, opened explicitly when a task needs them | 27 |
| **Sub-domains** | Drawers inside drawers, for the largest categories | 55 |

Sub-domains exist for the nine categories large enough to need them: `github` (12), `docker` (8), `vps` (7), `security` (6), `desktop_control` (6), `browser` (5), `design` (5), `device_control` (3), `telethon` (3).

The per-request view stays flat no matter how deep the inventory goes:

```
every request ──▶ [ always-on: 17 tools ]
                  [ menu: 27 category names + counts + triggers ]   ◀── small, static
                          │
        model picks by intent, one call:  open_tool_category("github")
                          │
                          ▼
        rest of session ──▶ [ github drawer: 83 full schemas ]  ◀── loaded once
                             [ sub-domain option: repo_code (16) · pr (3) · … ]
```

At the start of a task the model reads a compact menu: category names, tool counts, and short trigger examples. Opening a category loads that drawer's full schemas and detailed usage rules for the rest of the session, so it never needs reopening. A family shortcut (`code_workspace`) opens five code-related drawers at once for heavy engineering sessions.

The drawers are uneven because the work is uneven. `github` (83 tools) and `vps` (48 tools) are large; `code_search` (2 tools) and `debugger` (3 tools) are small. One `code_exec` family was split into six granular drawers so that "run pytest" does not load terminal, kernel, LSP, and file operations at the same time.

## Keeping selection precise

Three mechanisms keep selection precise.

Explicit routing replaces similarity search. The model chooses a category by name through a rule-based router. No embedding layer guesses which tools might be relevant; the model states its intent and the router resolves exactly what was asked for.

Categories follow how work happens rather than how tools are named. GitHub and Gists share a drawer because they belong to the same service, while local git and remote GitHub stay apart because mixing them produces wrong calls.

Hot/cold decay keeps the menu small. A category unused for three tasks drops its full description from the static menu, and its names and trigger examples remain. Full descriptions return only when a category becomes active again.

## Why the inventory can be trusted

The registry is a verified contract. `scripts/check_registry_sync.py` compares the category definitions against what actually registers at import time and hard-fails on ghosts (defined but unregistered), missing tools, always-on drift, and duplicates. `scripts/check_contracts.py` applies the same check to category literals, sub-domains, and the always-on set, with a self-test proving the gate can fail.

The gate exists because of five separate incidents. In one of them, a whole tool category disappeared from the agent's reach because a single package import was forgotten. Nothing crashed, and the tools stopped existing for the model. That failure is silent, which makes it the most damaging kind an agent can have.

Every addition follows an explicit four-point registration protocol, documented in [the registry decision](../decisions/003-explicit-tool-registry.md).

Next: [Layered Memory](memory.md).
