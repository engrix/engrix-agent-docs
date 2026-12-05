# ADR-0015 — Two Language Editions, One Number per Decision

**Status:** Accepted
**Date:** 2026-12-05
**Decided by:** engrix

## Context

The audience reads both Indonesian and English. A single-language docs tree forces one group to read in a second language, while two independent trees would let the same fact drift between editions.

The repository also needs ADR numbers that readers can cite in either language. If each edition invented its own numbering, a reference to a decision would depend on the language of the speaker.

## Options considered

### Option A — One English edition with Indonesian summaries

- plus: one document to maintain
- plus: no translation step
- minus: Indonesian readers lose depth
- minus: summaries and full text can disagree

### Option B — Two full editions under each document type

- plus: both audiences get the same depth
- plus: a check can compare the two editions
- minus: every change must be made twice
- minus: the folder tree is deeper

## Decision

The repository publishes an Indonesian and an English edition of every document. Each document type has an `en` and an `id` subfolder under its own directory. The types are tutorials, how-to, reference, explanation, and decisions. Decisions live in `docs/decisions/en/` and `docs/decisions/id/`.

An ADR number identifies a decision, and the same number appears in both editions. `ADR-0001` in English and `ADR-0001` in Indonesian are one decision, even though the filenames differ. The date, status value, and every published number are identical across the pair.

The template's single-language default is a recorded deviation in `docs/DOCS-STANDARD.md` §0.3. The standard itself stays in one language so the rules have one home.

## Consequences

### Better

- Each reader gets a full document in their language.
- A citation works in both editions because the number is shared.
- The structural check can compare heading levels across the pair and catch drift.

### Worse

- Every edit has to be applied twice, in the same change.
- A translator can introduce a different number or status; those must be checked, not assumed.
- The deeper tree adds path length to every internal link.

## See also

- [ADR-0016 — Raw Audit Records Are Not Kept](ADR-0016-raw-audit-records-are-not-kept.md)
- [ADR-0017 — The Gate Decides the Numbers](ADR-0017-the-gate-decides-the-numbers.md)
