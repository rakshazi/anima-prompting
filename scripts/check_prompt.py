#!/usr/bin/env python3
"""Check an Anima prompt for the mistakes the references warn about.

Exit 0 when clean, 1 when an error is found (or a note under --strict), 2 on bad input.
"""
import argparse
import json
import re
import sys
from pathlib import Path

RATINGS = ("safe", "sensitive", "nsfw", "explicit")
EMOTES = {"\u203a_\u2039", "^_^", ">_<", "-_-", "o_o", "._.", "u_u", "=^_^="}
COUNTS = re.compile(r"\b(?:\d+(?:girl|boy|other)s?|multiple (?:girls|boys))\b", re.I)
SCORE = re.compile(r"^score_\d+$")
WEIGHT = re.compile(r"\([^()]*:\d+(?:\.\d+)?\)")
ESCAPED = re.compile(r"\\[()]")
LOCATIONS = (
    "city street", "street", "forest", "room", "bedroom", "kitchen", "school", "classroom",
    "beach", "garden", "park", "library", "cafe", "shop", "station", "temple", "ruins",
    "field", "mountain", "ocean", "lake", "river", "alley",
)
ASPIRATIONAL = re.compile(r"\b(highly detailed|ultra[- ]detailed|intricate details|8k|4k)\b")


def clean_token(token):
    return token.strip().strip(".,;:").strip()


def check(text):
    """Return (errors, notes); each item is a one-line message."""
    errors, notes = [], []
    body = (text or "").strip()
    if not body:
        return ["the prompt is empty; write the tag block and the prose block"], notes

    tokens = [clean_token(token) for token in body.split(",")]
    for token in tokens:
        if "_" in token and not SCORE.match(token) and token not in EMOTES:
            errors.append(f"underscore in `{token}`; write `{token.replace('_', ' ')}`")

    found = [rating for rating in RATINGS if re.search(rf"\b{rating}\b", body, re.I)]
    if not found:
        errors.append("no rating; add one of `safe`, `sensitive`, `nsfw`, `explicit`")
    elif len(found) > 1:
        errors.append(f"two ratings ({', '.join(found)}); keep the one that matches the frame")

    counts = COUNTS.findall(body)
    if re.search(r"\bsolo\b", body):
        crowd = [count for count in counts if count.lower() not in ("1girl", "1boy", "1other")]
        if crowd:
            errors.append(f"`solo` with {', '.join(crowd)}; drop `solo` or the count")

    if re.search(r"\b(girl|boy|woman|man|character)s?\b", body) and not counts:
        notes.append("no count tag; add `1girl`, `1boy`, `2girls` or the count that matches")

    if "simple background" in body and any(word in body for word in LOCATIONS):
        notes.append("`simple background` beside a location; the tag can win and empty the frame")

    leftover = ESCAPED.sub("", WEIGHT.sub("", body))
    if "(" in leftover or ")" in leftover:
        errors.append("unescaped parenthesis; write `\\(` and `\\)` in a name, or `(tag:1.2)` for a weight")

    if re.search(r"@(?![A-Za-z])", body):
        errors.append("`@` with no artist name; write `@wlop`, glued together")

    if re.search(r",\S", body):
        notes.append("comma with no space; write `, ` between tags")
    if re.search(r"\s,", body):
        notes.append("space before a comma; write `, ` between tags")

    aspirational = ASPIRATIONAL.search(body)
    if aspirational:
        notes.append(f"`{aspirational.group(0)}` added no detail in the probes; drop it")

    scores = re.findall(r"\bscore_\d+\b", body)
    if len(scores) > 1:
        notes.append(f"{len(scores)} score tags; keep one")
    if len(body) > 2000:
        notes.append("very long prompt; keep the tag block and one sentence per person")
    return errors, notes


def report(name, errors, notes):
    label = f"[{name}] " if name else ""
    for message in errors:
        print(f"error: {label}{message}")
    for message in notes:
        print(f"note:  {label}{message}")


def load_scenes(path):
    try:
        scenes = json.loads(Path(path).read_text())
    except OSError as error:
        sys.exit(f"fail: cannot read {path} ({error}). Fix: pass a scenes file that exists")
    except ValueError as error:
        sys.exit(f"fail: {path} is not JSON ({error}). Fix: one JSON list of scene objects")
    if not isinstance(scenes, list) or not scenes:
        sys.exit(f"fail: {path} is not a non-empty list. Fix: one JSON list of scene objects")
    return scenes


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--prompt", help="the prompt text")
    source.add_argument("--prompt-file", help="a file holding the prompt")
    source.add_argument("--scenes", help="a scenes JSON file; every prompt is checked")
    parser.add_argument("--strict", action="store_true", help="exit 1 on notes too")
    parser.add_argument("--json", action="store_true", help="print a JSON report")
    args = parser.parse_args(argv)

    if args.scenes:
        items = [(scene.get("name", "scene"), scene.get("prompt", "")) for scene in load_scenes(args.scenes)]
    elif args.prompt_file:
        try:
            items = [(None, Path(args.prompt_file).read_text())]
        except OSError as error:
            sys.exit(f"fail: cannot read {args.prompt_file} ({error}). Fix: check the path")
    elif args.prompt is not None:
        items = [(None, args.prompt)]
    elif not sys.stdin.isatty():
        items = [(None, sys.stdin.read())]
    else:
        parser.error("pass --prompt, --prompt-file, --scenes, or pipe the prompt on stdin")

    total_errors = total_notes = 0
    results = []
    for name, text in items:
        errors, notes = check(text)
        total_errors += len(errors)
        total_notes += len(notes)
        results.append({"name": name, "errors": errors, "notes": notes})
        if not args.json:
            report(name, errors, notes)

    if args.json:
        print(json.dumps({"errors": total_errors, "notes": total_notes, "results": results}, indent=2))
    else:
        count = len(items)
        print(f"{total_errors} error(s), {total_notes} note(s) in {count} prompt(s)")
    return 1 if total_errors or (args.strict and total_notes) else 0


if __name__ == "__main__":
    sys.exit(main())
