# ADR-003 — An Explicit, Verified Tool Registry

**Status:** Accepted

This record covers how a tool gets registered, and how the build notices when one registration point is missed.

## Problem

Tool registration by convention fails silently. **Five separate incidents** took a whole tool category out of the agent's reach because one package import was forgotten. Nothing crashed. The tools stopped existing for the model.

Silent disappearance is hard to notice. The agent fails only when a task needs the tools that went missing, and the failure looks like a task error rather than a registration error.

## Solution

Registration is explicit at four fixed points, and a live parity checker turns the contract into a test.

1. The tool module defines functions with model-facing docstrings.
2. The category definition lists the tool names.
3. The router knows the category.
4. The package `__init__` imports the module for side-effect registration.

The parity checker (`scripts/check_registry_sync.py`) compares all four layers against the live registry at runtime. It reports ghosts (defined but never registered), missing tools, uncategorized strays, and duplicates.

`scripts/check_contracts.py` extends the same discipline to category literals, subdomains, and the always-on set. It also ships a self-test that proves the gate can fail.

## Consequences

- "Why can't the agent use X?" became a checkable question with a one-command answer, instead of tracing imports by hand.
- The five historical failures cannot repeat silently. They would light up the parity check the moment they happen.
- New tools require touching four points. That adds work per tool, but it replaced repeated debugging sessions that each cost more than the four edits.

## The part that took longer to learn

The four-point protocol catches a forgotten wiring point. It does not catch a gate that measures nothing.

Two gates in this repository spent months reporting success while scanning zero files. One had a duplicate quiet flag that suppressed the summary line it was parsing. The other had a path pattern that never matched the layout the repository uses.

The lesson generalizes beyond this project: no findings and scanned nothing are identical when the only output is an exit code. Both gates now treat an empty scan as a failure, and the rule is written down as a known issue with its own verification command.
