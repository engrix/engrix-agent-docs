# -*- coding: utf-8 -*-
"""Verify every measured claim in this portfolio against live source.

Two directions, both mandatory:
  A) measure the fact from the engine source tree
  B) assert the measured value actually appears in the doc that cites it

A missing claim is a FAIL, not a skip -- if the source text drifts, this
script must say so instead of quietly passing.

WHAT THIS GATE COVERS, AND WHAT IT REFUSES TO COVER
---------------------------------------------------
It verifies architecture facts: the size and shape of the tool registry,
the HTTP surface, the sub-agent divisions, and the existence of every
module named in the architecture pages. Those move slowly and they are the
claims a reader is most likely to check.

It deliberately does NOT publish a pytest pass count. That number changes
with every commit in the engine repository, it belongs to the engine's own
CI, and a portfolio that quotes it is quoting a measurement it cannot keep
current. A check asserts the roadmap contains no such number.

Usage
-----
    python scripts/verify_docs_claims.py

The engine source path defaults to D:\\engrix-agent and can be overridden:

    ENGRIX_REPO=/path/to/engrix-agent python scripts/verify_docs_claims.py

Exit code 0 = every claim matches. Non-zero = at least one claim is stale.
"""
import os
import re
import sys
from pathlib import Path

# This file lives at <docs-repo>/scripts/verify_docs_claims.py
DOCS = Path(__file__).resolve().parents[1]
REPO = Path(os.environ.get("ENGRIX_REPO", r"D:\engrix-agent"))
SRC = REPO / "backend" / "src"

if not REPO.exists():
    print(f"FATAL: engine source not found at {REPO}")
    print("       set ENGRIX_REPO to the engine checkout")
    sys.exit(2)

sys.path.insert(0, str(SRC))

fails = []
checks = 0


def check(label, ok, detail=""):
    global checks
    checks += 1
    if ok:
        print(f"  OK    {label}")
    else:
        print(f"  FAIL  {label}  {detail}")
        fails.append(label)


def read(rel):
    """Read a doc as text, tolerating a BOM."""
    return (DOCS / rel).read_text(encoding="utf-8-sig")


def published_docs():
    """Every markdown file that ships with this repository.

    ``docs/audit/`` is a gitignored local working zone: point-in-time audit
    reports written against a specific engine commit. They are archives, so
    measuring them against today's source would be a false failure -- and they
    are never published, so a stale number there cannot mislead a reader.
    """
    for path in DOCS.rglob("*.md"):
        rel = path.relative_to(DOCS)
        if ".git" in path.parts or rel.parts[0] == "docs":
            continue
        yield path



