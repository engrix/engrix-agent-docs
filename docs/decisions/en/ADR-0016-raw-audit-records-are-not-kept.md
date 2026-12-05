# ADR-0016 — Raw Audit Records Are Not Kept

**Status:** Accepted
**Date:** 2026-12-05
**Decided by:** engrix

## Context

Auditing the private engine produces raw records: point-in-time observations tied to a specific engine commit. Those records are useful while an audit runs, but they are not stable prose. A later commit can make a raw observation stale without making it wrong.

Keeping them in the repository creates a second kind of document that answers no reader's question. The repository either publishes them, and stale observations start to look like current facts, or it ignores them, and the tree carries a folder whose only purpose is to be ignored. A gitignore entry is a promise that a later contributor has to keep.

The raw records also carry private engine detail — file paths, line numbers, module internals — which this public repository does not publish.

## Options considered

### Option A — Publish raw audit records alongside the docs

- plus: every conclusion has its raw evidence beside it
- minus: stale observations look like current facts
- minus: private engine details leak into the public tree

### Option B — Keep raw records local in an ignored folder

- plus: the local zone holds commit-specific detail
- minus: the tree carries a folder whose only purpose is to be ignored
- minus: the boundary depends on a gitignore entry staying correct

### Option C — Keep no raw records, publish only what the claim gate can check

- plus: every published number is measured by the gate
- plus: the tree holds one kind of document
- minus: a reader cannot inspect the raw evidence behind a conclusion

## Decision

Raw audit records are not kept in this repository. An audit is working material: it is run, its findings are distilled into `docs/reference/` and `docs/explanation/`, and the working material is discarded.

Every published number comes from the claim gate, `scripts/verify_docs_claims.py`, which re-derives it from the engine source. A conclusion that cannot be measured is not published as a claim.

## Consequences

### Better

- The tree holds one kind of document, and every published number is measurable.
- No stale snapshot can be mistaken for a current fact.
- Nothing in the repository depends on a gitignore entry staying correct.

### Worse

- A reader cannot inspect the raw evidence behind a published conclusion.
- The audit itself is not reproducible from this repository; it has to be re-run against the engine.

## See also

- [ADR-0015 — Two Language Editions, One Number per Decision](ADR-0015-bilingual-publication-layout.md)
- [ADR-0017 — The Gate Decides the Numbers](ADR-0017-the-gate-decides-the-numbers.md)
