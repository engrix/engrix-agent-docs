# ADR-002 — A Drawer System for Hundreds of Tools

**Status:** Accepted

This record covers how a large tool inventory stays reachable without every request carrying every schema.

## Problem

At this scale, the two obvious designs both fail.

- All schemas always in the prompt: token cost explodes, similar tool names blur, and selection quality degrades. The model drowns.
- Similarity search over tool descriptions: a retrieval layer guesses which tools might be relevant. Guesses are wrong in ways that are hard to debug, and the model never sees the full catalog, so it cannot know what to ask for.

The model's per-request view has to stay bounded while the inventory keeps growing. That constraint rules out both designs above.

## Solution

A three-layer drawer taxonomy, modeled on a library. The full catalog is always listed with names, counts, and trigger examples. Full schemas load only when a drawer is opened.

1. **Always-on tools** (planning, search, self-management), needed by every request.
2. **Categories**, opened explicitly by the model through a rule-based router call; opening one loads its schemas for the rest of the session, and a family shortcut opens five code drawers at once.
3. **Subdomains**, subsets of oversized categories, so a request for devtools alone does not drag in an entire browser drawer.

The exact counts are deliberately not written here. They live in the code and are asserted by `scripts/verify_docs_claims.py`, which fails the document when a number drifts. A decision record states the decision. The inventory count is a measurement, and measurements belong to the gate.

Selection stays precise for three reasons.

- Routing is explicit. The model names the drawer it wants, and the router resolves exactly that. No similarity guessing happens anywhere.
- Categories group by real usage. GitHub and Gist sit together, while local git and remote GitHub stay strictly apart. Oversized families are split finely, so small jobs do not carry big payloads.
- Hot and cold decay. Unused categories drop their descriptions from the static menu after 3 idle tasks. Names and examples remain, so the model can always open them.

## Consequences

- Iteration-0 payload stays small no matter how large the tool inventory grows.
- Adding tools never degrades the default prompt. Only the drawer that holds the new tool grows.
- The tradeoff is one extra router call when a drawer is needed. Observed behavior shows the model opens drawers eagerly and correctly when trigger examples are written well.
- The drawer system depends on the menu being accurate. A category whose trigger examples are vague makes the model open the wrong drawer, and the failure looks like a reasoning error rather than a catalog error.
