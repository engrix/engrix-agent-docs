# -*- coding: utf-8 -*-
"""Engine-free structural gate for the documentation repository.

Run in CI on every pull request: no private engine checkout, no secrets, no
third-party packages. It enforces the review checklist in docs/DOCS-STANDARD.md.

Usage
-----
    python scripts/check_docs_structure.py

Exit code 0 = clean, 1 = at least one structural failure.
"""
import os
import re
import sys
from collections import Counter
from pathlib import Path

DOCS_ROOT = Path(__file__).resolve().parents[1]
DOCS = DOCS_ROOT / "docs"

checks = 0
fails = []


def check(label, ok, detail=""):
    global checks
    checks += 1
    if ok:
        print(f"OK    {label}")
    else:
        print(f"FAIL  {label}  {detail}")
        fails.append(label)


def rel(path):
    try:
        return path.relative_to(DOCS_ROOT).as_posix()
    except ValueError:
        return str(path)


def read(path):
    return path.read_text(encoding="utf-8-sig", errors="replace")


def published_docs():
    for path in sorted(DOCS_ROOT.rglob("*.md")):
        if ".git" in path.parts:
            continue
        yield path


FENCE_RE = re.compile(r"(?ms)^[ \t]*```.*?^[ \t]*```[ \t]*$")


def strip_code(text):
    """Blank fenced blocks and inline code so placeholders inside code are ignored."""
    text = FENCE_RE.sub("", text)
    text = re.sub(r"`[^`\n]*`", "", text)
    return text


# Conventional root files that are not docs-published kebab-case entries.
CONVENTIONAL = {
    "README.md", "LICENSE", "CHANGELOG.md", "DOCS-STANDARD.md",
    "CODE_OF_CONDUCT.md", "CONTRIBUTING.md", "SECURITY.md",
}


def heading_lines(text):
    out = []
    in_fence = False
    for i, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        match = re.match(r"^(#{1,6})\s+(.*?)\s*$", line)
        if match:
            out.append((i, len(match.group(1)), match.group(2)))
    return out


def slugify(title):
    """GitHub-style heading slug: lowercase, spaces to hyphens, drop punctuation."""
    title = re.sub(r"`([^`]*)`", r"\1", title)
    title = title.strip().lower()
    title = re.sub(r"[\.,:()\"'?!!]", "", title)
    title = re.sub(r"[\[\]{}*_|/<>=+~^&%$#@;\u2013\u2014\u2192\u2190\u21d2]", "", title)
    # Each remaining whitespace character becomes one hyphen; do not collapse
    # runs, because GitHub keeps the double hyphen around a removed em dash.
    return title.replace(" ", "-")


def anchors(text):
    return {slugify(title) for _, _, title in heading_lines(text)}


def markdown_links(text):
    """Yield (line, target, fragment) for every rendered inline markdown link.

    Links inside fenced code blocks are examples, not rendered links, so they
    are skipped the way a renderer skips them.
    """
    in_fence = False
    for i, line in enumerate(text.splitlines(), 1):
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        for match in re.finditer(r"!?\[[^\]]*\]\(([^)]+)\)", line):
            raw = match.group(1).strip()
            if raw.startswith("<") and ">" in raw:
                raw = raw[1:raw.index(">")]
            raw = raw.split(" ", 1)[0]
            if "#" in raw:
                target, fragment = raw.split("#", 1)
            else:
                target, fragment = raw, ""
            yield i, target, fragment


def resolve_link(source, target):
    if not target:
        return source
    decoded = target.replace("%20", " ")
    candidate = (source.parent / decoded).resolve()
    if candidate.exists():
        return candidate
    if candidate.suffix == "" and candidate.with_suffix(".md").is_file():
        return candidate.with_suffix(".md")
    if (candidate / "README.md").is_file():
        return candidate / "README.md"
    return None


docs = list(published_docs())

# 1 & 2 — link targets and fragments
broken = []
bad_fragments = []
for path in docs:
    # Fenced code blocks contain example documents with links that are not
    # real navigation targets; scan only the prose.
    text = FENCE_RE.sub("", read(path))
    anchor_map = {}
    for line, target, fragment in markdown_links(text):
        if target.startswith(("http://", "https://", "mailto:")):
            continue
        dest = resolve_link(path, target)
        if dest is None:
            broken.append(f"{rel(path)}:{line} -> {target}")
            continue
        if not fragment:
            continue
        if dest.suffix.lower() not in (".md", ""):
            continue
        if dest not in anchor_map:
            anchor_map[dest] = anchors(read(dest))
        if fragment.lower() not in anchor_map[dest]:
            bad_fragments.append(f"{rel(path)}:{line} -> {target}#{fragment}")
