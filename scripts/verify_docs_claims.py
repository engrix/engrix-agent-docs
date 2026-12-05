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

The published tree is ``docs/``; ``docs/audit/`` is a gitignored local
working zone and is never measured against today's source.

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
import ast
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

    The whole tree is the published tree. Raw audit records are not kept here
    (ADR-0016), so there is no archive to exclude.
    """
    for path in DOCS.rglob("*.md"):
        rel = path.relative_to(DOCS)
        if ".git" in path.parts:
            continue
        yield path


# Language pairs for the prose pages. ADRs are discovered by directory scan
# below so that newly added decisions are covered without editing this file.
PAGE_PAIRS = [
    ("docs/explanation/en/system-shape.md", "docs/explanation/id/bentuk-sistem.md"),
    ("docs/reference/en/tool-system.md", "docs/reference/id/sistem-tool.md"),
    ("docs/explanation/en/layered-memory.md", "docs/explanation/id/memory-berlapis.md"),
    ("docs/explanation/en/turn-flow.md", "docs/explanation/id/alur-satu-turn.md"),
    ("docs/explanation/en/sub-agent-model.md", "docs/explanation/id/model-sub-agent.md"),
    ("docs/reference/en/interfaces.md", "docs/reference/id/antarmuka.md"),
    ("docs/explanation/en/epistemic-limits.md", "docs/explanation/id/batas-epistemik.md"),
    ("docs/reference/en/known-limitations.md", "docs/reference/id/keterbatasan-yang-diketahui.md"),
    ("docs/reference/en/roadmap.md", "docs/reference/id/roadmap.md"),
]


def discover_adr_pairs():
    """Discover ADR number pairs by scanning the two decision directories.

    A new ADR-0010..ADR-0017 pair is picked up automatically once the files
    land, so this gate never needs a hardcoded decision list again.
    """
    found = {}
    for lang in ("en", "id"):
        folder = DOCS / "docs" / "decisions" / lang
        found[lang] = {}
        if not folder.is_dir():
            continue
        for path in folder.glob("ADR-*.md"):
            match = re.search(r"ADR-\d{4}", path.name)
            if match:
                found[lang][match.group(0)] = path
    numbers = sorted(set(found["en"]) | set(found["id"]))
    pairs = []
    for number in numbers:
        en = found["en"].get(number)
        id_ = found["id"].get(number)
        if en is not None and id_ is not None:
            pairs.append((en, id_))
    return pairs, found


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
    category_names = sorted(categories)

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

    # --- shape, measured the same way the limitations page states it -------
    module_sizes = []
    for path in (SRC / "engrix").rglob("*.py"):
        if not path.is_file():
            continue
        module_sizes.append(
            (len(path.read_text(encoding="utf-8", errors="replace").splitlines()),
             str(path.relative_to(REPO)).replace("\\", "/"))
        )
    module_sizes.sort(reverse=True)

    function_spans = []
    for path in (SRC / "engrix").rglob("*.py"):
        if not path.is_file():
            continue
        rel = str(path.relative_to(REPO)).replace("\\", "/")
        try:
            tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
        except SyntaxError:
            continue
        stack = [(tree, "")]
        while stack:
            node, prefix = stack.pop()
            for child in ast.iter_child_nodes(node):
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    span = (child.end_lineno or child.lineno) - child.lineno + 1
                    function_spans.append((span, f"{rel}::{prefix}{child.name}", child.lineno))
                    stack.append((child, f"{prefix}{child.name}."))
                elif isinstance(child, ast.ClassDef):
                    stack.append((child, f"{prefix}{child.name}."))
    function_spans.sort(reverse=True)

    # --- error handling ----------------------------------------------------
    except_total = 0
    bare_except = 0
    except_silent = 0
    for path in (SRC / "engrix").rglob("*.py"):
        if not path.is_file():
            continue
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        for i, line in enumerate(lines):
            stripped = line.strip()
            if not stripped.startswith("except") or ":" not in stripped:
                continue
            except_total += 1
            if re.fullmatch(r"except\s*:", stripped):
                bare_except += 1
            window = "\n".join(lines[i:i + 6])
            if not re.search(
                r"log(ger)?\.|\.warning\(|\.error\(|\.exception\(|raise\b|warnings\.warn",
                window,
            ):
                except_silent += 1

    # --- the unimplemented claims ------------------------------------------
    contracts_src = (SRC / "engrix" / "subagent" / "contracts.py").read_text(
        encoding="utf-8", errors="replace")
    evidence_src = (SRC / "engrix" / "subagent" / "evidence.py").read_text(
        encoding="utf-8", errors="replace")
    report_form_src = (SRC / "engrix" / "subagent" / "report_form.py").read_text(
        encoding="utf-8", errors="replace")
    runner_src = (SRC / "engrix" / "subagent" / "runner.py").read_text(
        encoding="utf-8", errors="replace")
    loop_src = (SRC / "engrix" / "agent" / "loop.py").read_text(
        encoding="utf-8", errors="replace")
    divisions_src = (SRC / "engrix" / "tools" / "divisions.py").read_text(
        encoding="utf-8", errors="replace")
    tool_exec_src = (SRC / "engrix" / "agent" / "tool_exec.py").read_text(
        encoding="utf-8", errors="replace")
    terminal_src = (SRC / "engrix" / "tools" / "terminal" / "terminal_tools.py").read_text(
        encoding="utf-8", errors="replace")

    # A marker counts as "assigned" only when its name appears somewhere other
    # than the module that defines it. contracts.py holds the definition and the
    # __all__ export, so any appearance outside it is a real use.
    marker_uses = {}
    for name in ("MARKER_UNPROVEN", "MARKER_CLAIM_MISMATCH", "MARKER_NO_EVIDENCE"):
        marker_uses[name] = sum(
            len(re.findall(rf"\b{name}\b", text))
            for text in (evidence_src, report_form_src, runner_src)
        )

    # --- newly covered facts ----------------------------------------------
    result_markers = [
        literal for literal in (
            "MARKER_NO_EVIDENCE", "[UNVERIFIED-FAILED-VERIFY]", "[UNVERIFIED-READ-ONLY]"
        ) if literal in evidence_src
    ]

    cap_match = re.search(r"\bTOTAL_TIME_CAP_S\s*=\s*([\d_]+)", contracts_src)
    time_cap_s = int(cap_match.group(1).replace("_", "")) if cap_match else -1
    conc_match = re.search(
        r'os\.getenv\(\s*"SUBAGENT_MAX_CONCURRENT"\s*,\s*"(\d+)"', runner_src)
    subagent_max_concurrent = int(conc_match.group(1)) if conc_match else -1

    # COM Office tools exist in the engine.
    word_src = (SRC / "engrix" / "tools" / "documents" / "word_tools.py").read_text(
        encoding="utf-8", errors="replace")
    excel_src = (SRC / "engrix" / "tools" / "documents" / "excel_tools.py").read_text(
        encoding="utf-8", errors="replace")
    pptx_src = (SRC / "engrix" / "tools" / "documents" / "pptx_tools.py").read_text(
        encoding="utf-8", errors="replace")
    com_tools = {
        "word_edit": bool(re.search(r"\bdef\s+word_edit\s*\(", word_src)),
        "excel_edit": bool(re.search(r"\bdef\s+excel_edit\s*\(", excel_src)),
        "PowerPoint.Application": 'EnsureDispatch("PowerPoint.Application")' in pptx_src,
    }

    cfg = (SRC / "engrix" / "config.py").read_text(encoding="utf-8", errors="replace")
    server_has_no_auth = bool(re.search(r"This server has no[\s\"']*auth layer", cfg))

    # Cursor call sites outside the storage layer. The published figure counts
    # `with <expr>_cursor() as ...` in every module outside storage/ and outside
    # memory/. The memory/ layer importing the storage cursor is legal under the
    # declared chain (storage -> memory), so it is counted separately and is
    # not part of the published number.
    cursor_pattern = re.compile(r"with\s+[\w\.]*_cursor\(\)\s+as\s")
    cursor_sites_above_memory = 0
    cursor_sites_in_memory = 0
    db_cursor_sites = 0
    for py_path in (SRC / "engrix").rglob("*.py"):
        if not py_path.is_file():
            continue
        rel_py = py_path.relative_to(SRC / "engrix").as_posix()
        if rel_py.startswith("storage/"):
            continue
        py_text = py_path.read_text(encoding="utf-8", errors="replace")
        found = len(cursor_pattern.findall(py_text))
        if rel_py.startswith("memory/"):
            cursor_sites_in_memory += found
        else:
            cursor_sites_above_memory += found
        db_cursor_sites += len(re.findall(r"with\s+db\._cursor\(\)\s+as\s", py_text))

    all_py = "\n".join(
        p.read_text(encoding="utf-8", errors="replace")
        for p in (SRC / "engrix").rglob("*.py") if p.is_file()
    )
    pragma_user_version = len(re.findall(r"PRAGMA\s+user_version", all_py))

    sqlite_src = (SRC / "engrix" / "storage" / "sqlite.py").read_text(
        encoding="utf-8", errors="replace")
    lock_serialises_all = (
        "_db_write_lock" in sqlite_src
        and "serialisasi SEMUA" in sqlite_src
        and "cursor open" in sqlite_src
    )
    claims_model_authored = (
        "1 bullet = 1 klaim" in sqlite_src
        and "berhenti ditulis sejak PR-2" in sqlite_src
    )

    return {
        "max_module_lines": module_sizes[0][0],
        "max_module_path": module_sizes[0][1],
        "modules_over_400": sum(1 for n, _ in module_sizes if n > 400),
        "modules_over_800": sum(1 for n, _ in module_sizes if n > 800),
        "max_function_span": function_spans[0][0],
        "max_function_qualname": function_spans[0][1],
        "max_function_start": function_spans[0][2],
        "functions_over_200": sum(1 for s, _, _ in function_spans if s > 200),
        "test_all_files": len(test_paths) + len(
            list((REPO / "backend" / "tests").rglob("test_*.py"))
        ),
        "test_all_loc": test_loc + sum(
            len(p.read_text(encoding="utf-8", errors="replace").splitlines())
            for p in (REPO / "backend" / "tests").rglob("test_*.py")
        ),
        "except_total": except_total,
        "bare_except": bare_except,
        "except_silent": except_silent,
        "marker_uses": marker_uses,
        "result_markers": result_markers,
        "time_cap_s": time_cap_s,
        "subagent_max_concurrent": subagent_max_concurrent,
        "category_names": category_names,
        "com_tools": com_tools,
        "server_has_no_auth": server_has_no_auth,
        "db_cursor_sites": db_cursor_sites,
        "cursor_sites_above_memory": cursor_sites_above_memory,
        "cursor_sites_in_memory": cursor_sites_in_memory,
        "pragma_user_version": pragma_user_version,
        "lock_serialises_all": lock_serialises_all,
        "claims_model_authored": claims_model_authored,
        "time_cap_in_loop": len(re.findall(r"TIME_CAP", loop_src)),
        "tool_exec_redacts": "redact" in tool_exec_src,
        "audit_command_sites": terminal_src.count("command={command!r}"),
        "fence_emitters": len(
            re.findall(r"BEGIN EXTERNAL CONTENT",
                       "\n".join(p.read_text(encoding="utf-8", errors="replace")
                                 for p in (SRC / "engrix").rglob("*.py") if p.is_file()))
        ),
        "publish_artifact_is_write_tool": "publish_artifact" in divisions_src.split(
            "EXEC_MUTATING_TOOL_NAMES")[0],
        "deliver_file_is_write_tool": "deliver_file" in divisions_src.split(
            "EXEC_MUTATING_TOOL_NAMES")[0],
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
    if key in ("subdomain_sizes", "division_names", "category_names", "result_markers"):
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
for label, needle in [
    ("backend lines", f"{M['backend_loc']:,} lines of Python"),
    ("backend files", f"across {M['backend_files']} files"),
    ("frontend lines", f"{M['frontend_loc']:,} lines of TypeScript and CSS"),
    ("frontend files", f"across {M['frontend_files']} files"),
    ("test lines", f"{M['test_all_loc']:,} lines across {M['test_all_files']} test files"),
]:
    check(f"README states measured {label}", needle in readme, f"expected '{needle}'")

# --- docs/reference/{en,id}/tool-system.md ------------------------------
ts_en = read("docs/reference/en/tool-system.md")
check("en tool-system always-on matches registry", f"| {M['always_on']} |" in ts_en,
      f"expected '| {M['always_on']} |'")
check("en tool-system categories matches registry", f"| {M['categories']} |" in ts_en,
      f"expected '| {M['categories']} |'")
check("en tool-system subdomains matches registry", f"| {M['subdomains']} |" in ts_en,
      f"expected '| {M['subdomains']} |'")
check("en tool-system says arithmetic closes", "closes exactly" in ts_en)

ts_id = read("docs/reference/id/sistem-tool.md")
check("id tool-system always-on matches registry", f"| {M['always_on']} |" in ts_id,
      f"expected '| {M['always_on']} |'")
check("id tool-system categories matches registry", f"| {M['categories']} |" in ts_id,
      f"expected '| {M['categories']} |'")
check("id tool-system subdomains matches registry", f"| {M['subdomains']} |" in ts_id,
      f"expected '| {M['subdomains']} |'")

# The subdomain breakdown is quoted per parent; every pair must match the live
# registry, so adding or shrinking a subdomain set turns this red instead of
# silently ageing into fiction.
for doc_rel, text in (("docs/reference/en/tool-system.md", ts_en),
                      ("docs/reference/id/sistem-tool.md", ts_id)):
    missing = [f"`{name}` ({size})" for name, size in M["subdomain_sizes"].items()
               if f"`{name}` ({size})" not in text]
    check(f"{doc_rel} lists every subdomain parent with its live size", not missing,
          f"not found: {missing}")

# --- system-shape diagrams cite the drawer count ------------------------
for doc_rel in ("docs/explanation/en/system-shape.md", "docs/explanation/id/bentuk-sistem.md"):
    text = read(doc_rel)
    check(f"{doc_rel} drawer count in diagram matches registry",
          f"tools/ {M['categories']} " in text,
          f"expected 'tools/ {M['categories']} '")

# --- roadmap ------------------------------------------------------------
rm_en = read("docs/reference/en/roadmap.md")
check("en roadmap main.py line count matches source",
      f"`main.py` is {M['main_lines']} lines" in rm_en,
      f"expected 'main.py is {M['main_lines']} lines'")
check("en roadmap route decorator count matches source",
      f"{M['route_decorators']} route handlers" in rm_en,
      f"expected '{M['route_decorators']} route handlers'")
check("en roadmap route module count matches source",
      f"{M['route_modules']} domain modules" in rm_en,
      f"expected '{M['route_modules']} domain modules'")

rm_id = read("docs/reference/id/roadmap.md")
# Indonesian prose keeps the English identifier and uses "adalah"/"baris" and
# an unprefixed numeral, so the needle differs from the English one on purpose.
check("id roadmap main.py line count matches source",
      f"`main.py` adalah {M['main_lines']} baris" in rm_id,
      f"expected 'main.py adalah {M['main_lines']} baris'")
check("id roadmap route decorator count matches source",
      f"{M['route_decorators']} handler rute" in rm_id,
      f"expected '{M['route_decorators']} handler rute'")
check("id roadmap route module count matches source",
      f"{M['route_modules']} modul domain" in rm_id,
      f"expected '{M['route_modules']} modul domain'")

# A portfolio must not quote a CI number it cannot keep current. The pass count
# belongs to the engine repository's own suite, not to this document.
volatile = re.findall(r"\d+ passed", rm_en + rm_id)
check("roadmap quotes no volatile pytest pass count", not volatile,
      f"found {volatile}")

# --- subagent docs ------------------------------------------------------
sa_en = read("docs/explanation/en/sub-agent-model.md")
check("en subagents names the evidence module", "evidence.py" in sa_en)
missing_div = [d for d in M["division_names"] if f"`{d}`" not in sa_en]
check("en subagents lists every live division", not missing_div,
      f"not found: {missing_div}")
sa_id = read("docs/explanation/id/model-sub-agent.md")
check("id subagents names the evidence module", "evidence.py" in sa_id)
missing_div_id = [d for d in M["division_names"] if f"`{d}`" not in sa_id]
check("id subagents lists every live division", not missing_div_id,
      f"not found: {missing_div_id}")

# --- flow docs must name real modules -----------------------------------
flow_en = read("docs/explanation/en/turn-flow.md")
for module in ["transport/routes/realtime.py", "app/conversation.py", "agent/loop.py",
               "agent/tool_exec.py", "memory/history.py", "personality/prompts/main_prompt.py"]:
    check(f"en flow names {module}", module in flow_en)
flow_id = read("docs/explanation/id/alur-satu-turn.md")
for module in ["transport/routes/realtime.py", "app/conversation.py", "agent/loop.py",
               "agent/tool_exec.py", "memory/history.py", "personality/prompts/main_prompt.py"]:
    check(f"id flow names {module}", module in flow_id)

print()
print("=== every engine module named in the flow page must exist ===")
# Only engine-relative paths count (agent/loop.py, memory/history.py, ...).
# Scripts of THIS repository (scripts/verify_docs_claims.py) live in the docs
# repo, not in the engine -- matching them here was a false positive.
ENGINE_PATH = re.compile(r"`((?:agent|app|memory|personality|storage|tools|transport|subagent|publication|evaluation|routing|curation|formatting|bootstrap|ml)/[a-z_/]+\.py)`")
for doc_rel in ("docs/explanation/en/turn-flow.md", "docs/explanation/id/alur-satu-turn.md"):
    text = read(doc_rel)
    for module in sorted(set(ENGINE_PATH.findall(text))):
        exists = (SRC / "engrix" / module).is_file()
        check(f"{doc_rel} :: {module} exists in engine", exists, f"missing {(SRC / 'engrix' / module)}")

print()
print("=== safety claims must match the code that enforces them ===")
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


def heading_levels(text):
    return [len(re.findall(rf"^{'#' * n} ", text, re.M)) for n in (1, 2, 3)]


for en_rel, id_rel in PAGE_PAIRS:
    en_path, id_path = DOCS / en_rel, DOCS / id_rel
    if not en_path.is_file():
        check(f"{en_rel} exists", False, "missing")
        continue
    if not id_path.is_file():
        check(f"{id_rel} exists", False, "missing")
        continue
    en_text = en_path.read_text(encoding="utf-8-sig")
    id_text = id_path.read_text(encoding="utf-8-sig")
    en_levels, id_levels = heading_levels(en_text), heading_levels(id_text)
    # Total count alone is too weak: deleting one heading and adding another
    # elsewhere keeps the total identical while the structure diverges. Compare
    # the level distribution (#, ##, ###) instead -- it catches both a missing
    # section and a section demoted/promoted by accident.
    check(f"heading parity {en_rel.split('/')[-1]}",
          en_levels == id_levels,
          f"en={en_levels} id={id_levels} (h1,h2,h3)")

adr_pairs, adr_found = discover_adr_pairs()
check("ADR directory scan finds the same number set in both languages",
      set(adr_found["en"]) == set(adr_found["id"]),
      f"en={sorted(adr_found['en'])} id={sorted(adr_found['id'])}")
for en_path, id_path in adr_pairs:
    number = re.search(r"ADR-\d{4}", en_path.name).group(0)
    en_levels = heading_levels(en_path.read_text(encoding="utf-8-sig"))
    id_levels = heading_levels(id_path.read_text(encoding="utf-8-sig"))
    check(f"heading parity {number}", en_levels == id_levels,
          f"en={en_levels} id={id_levels} (h1,h2,h3)")

print()
print("=== the limitations page must match the code it criticises ===")
kl_en = read("docs/reference/en/known-limitations.md")
kl_id = read("docs/reference/id/keterbatasan-yang-diketahui.md")

check("limitations page states measured max module lines",
      f"{M['max_module_lines']:,} lines" in kl_en,
      f"expected '{M['max_module_lines']:,} lines'")
check("limitations page states measured modules over 400",
      f"| Modules over 400 lines | {M['modules_over_400']} |" in kl_en,
      f"expected '{M['modules_over_400']}'")
check("limitations page states measured modules over 800",
      f"| Modules over 800 lines | {M['modules_over_800']} |" in kl_en,
      f"expected '{M['modules_over_800']}'")
check("limitations page states measured functions over 200",
      f"| Functions over 200 lines | {M['functions_over_200']} |" in kl_en,
      f"expected '{M['functions_over_200']}'")
check("limitations page states measured max function span",
      f"{M['max_function_span']:,} lines" in kl_en,
      f"expected '{M['max_function_span']:,} lines'")
check("limitations page states measured backend files",
      f"| Backend Python files | {M['backend_files']} |" in kl_en,
      f"expected '{M['backend_files']}'")
check("limitations page states measured backend lines",
      f"| Backend lines | {M['backend_loc']:,} |" in kl_en,
      f"expected '{M['backend_loc']:,}'")
check("limitations page states measured test files",
      f"| Test files | {M['test_all_files']} |" in kl_en,
      f"expected '{M['test_all_files']}'")
check("limitations page states measured test lines",
      f"| Test lines | {M['test_all_loc']:,} |" in kl_en,
      f"expected '{M['test_all_loc']:,}'")
check("limitations page states measured except total",
      f"{M['except_total']:,} `except` clauses" in kl_en,
      f"expected '{M['except_total']:,} except clauses'")
check("limitations page states measured silent except count",
      f"{M['except_silent']:,} are followed by no log call" in kl_en,
      f"expected '{M['except_silent']:,} are followed by no log call'")
check("limitations page still correct that there are zero bare excepts",
      M["bare_except"] == 0,
      f"bare excepts now exist: {M['bare_except']} -- the page says there are none")

# Claim 1: only one of three evidence markers is ever assigned.
check("limitations page still correct that MARKER_UNPROVEN is never assigned",
      M["marker_uses"]["MARKER_UNPROVEN"] == 0,
      f"MARKER_UNPROVEN is now assigned ({M['marker_uses']['MARKER_UNPROVEN']} uses)")
check("limitations page still correct that MARKER_CLAIM_MISMATCH is never assigned",
      M["marker_uses"]["MARKER_CLAIM_MISMATCH"] == 0,
      f"MARKER_CLAIM_MISMATCH is now assigned ({M['marker_uses']['MARKER_CLAIM_MISMATCH']} uses)")
check("limitations page correct that MARKER_NO_EVIDENCE is the one in use",
      M["marker_uses"]["MARKER_NO_EVIDENCE"] > 0,
      "MARKER_NO_EVIDENCE is no longer assigned -- the page says it is the only one")

# Claim 2: TIME_CAP cannot be emitted by the main loop.
check("limitations page still correct that TIME_CAP is absent from loop.py",
      M["time_cap_in_loop"] == 0,
      f"TIME_CAP now appears {M['time_cap_in_loop']}x in loop.py")

# Claim 3: the external-content fence has exactly one occurrence, the prompt.
check("limitations page still correct that nothing emits the external fence",
      M["fence_emitters"] == 1,
      f"fence marker now appears {M['fence_emitters']}x (page says only the prompt line)")

# Claim 4: publish_artifact / deliver_file are not classified as write tools.
check("limitations page still correct that publish_artifact is not a write tool",
      not M["publish_artifact_is_write_tool"],
      "publish_artifact is now in WRITE_TOOL_NAMES -- the page says it is not")
check("limitations page still correct that deliver_file is not a write tool",
      not M["deliver_file_is_write_tool"],
      "deliver_file is now in WRITE_TOOL_NAMES -- the page says it is not")

# Claim 5: tool_exec does not redact before persisting.
check("limitations page still correct that tool_exec does not redact",
      not M["tool_exec_redacts"],
      "tool_exec now mentions redact -- the page says it does not")

# Claim 6: the audit log writes raw commands.
check("limitations page still correct that the audit log writes raw commands",
      M["audit_command_sites"] > 0,
      "the raw command log sites are gone -- the page says they exist")


def id_num(value: int) -> str:
    return f"{value:,}".replace(",", ".")


check("id limitations page states measured max module lines",
      f"{id_num(M['max_module_lines'])} baris" in kl_id,
      f"expected '{id_num(M['max_module_lines'])} baris'")
check("id limitations page states measured backend lines",
      f"{id_num(M['backend_loc'])}" in kl_id,
      f"expected '{id_num(M['backend_loc'])}'")
check("id limitations page still correct that TIME_CAP is absent",
      "nol kali di `agent/loop.py`" in kl_id)

print()
print("=== the roadmap must not promise dates ===")
date_hits = []
for doc_rel in ("docs/reference/en/roadmap.md", "docs/reference/id/roadmap.md"):
    text = read(doc_rel)
    for match in re.findall(
        r"\b(?:Q[1-4]|Januari|Februari|Maret|April|Mei|Juni|Juli|Agustus|"
        r"September|Oktober|November|Desember|January|February|March|April|"
        r"May|June|July|August|September|October|November|December)\s+20\d\d\b",
        text,
    ):
        date_hits.append(f"{doc_rel} :: {match}")
check("roadmap carries no delivery dates", not date_hits, "; ".join(date_hits[:5]))

print()
print("=== the epistemic page must match the scorer it describes ===")
ep_en = read("docs/explanation/en/epistemic-limits.md")
ep_id = read("docs/explanation/id/batas-epistemik.md")
epistemic_src = (SRC / "engrix" / "agent" / "epistemic.py").read_text(
    encoding="utf-8", errors="replace")
claim_card_src = (SRC / "engrix" / "agent" / "claim_card.py").read_text(
    encoding="utf-8", errors="replace")

check("epistemic page names the scoring function", "_score_agreement()" in ep_en)
check("epistemic page names the classifier", "build_claim_cards()" in ep_en)
check("epistemic page still correct that stale is never assigned",
      'label = "stale"' not in epistemic_src,
      "stale is now assigned -- the page says it is not")
check("epistemic page describes the real independence test",
      "len(unique_domains) >= 2" in epistemic_src and "hostname" in ep_en.lower())
for cls in ("primary", "kb", "secondary", "unknown"):
    check(f"epistemic page source class {cls} exists in classifier",
          f'source_class = "{cls}"' in claim_card_src,
          f'missing source_class = "{cls}"')
check("id epistemic page names the scoring function", "_score_agreement()" in ep_id)

print()
print("=== newly documented engine facts ===")
# a) three sub-agent result markers, measured from evidence.py
check("engine emits three sub-agent result markers",
      len(M["result_markers"]) == 3,
      f"found {M['result_markers']}")
for doc_rel in ("docs/explanation/en/sub-agent-model.md", "docs/explanation/id/model-sub-agent.md"):
    text = read(doc_rel)
    missing = [marker for marker in M["result_markers"] if marker not in text]
    check(f"{doc_rel} names all three result markers", not missing,
          f"not found: {missing}")
    count_ok = bool(re.search(
        r"(?:three|3)\s+(?:result\s+)?(?:markers|prefixes)|"
        r"(?:tiga|3)\s+(?:penanda|prefiks|awalan)", text, re.I))
    check(f"{doc_rel} states the marker count of three", count_ok,
          "no 'three markers' / 'tiga penanda' statement")

# b) the 7200s time cap and the 50-child concurrency default
cap_forms = (str(M["time_cap_s"]), f"{M['time_cap_s']:,}", f"{M['time_cap_s']:,}".replace(",", "."))
for doc_rel in ("docs/explanation/en/sub-agent-model.md", "docs/explanation/id/model-sub-agent.md"):
    text = read(doc_rel)
    check(f"{doc_rel} states TOTAL_TIME_CAP_S = {M['time_cap_s']}",
          any(form in text for form in cap_forms),
          f"expected one of {cap_forms}")
    check(f"{doc_rel} states SUBAGENT_MAX_CONCURRENT default {M['subagent_max_concurrent']}",
          "SUBAGENT_MAX_CONCURRENT" in text
          and re.search(rf"\b{M['subagent_max_concurrent']}\b", text) is not None,
          f"expected the identifier and {M['subagent_max_concurrent']}")

# c) the reference page lists all 27 category names
for doc_rel in ("docs/reference/en/tool-system.md", "docs/reference/id/sistem-tool.md"):
    text = read(doc_rel)
    missing = [name for name in M["category_names"]
               if not re.search(rf"(?<![\w-]){re.escape(name)}(?![\w-])", text)]
    check(f"{doc_rel} lists all {M['categories']} category names", not missing,
          f"not found: {missing}")

# d) COM Office tools exist and the roadmap does not call them unstarted
check("engine defines word_edit", M["com_tools"]["word_edit"])
check("engine defines excel_edit", M["com_tools"]["excel_edit"])
check("engine drives PowerPoint through COM", M["com_tools"]["PowerPoint.Application"])
for doc_rel in ("docs/reference/en/roadmap.md", "docs/reference/id/roadmap.md"):
    text = read(doc_rel)
    bad = re.search(r"(?is)COM\s+Office.{0,160}(?:Not started|Belum mulai)", text)
    check(f"{doc_rel} does not call COM Office unstarted", bad is None,
          f"matched {bad.group(0)[:90]!r}" if bad else "")

# e) the server has no auth layer and the published pages say so
check("engine config states the server has no auth layer", M["server_has_no_auth"])
for doc_rel in ("README.md", "docs/reference/en/known-limitations.md",
                "docs/reference/id/keterbatasan-yang-diketahui.md"):
    text = read(doc_rel)
    check(f"{doc_rel} states the server has no auth layer",
          bool(re.search(r"(?i)no auth|tanpa autentikasi|tidak punya autentikasi", text)))

# f) cursor call sites above the memory layer match the published pages
check("cursor call sites measured above the memory layer",
      M["cursor_sites_above_memory"] > 0,
      f"measured {M['cursor_sites_above_memory']}")
check("db._cursor() facade sites measured",
      M["db_cursor_sites"] > 0,
      f"measured {M['db_cursor_sites']}")
for doc_rel in ("docs/reference/en/known-limitations.md",
                "docs/reference/id/keterbatasan-yang-diketahui.md",
                "docs/decisions/en/ADR-0005-dual-storage.md",
                "docs/decisions/id/ADR-0005-dua-engine-storage.md"):
    text = read(doc_rel)
    check(f"{doc_rel} states the measured cursor count above the memory layer",
          "_cursor" in text
          and re.search(rf"\b{M['cursor_sites_above_memory']}\b", text) is not None,
          f"expected '_cursor' and {M['cursor_sites_above_memory']}")

# g) no PRAGMA user_version, and no schema-versioning claim in the docs
check("engine has no PRAGMA user_version", M["pragma_user_version"] == 0,
      f"found {M['pragma_user_version']}")
for doc_rel in ("README.md", "docs/reference/en/known-limitations.md",
                "docs/reference/id/keterbatasan-yang-diketahui.md"):
    text = read(doc_rel)
    # A negation such as "No schema version counter" is a correct statement
    # that the feature does NOT exist; only an affirmative claim is stale.
    bad = None
    for match in re.finditer(
        r"(?i)PRAGMA\s+user_version|user_version|schema\s+version|versi\s+skema", text
    ):
        prefix = text[max(0, match.start() - 30):match.start()]
        if re.search(r"(?i)\b(?:no|not|without|tidak|tanpa)\b[\s`'\"]*$", prefix):
            continue
        bad = match
        break
    check(f"{doc_rel} does not claim schema versioning", bad is None,
          f"matched {bad.group(0)!r}" if bad else "")

# h) the in-process lock serialises reads as well as writes
check("engine lock serialises every _cursor() path", M["lock_serialises_all"],
      "lock/_cursor comment not found in sqlite.py")
serial_re = re.compile(
    r"(?is)(?:serialis|serializ).{0,140}(?:read|write|baca|tulis)|"
    r"(?:read|write|baca|tulis).{0,140}(?:serialis|serializ)")
for doc_rel in ("docs/reference/en/known-limitations.md",
                "docs/reference/id/keterbatasan-yang-diketahui.md"):
    check(f"{doc_rel} states the lock serialises reads and writes",
          bool(serial_re.search(read(doc_rel))))

# i) the claims store is model-authored, not mechanically extracted
check("engine claims store is model-authored", M["claims_model_authored"],
      "model-authored claim markers not found in sqlite.py")
mechanical_re = re.compile(
    r"(?is)(?:facts|fakta).{0,80}(?:only|hanya).{0,60}(?:mechanically|mekanis)|"
    r"(?:mechanical extraction|ekstraksi mekanis)")
for doc_rel in ("docs/explanation/en/layered-memory.md", "docs/explanation/id/memory-berlapis.md"):
    text = read(doc_rel)
    check(f"{doc_rel} does not say facts are only mechanically extracted",
          mechanical_re.search(text) is None,
          "found a mechanical-extraction claim")

print()
print("=== no dead internal links or images ===")
FENCED_BLOCK = re.compile(r"(?ms)^[ \t]*```.*?^[ \t]*```[ \t]*$")
dead = []
for path in published_docs():
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    # Links inside fenced code blocks are examples, not rendered links.
    text = FENCED_BLOCK.sub("", text)
    for link in re.findall(r"\]\(([^)#][^)]*?)\)", text):
        if link.startswith(("http://", "https://", "mailto:")):
            continue
        target = (path.parent / link).resolve()
        if not target.exists():
            dead.append(f"{path.relative_to(DOCS)} -> {link}")
check("every relative link resolves", not dead, "; ".join(dead[:6]))

print()
print("=== no stale numbers anywhere in docs ===")
# Anchored regexes: the new layout legitimately contains strings such as
# "docs/reference/en/roadmap.md" and "ADR-0001-one-process-architecture.md",
# so bare old stems would produce false positives. A negative lookbehind keeps
# the needles tied to the pre-restructure paths only.
STALE = [
    r"459", r"440 categorized", r"18 always-on", r"22 categories", r"22 kategori",
    r"22 drawers", r"22 laci", r"26 categories", r"26 kategori", r"26 drawers",
    r"26 laci", r"13 layers", r"2\.394", r"43 route", r"120 passed",
    r"repo-structure\.png", r"ui-panel", r"ui-bubble", r"ui-full", r"demo-preview\.jpg",
    r"(?<![/\w-])en/decisions/", r"(?<![/\w-])id/decisions/",
    r"(?<![/\w-])en/architecture/", r"(?<![/\w-])id/architecture/",
    r"(?<![/\w-])en/roadmap\.md", r"(?<![/\w-])id/roadmap\.md",
]
for stem in (
    "001-one-process-architecture", "002-drawer-tool-system", "003-explicit-tool-registry",
    "004-provider-config-as-yaml", "005-dual-storage", "006-compression-keeps-the-core",
    "007-one-way-layering", "008-four-surfaces-one-build", "009-subagent-evidence",
):
    # The new file is ADR-0001-<stem>.md: a digit precedes the stem there.
    STALE.append(rf"(?<![0-9A-Za-z]){stem}")

# The CHANGELOG is a history ledger: it legitimately records the old paths
# in its "Changed" entry. Only the published pages and README are held to the
# current layout.
STALE_PATH_NEEDLES = [n for n in STALE if "decisions/" in n or "architecture/" in n
                      or "roadmap" in n or "one-process" in n or "drawer-tool" in n
                      or "explicit-tool" in n or "provider-config" in n
                      or "dual-storage" in n or "compression-keeps" in n
                      or "one-way-layer" in n or "four-surfaces" in n
                      or "subagent-evidence" in n]
hits = []
for path in published_docs():
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    for needle in STALE:
        if path.name == "CHANGELOG.md" and needle in STALE_PATH_NEEDLES:
            continue
        if re.search(needle, text):
            hits.append(f"{path.relative_to(DOCS)} :: {needle}")
check("no stale numbers, assets, or pre-restructure paths", not hits, "; ".join(hits[:6]))

print()
print(f"checks={checks} passed={checks - len(fails)} failed={len(fails)}")
print("RESULT:", "ALL CLAIMS MATCH" if not fails else "STALE CLAIMS FOUND")
sys.exit(1 if fails else 0)
