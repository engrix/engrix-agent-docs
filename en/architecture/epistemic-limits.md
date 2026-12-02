# What the Agent Gets Wrong

This page lists the ways the agent can be confidently wrong, and what the engine measures about each one. It separates the checks that exist from the checks that do not. The second list is longer.

## Why this page exists

A language model produces fluent text whether or not it has evidence. A correct answer and a fabricated one are delivered in the same tone. The agent has no internal sensor that reports which one it just produced.

That property is not a bug to be patched once. It is what the system is made of. The only useful response is to measure the inputs and label the output, which is what the sections below describe.

## Training data has a date

Model weights are fixed at training time. The world keeps moving. An agent that answers from weights alone describes a world that has already changed, and it does so with the same confidence it had on the day the weights were frozen.

The engine has no mechanism that makes the model aware of its own cutoff. What it has instead is retrieval: `web_search`, `extract_knowledge_base`, and `search_past_sessions` bring current text into the context window. That changes what the model can see. It does not change what the model is.

This distinction matters when reading a claim about capability. Retrieval widens the material a model can reason over. It does not raise the ceiling of the reasoning itself. A model that misreads one source will misread ten sources in the same way, and having ten of them does not correct the misreading.

## A second source is not a second opinion

The engine classifies every retrieved source into one of four classes, in `agent/claim_card.py::build_claim_cards()`:

| Class | Assigned when | What it means |
|---|---|---|
| `primary` | The domain ends in `.gov`, `.edu`, or `.go.id` | An institutional publisher |
| `kb` | The document came from the local knowledge base | Previously ingested, not independent |
| `secondary` | Any other resolvable domain | Everything else |
| `unknown` | No resolvable domain | Provenance missing |

The classifier is a domain-suffix test. It reads the address of a page and nothing else. It does not read the page.

Two documentation pages under `openai.com` and `platform.openai.com` are two domains, one publisher, and one perspective. The classifier returns `secondary` for both, because both end in a normal domain. Counting them as independent would be wrong, and the current code counts them that way.

## What the engine measures today

`agent/epistemic.py::_score_agreement()` turns the classified cards into one label that the interface renders as a badge. The function has four outcomes and a fallback:

| Label | Assigned when |
|---|---|
| `undated` | No card carries a publication date |
| `corroborated` | Two or more distinct domains, and at least one known class |
| `vendor-echo` | Every card shares one domain, or one class holds 80 percent of the cards |
| `unverified` | Fallback when none of the above match |

The label is attached to search output by `attach_epistemic()` and reaches the interface through `EpistemicScore` in `frontend/src/types/events.ts`.

I ran the function against four inputs to see what it actually returns. The results are from the module itself, not from reading it:

| Input | Label returned | Reason given |
|---|---|---|
| Two domains, both dated 2015 | `corroborated` | "2 independent domains discuss the same topic." |
| `openai.com` and `platform.openai.com` | `corroborated` | "2 independent domains discuss the same topic." |
| One vendor domain and one blog | `corroborated` | "2 independent domains discuss the same topic." |
| Two domains, no dates | `undated` | "No sources with a detectable publication date." |

## Two defects in the scoring layer

The first defect is a dead branch. `agent/epistemic.py` documents a `stale` label in its docstring and in its display table, and no line of code ever assigns it. The `elif` chain at lines 54 to 65 sets `undated`, `corroborated`, `vendor-echo`, or `unverified`. The word `stale` appears only in the display dictionary at line 71. A source published in 2015 is scored on domain count alone, so two old domains return `corroborated`.

The second defect is the independence test. The check is `len(unique_domains) >= 2`, which counts hostnames. Hostnames are not publishers. A vendor that publishes its own benchmark across three subdomains produces three domains, one publisher, and a `corroborated` label. The label the system was built to withhold is the exact case it cannot detect.

Both defects sit in a file that `docs/RECONSTRUCTED.md` lists as the lowest confidence tier: the original was lost from backup and rebuilt from call sites, and the file says so in its own header. The scoring thresholds are guesses recorded as guesses.

## What the engine does not do

No component in the engine performs the following checks. Each one is a real failure mode that the current labels cannot express.

| Failure mode | Why the current labels cannot express it |
|---|---|
| Publisher identity | Two domains owned by one company are not detected. The classifier reads suffixes, not ownership |
| Currency | Age is never compared against the question. A 2015 source is correct for a historical question and wrong for a current one, and the scorer never sees the question |
| Document type | A press release, a paper, a vendor benchmark, and a forum post all classify as `secondary` |
| Claim versus opinion | A blog post asserting a model is fastest and a benchmark table showing it are handled identically |
| Contradiction | Two sources that disagree are not flagged. Both count toward the domain total, so a contradiction can raise the label |
| Training-data contamination | A claim repeated because sources copied one origin is not distinguished from a claim independently verified |

## The source classes that would be needed

Benchmark and capability claims need a coarser split than `primary` and `secondary`. The useful division is by who produced the evidence and what they gain from it:

| Class | Producer | What a reader should assume |
|---|---|---|
| Vendor | The company selling the model | The test was chosen by the party being tested |
| Independent | A lab or researcher with no stake | Method is published, results are reproducible |
| Community | Users running their own tests | Coverage is uneven, selection is self-reported |
| Derived | An aggregator quoting the three above | Every error upstream is inherited silently |

A claim that survives only in the vendor column is a marketing claim. A claim that appears in all three, with the same numbers, is a measurement. The engine currently collapses all four columns into `secondary`.

## Biases that do not come from a source

The sections above treat wrongness as a property of the material the agent reads. Most wrongness is not. A model can read ten correct sources and still produce a wrong answer, because the failure happens in how it weighs them.

| Bias | How it shows up | Measured by the engine |
|---|---|---|
| Agreement | The model tends to confirm what the owner asserts, more so when the assertion is stated with confidence | No |
| Frequency | A claim repeated often in training data is more natural to generate than a rare true one, so common misconceptions survive retrieval | No |
| Calibration | Asking the model how confident it is returns a generated number, not a measured error rate | No |
| Self-consistency | Sampling one model several times and taking the majority measures internal agreement, not correctness | No |
| Anchoring | The first source retrieved shapes how later sources are read, so retrieval order changes the answer | No |
| Selection | Search returns what ranks, not what is representative. Five results sample the ranking, not the literature | Partly, through domain counts |

None of these are fixed by better retrieval. Retrieval changes the input. These biases live in the part that reads the input.

## What this means for a reader of this repository

The badge on a search result is a domain count, not a truth verdict. It can tell you that several hostnames mentioned the same thing. It cannot tell you whether they are independent, current, or describing a measurement rather than repeating a claim.

The honest summary is that the engine measures provenance weakly and measures independence not at all. The gap is documented here because a system that hides its own epistemic limits is making a claim it cannot support. The next section of the roadmap is where this work sits.

## Related reading

- [Layered memory](memory.md) covers what the agent keeps across sessions and how staleness is tracked for stored facts.
- [Sub-agents](subagents.md) covers the evidence counters that decide whether a child's own report is believed.
- [The flow of one turn](flow.md) shows where retrieval enters the loop and where the badge is attached.
