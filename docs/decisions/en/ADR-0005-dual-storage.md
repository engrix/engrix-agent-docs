# ADR-0005 — Two Storage Engines, Each for What It's Good At

**Status:** Accepted
**Date:** 2026-10-16
**Decided by:** engrix

## Context

The agent needs two incompatible kinds of memory. Structured state covers session facts, task positions, and verification records. It must be consistent and queryable. Semantic content covers documents, conversation digests, and knowledge points. It must be found by meaning, not by exact match.

Forcing either kind into the wrong engine makes both harder. One engine has to match two workloads with different access patterns, and each workload pays for the other's compromise.

## Options considered

### Option A — One engine for both kinds

- plus: one dependency and one backup story
- plus: one transaction boundary
- minus: exact queries and vector search compete in the same store
- minus: the weaker workload shapes every schema decision

### Option B — SQLite for structured state, Qdrant for semantic recall

- plus: each engine serves the workload it was built for
- plus: vector mode can switch from embedded to server for parallel instances
- minus: two stores to operate, and Qdrant needs a service
- minus: DDL ownership is spread across several modules

## Decision

SQLite owns structured state. WAL is enabled at `backend/src/engrix/storage/sqlite.py:570` and `busy_timeout = 5000` at `:586`. A single process lock at `:901` serialises every `_cursor()` call, reads included (`:905-916`). The WAL checkpoint takes the same lock at `:929-930`. Schema migration is idempotent `ALTER` work at `:592+`. There is no `PRAGMA user_version` and no schema version counter; the live value is 0. `SUMMARY_SCHEMA_VERSION = 2` at `backend/src/engrix/memory/compact_summary.py:61` versions the compact-summary payload, not the database schema.

Qdrant owns semantic recall. `backend/src/engrix/knowledge.py:281-283` selects server mode when a URL is set and an embedded path otherwise. The URL comes from `QDRANT_URL` at `backend/src/engrix/config.py:346`. In production Qdrant runs as a Docker container (`engine docs/docker.md:10`). SQLite needs no server.

A compatibility facade named `storage/db.py` is marked for removal in its own header (`storage/db.py:1-3`): new code must import `engrix.memory.*`. Its header labels it a Wave 17 compatibility facade; that label is a legacy marker, not a schema version, and the facade is pending removal.

## Consequences

### Better

- Structured queries and semantic search no longer compete for one schema.
- Parallel instances can move Qdrant to server mode by setting a URL, without a rewrite.
- WAL plus one in-process lock keeps reads and writes coherent within one process.

### Worse

- Deployment is not dependency-free. Qdrant runs as a Docker container in production, while SQLite needs no server.
- DDL is not centralised in `storage/`. `_TRACE_EVENTS_DDL` and `_TURN_METRICS_DDL` live in `memory/telemetry.py:43-73`, `_ensure_table()` in `memory/subagent_runs.py:73-81`, and migration work in `storage/sqlite.py:592+`.
- The storage boundary is porous: 28 cursor call sites live above the memory layer — `agent` 7, `tools` 5, `publication` 13, `subagent` 2, `ml` 1 — and 9 of them go through the `db._cursor()` facade. `agent/preflight.py:189` runs a raw `SELECT`.
- With no schema version counter, migration safety rests on each `ALTER` staying idempotent.

## See also

- [ADR-0006 — Compression That Keeps the Core](ADR-0006-compression-keeps-the-core.md)
- [ADR-0007 — One-Way Layering](ADR-0007-one-way-layering.md)
