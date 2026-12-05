# Tool system: 557 tools behind 27 drawers

The registry exposes 557 tools to the model through a fixed catalog and on-demand category loading. The model never receives all schemas in one request.

## Inventory

| Measure | Value | Provenance |
| --- | --- | --- |
| Registered tools | 557 | `registry_check.py:81` `EXPECTED_REGISTRY_COUNT = 557` |
| Categories (drawers) | 27 | `tool_categories.py:70` |
| Always-on tools | 17 | `tool_categories.py:1025` `ALWAYS_ON_TOOLS` |
| Sub-domains | 55 | `tool_categories.py:621` `SUBDOMAINS`, across 9 parents |
| Categorized tools | 539 | sum of category `tools` sets |
| Meta-tool | 1 | `KNOWN_BY_DESIGN = {"open_tool_category"}` at `registry_check.py:65` |

The arithmetic closes exactly: `539 categorized + 17 always-on + 1 meta-tool = 557`.

## The 27 category names

Source: `tool_categories.py:70`, verified against the live registry.

| # | Category | # | Category | # | Category |
| --- | --- | --- | --- | --- | --- |
| 1 | `browser` | 10 | `desktop_control` | 19 | `security` |
| 2 | `browser_undetected` | 11 | `device_control` | 20 | `subagent` |
| 3 | `code_search` | 12 | `docker` | 21 | `telegram_bot` |
| 4 | `data_export` | 13 | `documents` | 22 | `telethon` |
| 5 | `debugger` | 14 | `email_api` | 23 | `terminal` |
| 6 | `design` | 15 | `email_imap` | 24 | `test_runner` |
| 7 | `filesystem` | 16 | `git` | 25 | `vision` |
| 8 | `github` | 17 | `kernel` | 26 | `vps` |
| 9 | `lsp` | 18 | `memory` | 27 | `ops` |

## Live category sizes

Sizes come from the category `tools` sets in `tool_categories.py`.

| Category | Tools | Category | Tools | Category | Tools |
| --- | --- | --- | --- | --- | --- |
| `github` | 83 | `docker` | 51 | `vps` | 48 |
| `browser` | 39 | `security` | 37 | `design` | 33 |
| `documents` | 33 | `telethon` | 28 | `device_control` | 26 |
| `telegram_bot` | 21 | `desktop_control` | 20 | `email_api` | 17 |
| `email_imap` | 15 | `vision` | 10 | `data_export` | 9 |
| `browser_undetected` | 8 | `git` | 11 | `filesystem` | 7 |
| `kernel` | 6 | `lsp` | 7 | `terminal` | 7 |
| `subagent` | 6 | `test_runner` | 4 | `code_search` | 2 |
| `debugger` | 3 | `memory` | 3 | `ops` | 5 |

Selected live drawer sizes: `github` 83, `vps` 48, `code_search` 2, `debugger` 3. The old comment at `tool_categories.py:41` writes `debugger (6)`, but the live registry has 3.

## Sub-domain parents

Nine parents hold 55 sub-domains. Sizes come from `tool_categories.py` `SUBDOMAINS`.

| Parent | Sub-domains |
| --- | --- |
| `github` (12) | 12 |
| `docker` (8) | 8 |
| `vps` (7) | 7 |
| `security` (6) | 6 |
| `desktop_control` (6) | 6 |
| `browser` (5) | 5 |
| `design` (5) | 5 |
| `device_control` (3) | 3 |
| `telethon` (3) | 3 |

The breakdown is `github` (12), `docker` (8), `vps` (7), `security` (6), `desktop_control` (6), `browser` (5), `design` (5), `device_control` (3), `telethon` (3).

## Per-request loading

| Layer | Behavior |
| --- | --- |
| Catalog | Category names, counts, and trigger examples in every request; static and small |
| Explicit routing | The model opens a drawer by name through `open_tool_category`; no similarity search |
| Drawer lifetime | Full schemas and usage rules load on first open and stay for the session |
| Hot/cold rule | Full descriptions only for categories used in the last 3 tasks and for already-open ones; cold categories keep name plus examples (`tool_categories.py:1225-1227`) |
| Family shortcut | `code_workspace` opens 5 drawers at once: `terminal`, `filesystem`, `kernel`, `lsp`, `code_search` (`tool_categories.py:598-599`, `:1005`) |

Cold means a category unused for more than 3 tasks loses its full description from the static menu (`tool_categories.py:1132-1134`). The old `code_exec` family was split into six granular drawers: `terminal`, `filesystem`, `kernel`, `lsp`, `code_search`, `vision` (`tool_categories.py:9-34`). The split keeps "run pytest" from loading terminal, kernel, LSP, and file operations at once.

## Verification contract

The live-count contract lives in the engine, not in this repository.

| Gate | Location | Role |
| --- | --- | --- |
| Registry count contract | `backend/src/engrix/tools/registry_check.py:81` | Single `EXPECTED_REGISTRY_COUNT = 557` |
| Structural checks | `registry_check.py:8-21` | Ghost, missing, always-on drift, and duplicate detections |
| Known outlier | `registry_check.py:65` | `KNOWN_BY_DESIGN = {"open_tool_category"}` |
| Engine consistency gates | `backend/src/engrix/scripts/check_contracts.py`, `check_registry_sync.py`, `route_module_check.py` | Category literals, sub-domains, always-on set, transport parity, route modules |
| Docs claim gate | `scripts/verify_docs_claims.py` in this repository | Mirrors the engine numbers and fails when a published figure drifts |

The engine gate hard-fails on ghosts (registered but in no category), missing tools (listed but not registered), always-on drift, and duplicate claims across categories. Five separate incidents of a forgotten package import motivated the gate (`ADR-0003`). Every addition follows a four-point registration protocol: category set, registry name, router literal, package `__init__` side-effect import (`ADR-0003`).

## See also

- [ADR-0003: explicit tool registry](../../decisions/en/ADR-0003-explicit-tool-registry.md)
- [System shape](../../explanation/en/system-shape.md)
- [Interfaces: ports, routes, and surfaces](interfaces.md)
- [Known limitations: measured defects in the engine](known-limitations.md)