check("all relative links resolve", not broken, "; ".join(broken[:8]))
check("all link fragments match a heading", not bad_fragments, "; ".join(bad_fragments[:8]))

# 3 — no leftover placeholders
placeholders = []
for path in docs:
    for i, line in enumerate(strip_code(read(path)).splitlines(), 1):
        for needle in ("[ISI", "TODO", "FIXME", "coming soon", "TBD"):
            if needle.lower() in line.lower():
                placeholders.append(f"{rel(path)}:{i} :: {needle}")
        for match in re.finditer(r"<[^<>\n]+>", line):
            token = match.group(0)
            if re.match(r"<\/?[A-Z][A-Z0-9_ -]*>", token):
                placeholders.append(f"{rel(path)}:{i} :: {token}")
check("no leftover placeholders", not placeholders, "; ".join(placeholders[:8]))

# 4 & 5 — ADR shape and numbering
DECISION_DIRS = [DOCS / "decisions" / lang for lang in ("en", "id")]
REQUIRED_SECTIONS = [
    ("Status", "Status"), ("Date", "Tanggal"), ("Decided by", "Keputusan oleh"),
    ("Context", "Konteks"), ("Options considered", "Opsi yang dipertimbangkan"),
    ("Decision", "Keputusan"), ("Consequences", "Konsekuensi"),
    ("See also", "Lihat juga"),
]
adr_problems = []
adr_numbers = {}
for folder in DECISION_DIRS:
    lang = folder.name  # "en" or "id"
    numbers = []
    if not folder.is_dir():
        adr_problems.append(f"missing directory {rel(folder)}")
        adr_numbers[lang] = set()
        continue
    for path in sorted(folder.glob("*.md")):
        text = read(path)
        heads = heading_lines(text)
        h1 = [title for _, level, title in heads if level == 1]
        number_match = re.search(r"ADR-\d{4}", path.name)
        if not number_match:
            adr_problems.append(f"{rel(path)} :: filename has no ADR-NNNN")
            continue
        number = number_match.group(0)
        numbers.append(number)
        if len(h1) != 1 or not re.match(r"^ADR-\d{4}", h1[0]):
            adr_problems.append(f"{rel(path)} :: H1 must be exactly one ADR-NNNN heading")
        plain = strip_code(text)
        for wanted in (s[0] if lang == "en" else s[1] for s in REQUIRED_SECTIONS):
            # Sections may be a heading (## Status) or a bold field (**Status:**).
            if not re.search(rf"(?im)^(?:#+\s+|\*\*){re.escape(wanted)}(?:\*\*)?\b", plain):
                adr_problems.append(f"{rel(path)} :: missing section {wanted}")
        good = ("Better" if lang == "en" else "Jadi lebih baik")
        bad = ("Worse" if lang == "en" else "Jadi lebih sulit")
        if not re.search(rf"(?im)^(?:#+\s+|\*\*){re.escape(good)}\b", plain):
            adr_problems.append(f"{rel(path)} :: missing {good}")
        if not re.search(rf"(?im)^(?:#+\s+|\*\*){re.escape(bad)}\b", plain):
            adr_problems.append(f"{rel(path)} :: missing {bad}")
        if not re.fullmatch(r"ADR-\d{4}-[a-z0-9-]+\.md", path.name):
            adr_problems.append(f"{rel(path)} :: filename is not ADR-NNNN-kebab-title.md")
    dupes = [n for n, c in Counter(numbers).items() if c > 1]
    if dupes:
        adr_problems.append(f"{lang} duplicate ADR numbers: {dupes}")
    ordered = sorted(int(n[4:]) for n in numbers)
    if ordered != list(range(1, len(ordered) + 1)):
        adr_problems.append(f"{lang} ADR numbers not sequential from 1: {ordered}")
    adr_numbers[lang] = set(numbers)
check("ADR files have one H1 and all required sections", not adr_problems,
      "; ".join(adr_problems[:8]))