def measure():
    """Measure the live engine. Every value here is the ONLY source of truth."""
    import engrix.bootstrap  # noqa: F401  (side-effect: registers every tool)
    from engrix.tools.registry import registry
    from engrix.tools import tool_categories as tc

    tools = registry.list_tools() if hasattr(registry, "list_tools") else list(registry._tools)
    categories = tc.TOOL_CATEGORIES
    categorized = sum(len(v.get("tools", [])) for v in categories.values())
    subdomains = getattr(tc, "SUBDOMAINS", {})
    sub_entries = sum(len(k) for k in subdomains.values() if isinstance(k, dict))
    sub_sizes = {name: len(spec) for name, spec in subdomains.items() if isinstance(spec, dict)}

    main_py = SRC / "engrix" / "main.py"
    main_lines = len(main_py.read_text(encoding="utf-8", errors="replace").splitlines())

    route_decorators = 0
    route_modules = 0
    routes_dir = SRC / "engrix" / "transport" / "routes"
    pattern = re.compile(r"@(?:app|router)\.(?:get|post|put|delete|patch|websocket)\(")
    for path in SRC.rglob("*.py"):
        text = path.read_text(encoding="utf-8", errors="replace")
        route_decorators += len(pattern.findall(text))
    if routes_dir.is_dir():
        route_modules = len([p for p in routes_dir.glob("*.py") if p.name != "__init__.py"])

    from engrix.subagent import contracts
    divisions = len(contracts.DIVISIONS)

    def count_lines(root, suffixes):
        files = [p for p in root.rglob("*") if p.is_file() and p.suffix in suffixes]
        total = sum(len(p.read_text(encoding="utf-8", errors="replace").splitlines())
                    for p in files)
        return len(files), total

    backend_files, backend_loc = count_lines(SRC / "engrix", {".py"})
    frontend_files, frontend_loc = count_lines(REPO / "frontend" / "src", {".ts", ".tsx", ".css"})
    test_paths = [p for p in (REPO / "tests").rglob("test_*.py")]
    test_loc = sum(len(p.read_text(encoding="utf-8", errors="replace").splitlines())
                   for p in test_paths)

    return {
        "tools": len(tools),
        "categories": len(categories),
        "always_on": len(tc.ALWAYS_ON_TOOLS),
        "categorized": categorized,
        "subdomains": sub_entries,
        "subdomain_parents": len(sub_sizes),
        "subdomain_sizes": sub_sizes,
        "main_lines": main_lines,
        "route_decorators": route_decorators,
        "route_modules": route_modules,
        "divisions": divisions,
        "division_names": sorted(contracts.DIVISIONS.keys()),
        "backend_files": backend_files,
        "backend_loc": backend_loc,
        "frontend_files": frontend_files,
        "frontend_loc": frontend_loc,
        "test_files": len(test_paths),
        "test_loc": test_loc,
    }


print("=== measured from engine source ===")
M = measure()
for key, value in M.items():
    if key in ("subdomain_sizes", "division_names"):
        continue
    print(f"  {key} = {value}")

print()
print("=== arithmetic must close ===")
check(
    "registered == categorized + always_on + 1 meta-tool",
    M["tools"] == M["categorized"] + M["always_on"] + 1,
    f"{M['categorized']} + {M['always_on']} + 1 != {M['tools']}",
)

print()
print("=== docs must state the MEASURED value ===")

# --- README -------------------------------------------------------------
readme = read("README.md")
check(
    "README states the measured tool count",
    f"{M['tools']} tools" in readme,
    f"expected '{M['tools']} tools'",
)
check(
    "README states the measured category count",
    f"{M['categories']} categories" in readme,
    f"expected '{M['categories']} categories'",
)
# The README and the tool-system page both quote the always-on count. Only the
# tool-system copy was guarded, so the README drifted to 13 while the registry
# said 17 and every check still passed. Both copies are asserted now.
check(
    "README states the measured always-on count",
    f"{M['always_on']} always-on" in readme,
    f"expected '{M['always_on']} always-on'",
)
check(
    "README states the measured subdomain count",
    f"{M['subdomains']} sub-domains" in readme,
    f"expected '{M['subdomains']} sub-domains'",
)
# Size figures are the easiest claim to let rot, so each one is compared to a
# live count instead of being trusted because it was correct when written.
for label, needle in [
    ("backend lines", f"{M['backend_loc']:,} lines of Python"),
    ("backend files", f"across {M['backend_files']} files"),
    ("frontend lines", f"{M['frontend_loc']:,} lines of TypeScript and CSS"),
    ("frontend files", f"across {M['frontend_files']} files"),
    ("test lines", f"{M['test_loc']:,} lines across {M['test_files']} test files"),
]:
    check(f"README states measured {label}", needle in readme, f"expected '{needle}'")

# --- en/architecture/tool-system.md -------------------------------------
ts_en = read("en/architecture/tool-system.md")
check("en tool-system always-on matches registry", f"| {M['always_on']} |" in ts_en,
      f"expected '| {M['always_on']} |'")
check("en tool-system categories matches registry", f"| {M['categories']} |" in ts_en,
      f"expected '| {M['categories']} |'")
check("en tool-system subdomains matches registry", f"| {M['subdomains']} |" in ts_en,
      f"expected '| {M['subdomains']} |'")
