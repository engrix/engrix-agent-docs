# ADR-005 — Two Storage Engines, Each for What It's Good At

**Status:** Accepted

This record covers why structured state and semantic recall run on separate engines.

## Problem

An agent needs two incompatible kinds of memory. Structured, relational state covers session facts, task positions, and verification records, all of which must be consistent and queryable. Semantic content covers documents, conversation digests, and knowledge points, which must be found by meaning rather than by exact match.

Forcing either kind into the wrong engine makes both harder.

## Solution

**SQLite (WAL mode)** owns structured state: one connection, a guarded write-lock cursor, and schema versioning with migrations. **Qdrant** owns semantic recall through a dual-mode client, embedded for a single instance and server mode when instances run in parallel.

A storage layer (`storage/`) owns the mechanics. A memory layer (`memory/`) owns the meaning. Domain code touches storage only through that boundary.

## Consequences

- Deployment has zero dependencies. The whole agent runs from a folder, and structured state needs no database server.
- Parallel instances become safe by flipping one setting from embedded to server vector mode, instead of rearchitecting.
- Migrations control schema evolution, so `ALTER TABLE` does not get scattered across the code. Existing memory stays valid across engine versions.
