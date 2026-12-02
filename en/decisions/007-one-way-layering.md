# ADR-007 — One-Way Layering

**Status:** Accepted

This record covers how the engine package keeps its dependencies pointing one way, and how much of that rule is machine-checked.

## Problem

A grown codebase drifts into cycles. UI code imports storage, storage imports the agent loop, and everything imports everything. Each new feature then costs more than the last, and features that worked yesterday break without an obvious cause.

The trigger event here was structural reorganization. The question was where files go, and how to make the resulting structure enforceable.

## Solution

The engine is a package with one direction of dependency:

```
config → paths → storage → memory → knowledge → formatting → curation
       → routing → personality → tools → ml → agent → subagent
       → publication → evaluation → transport → app → bootstrap → main
```

Higher layers may import lower ones, never the reverse. Domain code never writes SQL plumbing. Orchestration never reads config files directly. The separation is the maintenance contract: one logical fix lands in one layer.

## What is actually enforced, and what is not

The rule has parts that a gate enforces and one part that no gate enforces. Both groups are listed below.

**Enforced by a gate:**

- Route modules may not import `engrix.main`. `scripts/route_module_check.py` fails the build on violation. It also verifies that each route module's `parents[N]` path arithmetic still points at the real repository root, a bug class that produces no exception, no red test, and a feature that silently operates on the wrong folder.
- A module-level name that is referenced but never bound fails `scripts/module_binding_check.py`. That gate exists because an `import` statement once landed inside a docstring. It was inert text, `import engrix.main` still succeeded, every gate passed, and the chat path raised `NameError` on the next turn.
- Tool and category wiring is checked against the live registry (`check_registry_sync.py`, `check_contracts.py`).

**Not enforced by a gate:**

- The full cross-package import direction. The dependency audit that mapped every cross-package import was a one-off during the migration and is not part of the shipped repository. It found the only two real back-edges at the time, router modules importing from the agent loop, and both were dissolved by moving the routers down a layer. A new back-edge introduced tomorrow would be caught in review, not by a failing build.

That gap is stated here rather than left implicit, so a reader can tell which parts of the contract a failing build would catch. The gates above cover the violations that have already happened. The rest is a review-time contract with a documented history.

## Consequences

- Every change has exactly one correct layer to land in.
- The two failure classes that already bit this codebase are now gates rather than habits.
- The migration itself ran as about 35 disciplined commits (move, verify, commit), with a live registry-parity gate before and after each step. It was zero-downtime and fully reversible, and every step was pushed to a backup remote before production was touched.