check("en tool-system says arithmetic closes", "closes exactly" in ts_en)

# --- id/architecture/tool-system.md -------------------------------------
ts_id = read("id/architecture/tool-system.md")
check("id tool-system always-on matches registry", f"| {M['always_on']} |" in ts_id,
      f"expected '| {M['always_on']} |'")
check("id tool-system categories matches registry", f"| {M['categories']} |" in ts_id,
      f"expected '| {M['categories']} |'")
check("id tool-system subdomains matches registry", f"| {M['subdomains']} |" in ts_id,
      f"expected '| {M['subdomains']} |'")

# The subdomain breakdown is quoted per parent; every pair must match the live
# registry, so adding or shrinking a subdomain set turns this red instead of
# silently ageing into fiction.
for doc_rel, text in (("en/architecture/tool-system.md", ts_en),
                      ("id/architecture/tool-system.md", ts_id)):
    missing = [f"`{name}` ({size})" for name, size in M["subdomain_sizes"].items()
               if f"`{name}` ({size})" not in text]
    check(f"{doc_rel} lists every subdomain parent with its live size", not missing,
          f"not found: {missing}")

# --- overview diagrams cite the drawer count ----------------------------
for doc_rel in ("en/architecture/overview.md", "id/architecture/overview.md"):
    text = read(doc_rel)
    check(f"{doc_rel} drawer count in diagram matches registry",
          f"tools/ {M['categories']} " in text,
          f"expected 'tools/ {M['categories']} '")

# --- roadmap ------------------------------------------------------------
rm_en = read("en/roadmap.md")
check("en roadmap main.py line count matches source",
      f"`main.py` is {M['main_lines']} lines" in rm_en,
      f"expected 'main.py is {M['main_lines']} lines'")
check("en roadmap route decorator count matches source",
      f"{M['route_decorators']} route handlers" in rm_en,
      f"expected '{M['route_decorators']} route handlers'")
check("en roadmap route module count matches source",
      f"{M['route_modules']} domain modules" in rm_en,
      f"expected '{M['route_modules']} domain modules'")

rm_id = read("id/roadmap.md")
check("id roadmap main.py line count matches source",
      f"`main.py` {M['main_lines']} baris" in rm_id,
      f"expected 'main.py {M['main_lines']} baris'")
check("id roadmap route decorator count matches source",
      f"{M['route_decorators']} route handler" in rm_id,
      f"expected '{M['route_decorators']} route handler'")
check("id roadmap route module count matches source",
      f"{M['route_modules']} modul domain" in rm_id,
      f"expected '{M['route_modules']} modul domain'")

# A portfolio must not quote a CI number it cannot keep current. The pass count
# belongs to the engine repository's own suite, not to this document.
volatile = re.findall(r"\d+ passed", rm_en + rm_id)
check("roadmap quotes no volatile pytest pass count", not volatile,
      f"found {volatile}")

# --- subagent docs ------------------------------------------------------
sa_en = read("en/architecture/subagents.md")
check("en subagents names the evidence module", "evidence.py" in sa_en)
missing_div = [d for d in M["division_names"] if f"`{d}`" not in sa_en]
check("en subagents lists every live division", not missing_div,
      f"not found: {missing_div}")
sa_id = read("id/architecture/subagents.md")
check("id subagents names the evidence module", "evidence.py" in sa_id)
missing_div_id = [d for d in M["division_names"] if f"`{d}`" not in sa_id]
check("id subagents lists every live division", not missing_div_id,
      f"not found: {missing_div_id}")

# --- flow docs must name real modules -----------------------------------
flow_en = read("en/architecture/flow.md")
for module in ["transport/routes/realtime.py", "app/conversation.py", "agent/loop.py",
               "agent/tool_exec.py", "memory/history.py", "personality/main_prompt.py"]:
    check(f"en flow names {module}", module in flow_en)
