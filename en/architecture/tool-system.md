# The Tool System

557 tools are registered in the engine. The model never sees all of them at once, and that constraint is the design.

The arithmetic closes exactly: `registered = categorized + always-on + 1 meta-tool`. `open_tool_category`, the drawer-opener itself, lives outside the categories by design. Every count on this page is measured from the live registry by `scripts/verify_docs_claims.py`, which fails the document when a number drifts.

## The problem with both obvious answers

Put every tool schema into every request and the prompt grows until selection quality collapses: similar names blur together, the model picks the wrong `read_*`, and token cost scales with inventory size rather than with the task.

Hide the tools entirely and the model cannot know they exist. It will reach for a generic shell command where a purpose-built tool would have been safer and cheaper.

The engine needs a third option: a small constant view that still tells the model everything that exists.

## Three layers

The catalog stays visible; only the shelf you need gets carried.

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

The drawers are uneven because real work is uneven. `github` (83) and `vps` (48) are ecosystems; `code_search` (2) and `debugger` (3) are surgical. One `code_exec` family was split into six granular drawers so that "run pytest" does not drag in terminal, kernel, LSP, and file operations at the same time.

## Keeping selection precise

Three mechanisms do the work.

**Explicit routing, not similarity search.** The model chooses a category by name through a rule-based router. No embedding layer guesses which tools might be relevant. The model reasons about intent and the router resolves exactly what was asked for.

**Grouping by real usage, not by naming.** Categories follow how work actually happens: GitHub and Gists share a drawer because they are the same ecosystem, while local git and remote GitHub stay apart because they are different domains and mixing them produces wrong calls.

**Hot/cold decay.** A category unused for three tasks drops its full description from the static menu; names and trigger examples remain. The always-on payload stays small, and full descriptions return only when a category becomes active again.

## Why the inventory can be trusted

The registry is a verified contract. `scripts/check_registry_sync.py` compares the category definitions against what actually registers at import time and hard-fails on ghosts (defined but unregistered), missing tools, always-on drift, and duplicates. `scripts/check_contracts.py` applies the same idea to category literals, sub-domains, and the always-on set, with a self-test proving the gate can fail.

This is not ceremony. Five separate incidents produced it: a whole tool category vanished from the agent's reach because one package import was forgotten. Nothing crashed. The tools simply stopped existing for the model, which is the worst failure mode an agent can have, and the gate exists to make it loud.

Every addition follows an explicit four-point registration protocol, documented in [the registry decision](../decisions/003-explicit-tool-registry.md).

Next: [Layered Memory](memory.md).
