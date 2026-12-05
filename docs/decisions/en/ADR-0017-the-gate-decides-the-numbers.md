# ADR-0017 — The Gate Decides the Numbers

**Status:** Accepted
**Date:** 2026-12-05
**Decided by:** engrix

## Context

Prose goes stale. A number written in a document can stay correct long after the engine changes, and a reader has no way to tell whether it was measured or copied.

The repository has a private engine checkout available locally but not in CI. A full claim gate can re-derive numbers there, while CI needs a check that needs no engine source. The two checks have to be honest about what they can prove.

## Options considered

### Option A — Treat prose as the authority and check links only

- plus: CI is simple and needs no engine source
- plus: no second source of truth to maintain
- minus: stale numbers pass as long as the page links resolve
- minus: readers cannot trust any published measurement

### Option B — A claim gate re-derives numbers, plus an engine-free structural check

- plus: published numbers are checked against the engine
- plus: CI still catches structural drift without private source
- minus: the full gate runs only where the private checkout exists
- minus: two checks need to stay aligned

## Decision

`scripts/verify_docs_claims.py` is the authority for published numbers. It reads an engine checkout, re-derives measured values from source, and fails when a document disagrees. Its default source is the engine checkout path, overridable through `ENGRIX_REPO`. It works in two directions: it measures the engine and asserts the measured value appears in the document that cites it. A missing claim is a failure, not a skip. Because it needs the private checkout, it runs locally.

A second, engine-free structural check runs in CI on pull requests. It covers what can be checked without source: linked files exist, headings stay in shape across the two editions, and a list of known stale numbers stays absent. It also compares the numbers published in the two language editions: each pair must carry the same set of numeric values. It does not claim to verify measured values it cannot see.

When the gate and the prose disagree, the gate wins. A document edit cannot override a measurement. This is recorded as a deviation in `docs/DOCS-STANDARD.md` §0.3.

## Consequences

### Better

- A number in prose has a named authority that can be run.
- CI still fails on structural drift even without the private engine.
- A stale claim fails instead of quietly surviving another release.

### Worse

- CI cannot catch a stale measurement on its own; someone must run the local gate.
- The two checks must be kept aligned, or CI can pass a page the local gate would fail.
- Authors must update the gate when the shape of a claim changes, not only the prose.

## See also

- [ADR-0014 — An Empty Scan Is a Failure, Not a Pass](ADR-0014-empty-scan-is-a-failure.md)
- [ADR-0015 — Two Language Editions, One Number per Decision](ADR-0015-bilingual-publication-layout.md)
