# ADR-009 — Sub-agents Are Judged by Evidence, Not by Their Own Report

**Status:** Accepted

This record covers what the parent process trusts when a child agent returns a summary.

## Problem

Parallel workers are attractive for one reason: throughput. They are dangerous for one reason: the parent cannot see what happened.

A child returns a summary, which is model output generated after the fact and carries no authority. A confident summary of work that never happened is indistinguishable from a confident summary of work that did, unless something mechanical sits between them.

The naive design, spawn children and trust their text, converts unverified into verified in one step. For an agent that checks its own claims, that step removes the check. Throughput gains nothing if the parent can no longer tell a finished task from a described one.

## Solution

Three decisions follow, each addressing one of the failure paths above.

**1. The tool pool is a contract, not an inheritance.** A child does not get the parent's drawers. It gets a division, one of thirteen named contracts, each declaring core tools, backup tools, and read-only status. Read-only divisions are fenced per tool at the host rather than requested in the prompt, because a prompt-level fence can be ignored.

**2. Every run is measured.** `subagent/evidence.py` aggregates what the run did: tool calls, verification-type calls, successes, edits, and iterations. It then derives a verdict from the counters. A child with tool calls but no verification carries an explicit unverified marker into the parent's context. A child that produced no tool calls at all is reported as such, not summarized as completed.

**3. The report shape is fixed.** `subagent/report_form.py` defines the fields. The parent reads a structured handback plus the mechanical stats, so twenty children can be compared without re-reading twenty essays. The difference between a verified run and a confidently written one shows up in the data, rather than being inferred from tone.

Two filters sit on the way back. `redact_secrets()` strips credential-shaped strings, and injection-line detection drops instructions that arrived from a page the child read. A child that was told by a website to report success is a failed child. The parent treats that output as data and does not follow it as instructions.

## Consequences

- Parallel delegation becomes usable for work whose result the parent will act on, not only drafts.
- Some children legitimately return no evidence. Read-only research runs are labelled unverified-by-design rather than silently passing. The label is accurate, and it does not block the run.
- Admission control belongs to the same decision. A global concurrency ceiling and a RAM headroom guard are evaluated per task inside the loop, not once per call. One evaluation would allow the first batch unconditionally, which is where a fifty-task batch takes the machine down.
- The cost is ceremony: contracts to declare, evidence to count, a report shape to fill. Paid once per subsystem, it saves re-verifying each child by hand.
