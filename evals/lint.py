#!/usr/bin/env python3
"""Maintenance lint: body budget, reference map, section pointers, repeated literals,
host paths.

usage: lint.py [SKILL_DIR] [--stats]
exit 0 clean, 1 findings, 2 bad input. One finding per line.
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

BODY_MAX = 19800  # bytes; the spec budget is 5000 tokens, about 4 bytes per token
MIN_WORDS = 5  # a shorter literal is vocabulary, a longer one is a finding

HOST_PATHS = ["/" + "home/", "/" + "Users/", "ComfyUI" + "-Installs",
              "instance" + "-model-paths", "rakshazi/" + "ComfyUI-Shared"]


def slug(heading):
    return re.sub(r"\s", "-", re.sub(r"[^\w\s-]", "", heading.strip().lower()))


def anchors(text):
    return {slug(h) for h in re.findall(r"^#+ (.+)$", text, flags=re.M)}


def literals(text):
    return {" ".join(m.split()) for m in re.findall(r"`([^`\n]+)`", text) if len(m.split()) >= MIN_WORDS}


def scanned(root):
    """Every Markdown and Python file in the public tree; work/ and caches are skipped."""
    out = []
    for pattern in ("*.md", "*.py"):
        for path in root.rglob(pattern):
            rel = path.relative_to(root)
            if rel.parts and rel.parts[0] == "work":
                continue
            if any(part in (".git", "__pycache__", ".venv") for part in path.parts):
                continue
            out.append(path)
    return sorted(out)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--help" in sys.argv or len(args) > 1:
        print(__doc__.strip())
        return 0 if "--help" in sys.argv else 2
    root = Path(args[0]) if args else Path(__file__).resolve().parent.parent
    body = root / "SKILL.md"
    if not body.is_file():
        print(f"error: no SKILL.md in {root}")
        return 2
    refs = sorted((root / "references").glob("*.md"))
    text = {p: p.read_text() for p in [body, *refs]}
    out = []

    size = len(text[body].encode())
    if size > BODY_MAX:
        out.append(f"SKILL.md is {size} bytes, budget {BODY_MAX}: move a recipe to its reference")

    for p in refs:
        if f"references/{p.name}" not in text[body]:
            out.append(f"references/{p.name} is never named in SKILL.md, so nothing loads it")
    for p, t in text.items():
        for name in set(re.findall(r"references/([\w.-]+\.md)", t)):
            if not (root / "references" / name).is_file():
                out.append(f"{p.name} points at references/{name}, which does not exist")
        for name, anchor in re.findall(r"\]\(references/([\w.-]+\.md)(?:#([\w.-]+))?\)", t):
            target = (root / "references" / name).read_text() if (root / "references" / name).is_file() else ""
            if anchor and anchor not in anchors(target):
                out.append(f"{p.name} links references/{name}#{anchor}: no such heading")
        for name in set(re.findall(r"(?<!\[)`references/([\w.-]+)\.md`", t)):
            out.append(f"{p.name} has a bare pointer `references/{name}.md`; write [section](references/{name}.md#section) instead")

    # example prompts in fenced blocks reuse vocabulary on purpose
    flat = {p: " ".join(re.sub(r"```.*?```", "", t, flags=re.S).split()) for p, t in text.items()}
    homes = defaultdict(set)
    for p, t in text.items():
        for lit in literals(t):
            homes[lit].update(q.name for q in flat if lit in flat[q])
    dups = {lit: names for lit, names in homes.items() if len(names) > 1}
    for lit, names in sorted(dups.items()):
        out.append(f"two homes ({', '.join(sorted(names))}): `{lit}`")

    for path in scanned(root):
        if path.suffix not in (".md", ".py"):
            continue
        for number, line in enumerate(path.read_text(errors="replace").splitlines(), start=1):
            for needle in HOST_PATHS:
                if needle in line:
                    out.append(f"host path {needle} in {path.relative_to(root)}:{number}")

    if "--stats" in sys.argv:
        total = sum(len(t.encode()) for t in text.values())
        print(f"body {size} B, references {total - size} B in {len(refs)} files, {len(dups)} literals with two homes")
    print("\n".join(out))
    return 1 if out else 0


if __name__ == "__main__":
    sys.exit(main())