flow_id = read("id/architecture/flow.md")
for module in ["transport/routes/realtime.py", "app/conversation.py", "agent/loop.py",
               "agent/tool_exec.py", "memory/history.py", "personality/main_prompt.py"]:
    check(f"id flow names {module}", module in flow_id)

print()
print("=== every engine module named in the flow page must exist ===")
# Only engine-relative paths count (agent/loop.py, memory/history.py, ...).
# Scripts of THIS repository (scripts/verify_docs_claims.py) live in the docs
# repo, not in the engine -- matching them here was a false positive.
ENGINE_PATH = re.compile(r"`((?:agent|app|memory|personality|storage|tools|transport|subagent|publication|evaluation|routing|curation|formatting|bootstrap|ml)/[a-z_/]+\.py)`")
for doc_rel in ("en/architecture/flow.md", "id/architecture/flow.md"):
    text = read(doc_rel)
    for module in sorted(set(ENGINE_PATH.findall(text))):
        exists = (SRC / "engrix" / module).is_file()
        check(f"{doc_rel} :: {module} exists in engine", exists, f"missing {(SRC / 'engrix' / module)}")

print()
print("=== safety claims must match the code that enforces them ===")
# These are the claims a reader is most likely to act on, so they are checked
# against the source that enforces them rather than trusted as prose.
cfg = (SRC / "engrix" / "config.py").read_text(encoding="utf-8", errors="replace")
check("config enforces loopback WEB_HOST", 'not in ("127.0.0.1", "localhost", "::1")' in cfg,
      "loopback guard not found in config.py")
check("config has an auto-approve switch", "ENGRIX_AUTO_APPROVE" in cfg,
      "ENGRIX_AUTO_APPROVE not found in config.py")
auto_default = re.search(r'"ENGRIX_AUTO_APPROVE",\s*"([^"]*)"', cfg)
check("README states the real auto-approve default",
      auto_default is not None and (
          (auto_default.group(1) in ("1", "true", "yes") and "defaults to `1`" in readme)
          or (auto_default.group(1) not in ("1", "true", "yes") and "defaults to `0`" in readme)
      ),
      f"config default={auto_default.group(1) if auto_default else '?'}")
check("README states the loopback invariant", "`WEB_HOST` must stay loopback" in readme)

print()
print("=== en/id heading parity ===")
pairs = [
    ("en/architecture/overview.md", "id/architecture/overview.md"),
    ("en/architecture/tool-system.md", "id/architecture/tool-system.md"),
    ("en/architecture/memory.md", "id/architecture/memory.md"),
    ("en/architecture/flow.md", "id/architecture/flow.md"),
    ("en/architecture/subagents.md", "id/architecture/subagents.md"),
    ("en/architecture/interfaces.md", "id/architecture/interfaces.md"),
    ("en/architecture/epistemic-limits.md", "id/architecture/epistemic-limits.md"),
    ("en/roadmap.md", "id/roadmap.md"),
    ("en/decisions/001-one-process-architecture.md", "id/decisions/001-one-process-architecture.md"),
    ("en/decisions/002-drawer-tool-system.md", "id/decisions/002-drawer-tool-system.md"),
    ("en/decisions/003-explicit-tool-registry.md", "id/decisions/003-explicit-tool-registry.md"),
    ("en/decisions/004-provider-config-as-yaml.md", "id/decisions/004-provider-config-as-yaml.md"),
    ("en/decisions/005-dual-storage.md", "id/decisions/005-dual-storage.md"),
    ("en/decisions/006-compression-keeps-the-core.md", "id/decisions/006-compression-keeps-the-core.md"),
    ("en/decisions/007-one-way-layering.md", "id/decisions/007-one-way-layering.md"),
    ("en/decisions/008-four-surfaces-one-build.md", "id/decisions/008-four-surfaces-one-build.md"),
    ("en/decisions/009-subagent-evidence.md", "id/decisions/009-subagent-evidence.md"),
]
for en_rel, id_rel in pairs:
    en_path, id_path = DOCS / en_rel, DOCS / id_rel
    if not en_path.is_file():
        check(f"{en_rel} exists", False, "missing")
        continue
    if not id_path.is_file():
        check(f"{id_rel} exists", False, "missing")
        continue
    en_text = en_path.read_text(encoding="utf-8-sig")
    id_text = id_path.read_text(encoding="utf-8-sig")
    en_heads = len(re.findall(r"^#{1,3} ", en_text, re.M))
    id_heads = len(re.findall(r"^#{1,3} ", id_text, re.M))
    # Total count alone is too weak: deleting one heading and adding another
    # elsewhere keeps the total identical while the structure diverges. Compare
    # the level distribution (#, ##, ###) instead -- it catches both a missing
    # section and a section demoted/promoted by accident.
    def levels(text):
        return [len(re.findall(rf"^{'#' * n} ", text, re.M)) for n in (1, 2, 3)]

    en_levels, id_levels = levels(en_text), levels(id_text)
    check(f"heading parity {en_rel.split('/')[-1]}",
          en_levels == id_levels,
          f"en={en_levels} id={id_levels} (h1,h2,h3)")