check("ADR numbering is sequential and matched across languages",
      adr_numbers.get("en") == adr_numbers.get("id"),
      f"en={sorted(adr_numbers.get('en', []))} id={sorted(adr_numbers.get('id', []))}")

# 6 — per-type file sets and per-pair heading structure parity
TYPES = ("tutorials", "how-to", "reference", "explanation", "decisions")
parity_problems = []

# The map is the authority on which documents pair up: every entry links the
# Indonesian and the English edition of the same document.
INDEX = DOCS / "index.md"
PAIRS = []
if INDEX.is_file():
    for line in read(INDEX).splitlines():
        targets = re.findall(r"\]\(([^)]+)\)", line)
        id_target = next((t for t in targets if "/id/" in t), None)
        en_target = next((t for t in targets if "/en/" in t), None)
        if id_target and en_target:
            PAIRS.append((en_target, id_target))

for kind in TYPES:
    en_root = DOCS / kind / "en"
    id_root = DOCS / kind / "id"
    for root in (en_root, id_root):
        if root.is_dir() and not any(root.iterdir()):
            parity_problems.append(f"empty directory {rel(root)}")
    if not en_root.is_dir() or not id_root.is_dir():
        parity_problems.append(f"missing tree for {kind}")
        continue

    en_paths = sorted(en_root.glob("*.md"))
    id_paths = sorted(id_root.glob("*.md"))
    if kind == "decisions":
        en_nums = {m.group(0) for p in en_paths for m in [re.search(r"ADR-\d{4}", p.name)] if m}
        id_nums = {m.group(0) for p in id_paths for m in [re.search(r"ADR-\d{4}", p.name)] if m}
        if en_nums != id_nums:
            parity_problems.append(f"decisions: ADR sets differ en={sorted(en_nums)} id={sorted(id_nums)}")
    elif len(en_paths) != len(id_paths):
        parity_problems.append(f"{kind}: file count differs en={len(en_paths)} id={len(id_paths)}")

    def shape(path):
        return tuple(level for _, level, _ in heading_lines(read(path)))

    for en_target, id_target in PAIRS:
        if not en_target.startswith(kind + "/en/") or not id_target.startswith(kind + "/id/"):
            continue
        en_path, id_path = DOCS / en_target, DOCS / id_target
        if not en_path.exists() or not id_path.exists():
            parity_problems.append(f"{kind}: paired file missing: {en_target} / {id_target}")
            continue
        if shape(en_path) != shape(id_path):
            parity_problems.append(f"{kind}: heading structure differs for {en_target}")
check("en/id have the same files and heading structure per type", not parity_problems,
      "; ".join(parity_problems[:8]))

# 7 — the same published facts in both language editions
NUMBER_RE = re.compile(r"(?<![\w.])\d[\d.,_]*(?![\w.])")
ADR_REF_RE = re.compile(r"ADR-\d{4}")
LINK_TARGET_RE = re.compile(r"\]\([^)]*\)")


def facts(text):
    """Numeric values published as prose.

    Inline code, fenced blocks, link targets and ADR numbers hold identifiers
    and citations rather than published facts, so they are excluded. Thousands
    separators are normalised, so `124,485` and `124.485` compare equal.
    """
    t = LINK_TARGET_RE.sub("]", strip_code(text))
    t = ADR_REF_RE.sub("ADR-NNNN", t)
    out = set()
    for raw in NUMBER_RE.findall(t):
        out.add(raw.replace(",", "").replace("_", "").replace(".", ""))
    return out


number_problems = []
for en_target, id_target in PAIRS:
    en_path, id_path = DOCS / en_target, DOCS / id_target
    if not en_path.exists() or not id_path.exists():
        continue
    en_facts = facts(read(en_path))
    id_facts = facts(read(id_path))
    if en_facts != id_facts:
        number_problems.append(
            f"{en_target}: en-only={sorted(en_facts - id_facts)[:6]} "
            f"id-only={sorted(id_facts - en_facts)[:6]}"
        )
check("en/id editions carry the same numeric literals", not number_problems,
      "; ".join(number_problems[:8]))

