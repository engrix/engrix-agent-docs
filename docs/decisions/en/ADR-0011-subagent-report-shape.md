# ADR-0011 — The Child Returns a Fixed Report Shape

**Status:** Accepted
**Date:** 2026-11-04
**Decided by:** engrix

## Context

A free-form child summary is hard to compare. Twenty children produce twenty essays, and the parent has to read each one to find the result. Worse, a child can write a mechanical fact, such as a status or an exit code, as if it were a claim.

The handback needs a fixed shape with a clear boundary between what code measured and what the model wrote.

## Options considered

### Option A — Free-form summary with an appended statistics block

- plus: children can describe unusual situations without a schema
- plus: no validation code
- minus: facts and claims mix in one text
- minus: comparing children requires reading every summary

### Option B — Seven labelled fields with machine-owned columns

- plus: the parent can scan children in a table
- plus: a model cannot overwrite a measured value
- minus: the shape must be explained in the child prompt
- minus: unusual situations can be squeezed into the wrong field

## Decision

The child returns seven fields in a fixed order: `status`, `claim`, `evidence`, `problems`, `assumptions`, `unchecked`, and `confidence`. The prompt instructs the child to fill those seven fields as labelled lines (`backend/src/engrix/personality/prompts/subagent_registry/base/prompt_blocks.py:400`), with `claim` limited to 3-7 short lines (`:403`) and the whole report in technical English under 8000 characters (`:419`).

The split of ownership is explicit. `backend/src/engrix/subagent/report_form.py:2` describes a seven-column report assembled by code and filled by the model. The machine columns are `status`, `evidence`, and `problems`; values the model writes there are ignored (`contracts.py:113-114`, `report_form.py:6-9`). The model fills `claim`, `assumptions`, `unchecked`, and `confidence`, and `confidence` must be a member of the declared enum.

The host caps the assembled report at 32768 characters through `SUMMARY_MAX_CHARS` at `subagent/runner.py:145`, with a 400-character tail reserve at `:924-925` so the evidence verdict at the end survives truncation. A report longer than the cap is truncated, so children must write short lines.

## Consequences

### Better

- A confident claim cannot overwrite a measured status or exit code.
- The parent can compare children by column instead of by prose.
- The tail reserve keeps the verdict readable after truncation.

### Worse

- A child with an unusual result may force it into a field that does not fit.
- Every child prompt carries the field instructions, which costs tokens.
- The host cap can truncate the middle of a long report, so children must write short lines.

## See also

- [ADR-0010 — Every Run Is Measured](ADR-0010-subagent-evidence-counting.md)
- [ADR-0012 — Three Markers Say What the Parent Cannot Trust](ADR-0012-subagent-result-markers.md)
