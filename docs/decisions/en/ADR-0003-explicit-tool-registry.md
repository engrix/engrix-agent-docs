# ADR-0003 — An Explicit, Verified Tool Registry

**Status:** Accepted
**Date:** 2026-10-16
**Decided by:** engrix

## Context

Tool registration by convention fails silently. Several separate incidents took a whole tool category out of the agent's reach because one package import was forgotten. Nothing crashed. The tools stopped existing for the model.

Silent disappearance is hard to notice. The agent fails only when a task needs the missing tools, and that failure looks like a task error rather than a registration error.

The registry needs a fixed set of registration points and a check that turns an omitted point into a build failure.

## Options considered

### Option A — Convention-based discovery

- plus: no registration code to maintain
- plus: new tools appear automatically
- minus: a forgotten import removes a whole category without an error
- minus: diagnosis starts from task behavior, not from a failing check

### Option B — Explicit registration points plus a parity gate

- plus: a miss fails fast with a named tool
- plus: the contract is visible to anyone adding a tool
- minus: four edits per new tool
- minus: the gate itself can be miswired and must be tested

## Decision

Registration happens at four fixed points: the tool module defines functions with model-facing docstrings; the category definition lists the tool names; the router knows the category; and the package `__init__` imports the module for side-effect registration.

The composition root imports every tool module for side effects at `backend/src/engrix/bootstrap/tools_wiring.py:54`. The live registry check is `backend/src/engrix/tools/registry_check.py`. It fails on four structural classes (`:8-21`): ghosts registered but in no category, names listed but not registered, always-on tools that are not registered, and names claimed by two categories. The single count contract is `EXPECTED_REGISTRY_COUNT = 557` at `:81`, set to `554 + 3` memory claim tools in the December 2026 claim-tools change; the exact date appears only inside the source comment. `KNOWN_BY_DESIGN = {"open_tool_category"}` at `:65` is the one allowed outlier.

The live registry is 557 tools across 27 categories. Of those, 17 are always-on, 539 are categorized, and 55 sub-domains sit under 9 parents; `539 + 17 + 1 = 557` includes the one known-by-design tool. There are 13 sub-agent divisions. A division's pool is a reverse lookup of its categories, not a mirror of the parent's tools.

Two same-named scripts are often confused with this gate. Neither checks the four tool-registration layers:

- `scripts/check_registry_sync.py:8-9` checks **subagent prompt divisions**: every division exists in `manifest()` and every `render_system()` produces text. It does not verify tool registration.
- `scripts/check_contracts.py` checks transport event and handler parity, plus category literals against the router enum. It is a backend-to-frontend contract gate, not a tool-registry gate.

The distinction matters. A green `check_registry_sync.py` says nothing about a forgotten tool import.

## Consequences

### Better

- "Why can't the agent use X?" has a one-command answer.
- The five historical failures would light up the parity check as soon as they happened.
- The count contract has one home, so adding a tool cannot silently pass by editing a second pin.

### Worse

- Four edits are needed per new tool.
- The gate has to be kept aligned when the registry changes shape, including the single count constant.
- Similar names still warn only. They do not fail the build.

## See also

- [ADR-0002 — A Drawer System for Hundreds of Tools](ADR-0002-drawer-tool-system.md)
- [ADR-0014 — An Empty Scan Is a Failure, Not a Pass](ADR-0014-empty-scan-is-a-failure.md)