# 8 — file and folder naming
FORBIDDEN = ("v2", "final", "copy", "new", "latest", "terbaru", "baru")
naming_problems = []
for path in sorted(DOCS_ROOT.rglob("*")):
    if ".git" in path.parts:
        continue
    if path.is_dir() and path == DOCS_ROOT:
        continue
    name = path.name
    if name not in CONVENTIONAL and (not name.isascii() or " " in name or re.search(r"[A-Z]", name)):
        if not re.match(r"ADR-\d{4}-", name):
            naming_problems.append(f"{rel(path)} :: not ASCII kebab-case")
    if path.suffix == ".md" and path.name not in CONVENTIONAL:
        stem = re.sub(r"^ADR-\d{4}-", "", path.stem)
        low = stem.lower()
        if any(re.search(rf"(?:^|-){s}(?:$|-)", low) for s in FORBIDDEN):
            naming_problems.append(f"{rel(path)} :: forbidden suffix")
check("files and folders use kebab-case ASCII names", not naming_problems,
      "; ".join(naming_problems[:8]))

# 9 — exactly one H1, no skipped levels, no trailing period in headings
heading_problems = []
for path in docs:
    heads = heading_lines(read(path))
    h1_count = sum(1 for _, level, _ in heads if level == 1)
    if h1_count != 1:
        heading_problems.append(f"{rel(path)} :: H1 count {h1_count}")
    previous = 0
    for line, level, title in heads:
        if previous and level > previous + 1:
            heading_problems.append(f"{rel(path)}:{line} :: level {previous} -> {level}")
        if title.rstrip().endswith("."):
            heading_problems.append(f"{rel(path)}:{line} :: heading ends with a period")
        previous = level
check("one H1, no skipped levels, no heading periods", not heading_problems,
      "; ".join(heading_problems[:8]))

# 10 — README sections
readme = read(DOCS_ROOT / "README.md")
missing_sections = [s for s in (
    "Status", "Why it exists", "Quick start", "Documentation",
    "Architecture decisions", "Contributing", "License")
    if not re.search(rf"(?im)^##\s+{re.escape(s)}\s*$", readme)]
check("README has the required sections", not missing_sections,
      f"missing: {missing_sections}")

# 11 — docs/index.md lists every published doc with a description
index = DOCS / "index.md"
if not index.is_file():
    check("docs/index.md exists and lists every document", False, "missing")
else:
    text = read(index)
    listed = set()
    for _, target, _ in markdown_links(text):
        dest = resolve_link(index, target)
        if dest is not None and dest.suffix == ".md":
            listed.add(dest.resolve())
    missing = [rel(p) for p in docs
               if p != index and DOCS in p.parents and p.name != "DOCS-STANDARD.md"
               and p.resolve() not in listed]
    check("docs/index.md exists and lists every document", not missing,
          f"not listed: {missing[:8]}")

# 12 — no empty directories (excluding .git). Git cannot track an empty
# directory, so only directories inside a tracked tree (one containing at
# least one file somewhere) can ship in CI and are meaningful to check.
empty = []
for path in sorted(DOCS_ROOT.rglob("*")):
    if not path.is_dir() or ".git" in path.parts:
        continue
    if path == DOCS_ROOT:
        continue
    if any(path.iterdir()):
        continue
    # Git cannot track an empty directory: a directory survives a clean
    # checkout only when it contains at least one file somewhere beneath it.
    # Skip legacy roots left empty by the restructure (en/, id/).
    parts = path.relative_to(DOCS_ROOT).parts
    if parts[0] in ("en", "id") and not any(
        p.is_file() for p in (DOCS_ROOT / parts[0]).rglob("*")
    ):
        continue
    empty.append(rel(path))
check("no empty directories", not empty, "; ".join(empty[:8]))

# 13 — every asset is referenced from a published md file
asset_root = DOCS_ROOT / "assets"
unreferenced = []
if asset_root.is_dir():
    corpus = "\n".join(read(p) for p in docs)
    for path in sorted(asset_root.rglob("*")):
        if path.is_file() and f"assets/{path.relative_to(asset_root).as_posix()}" not in corpus:
            unreferenced.append(rel(path))
check("every asset is referenced from a published page", not unreferenced,
      "; ".join(unreferenced[:8]))

print()
print(f"checks={checks} passed={checks - len(fails)} failed={len(fails)}")
print("RESULT:", "ALL DOCS STRUCTURE OK" if not fails else "DOCS STRUCTURE PROBLEMS")
sys.exit(1 if fails else 0)