print()
print("=== the epistemic page must match the scorer it describes ===")
# This page publishes the agent's own limits, so it is the one page where a
# wrong statement is worse than no page. Every claim it makes about the
# classifier and the scorer is checked against the source that implements it.
ep_en = read("en/architecture/epistemic-limits.md")
ep_id = read("id/architecture/epistemic-limits.md")
epistemic_src = (SRC / "engrix" / "agent" / "epistemic.py").read_text(
    encoding="utf-8", errors="replace")
claim_card_src = (SRC / "engrix" / "agent" / "claim_card.py").read_text(
    encoding="utf-8", errors="replace")

check("epistemic page names the scoring function",
      "_score_agreement()" in ep_en)
check("epistemic page names the classifier",
      "build_claim_cards()" in ep_en)
# The page states that the stale label is never assigned. If someone later
# implements it, this check fails and the page has to be rewritten.
check("epistemic page still correct that stale is never assigned",
      'label = "stale"' not in epistemic_src,
      "stale is now assigned -- the page says it is not")
# The independence test the page describes must still be the one in the code.
check("epistemic page describes the real independence test",
      "len(unique_domains) >= 2" in epistemic_src and "hostname" in ep_en.lower())
# The four source classes the page lists must all still exist.
for cls in ("primary", "kb", "secondary", "unknown"):
    check(f"epistemic page source class {cls} exists in classifier",
          f'source_class = "{cls}"' in claim_card_src,
          f'missing source_class = "{cls}"')
check("id epistemic page names the scoring function",
      "_score_agreement()" in ep_id)

print()
print("=== no dead internal links or images ===")
dead = []
for path in published_docs():
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    for link in re.findall(r"\]\(([^)#][^)]*?)\)", text):
        if link.startswith(("http://", "https://", "mailto:")):
            continue
        target = (path.parent / link).resolve()
        if not target.exists():
            dead.append(f"{path.relative_to(DOCS)} -> {link}")
check("every relative link resolves", not dead, "; ".join(dead[:6]))

print()
print("=== no stale numbers anywhere in docs ===")
STALE = ["459", "440 categorized", "18 always-on", "22 categories", "22 kategori",
         "22 drawers", "22 laci", "26 categories", "26 kategori", "26 drawers",
         "26 laci", "13 layers", "2.394", "43 route", "120 passed",
         "repo-structure.png", "ui-panel", "ui-bubble", "ui-full", "demo-preview.jpg"]
hits = []
for path in published_docs():
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    for needle in STALE:
        if needle in text:
            hits.append(f"{path.relative_to(DOCS)} :: {needle}")
check("no stale numbers or removed asset references", not hits, "; ".join(hits[:6]))

print()
print(f"checks={checks} passed={checks - len(fails)} failed={len(fails)}")
print("RESULT:", "ALL CLAIMS MATCH" if not fails else "STALE CLAIMS FOUND")
sys.exit(1 if fails else 0)
