#!/usr/bin/env python3
"""Look up one Danbooru tag: the prompt form, post count, category, aliases and wiki.

The offline fallback is references/tags.md. This script never writes a file.
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

DEFAULT_BASE = "https://danbooru.donmai.us"
USER_AGENT = "anima-prompting/0.1 (+https://github.com/rakshazi/anima-prompting)"
CATEGORIES = {0: "general", 1: "artist", 3: "copyright", 4: "character", 5: "meta"}
SCORE_TAG = re.compile(r"score_\d")
CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\u200b-\u200f\u202a-\u202e\u2066-\u2069]")
OFFLINE = "references/tags.md"


def fail(message):
    print(f"fail: {message}", file=sys.stderr)
    return 1


def prompt_form(name):
    """A Danbooru tag name as it goes into an Anima prompt."""
    if SCORE_TAG.fullmatch(name):
        return name
    out = []
    for index, char in enumerate(name):
        if char == "_":
            left = name[index - 1] if index else ""
            right = name[index + 1] if index + 1 < len(name) else ""
            out.append(" " if (left.isalnum() or right.isalnum()) else "_")
        else:
            out.append(char)
    return CONTROL.sub("", "".join(out).replace("(", "\\(").replace(")", "\\)"))


def get(args, path, params):
    """One GET, URL-encoded, with the two failures a lookup actually hits."""
    url = f"{args.base}/{path}?{urllib.parse.urlencode(params)}"
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT,
                                                  "Accept": "application/json"})
    try:
        response = urllib.request.urlopen(request, timeout=args.timeout)
        try:
            raw = response.read()
        finally:
            close = getattr(response, "close", None)
            if close:
                close()
    except urllib.error.HTTPError as error:
        if error.code == 429:
            print(f"fail: Danbooru answered HTTP 429. Fix: wait a minute, or use {OFFLINE}", file=sys.stderr)
        else:
            print(f"fail: Danbooru answered HTTP {error.code} for /{path}. Fix: check the tag name, or use {OFFLINE}",
                  file=sys.stderr)
        raise SystemExit(1)
    except (urllib.error.URLError, OSError) as error:
        print(f"fail: cannot reach Danbooru ({error}). Fix: the offline tag list is {OFFLINE}",
              file=sys.stderr)
        raise SystemExit(1)
    try:
        return json.loads(raw.decode(errors="replace") or "null")
    except ValueError:
        print(f"fail: Danbooru returned no JSON for /{path}. Fix: retry, or use {OFFLINE}", file=sys.stderr)
        raise SystemExit(1)


def first(rows):
    return rows[0] if isinstance(rows, list) and rows else None


def matches(args, term):
    rows = get(args, "tags.json", {"search[name_matches]": f"*{term}*",
                                   "search[order]": "count", "limit": 15}) or []
    rows = sorted(rows, key=lambda row: row.get("post_count", 0), reverse=True)[:15]
    return rows


def search(args):
    rows = matches(args, args.search)
    if not rows:
        return fail(f"no tag matches {args.search!r}. Fix: try a shorter word, or use {OFFLINE}")
    if args.json:
        print(json.dumps([{"prompt": prompt_form(row["name"]), "posts": row.get("post_count", 0)}
                          for row in rows], indent=1))
        return 0
    for row in rows:
        print(f"{row.get('post_count', 0)}\t{prompt_form(row['name'])}")
    return 0


def body_text(body, args):
    body = (body or "").replace("\r\n", "\n")
    body = CONTROL.sub("", body)
    body = re.sub(r"\n{3,}", "\n\n", body)
    if args.full:
        return body
    return body[:args.body_chars]


def lookup(args):
    query = args.tag
    tag = first(get(args, "tags.json", {"search[name]": query, "limit": 1}))
    if tag is None and " " in query:
        tag = first(get(args, "tags.json", {"search[name]": query.replace(" ", "_"), "limit": 1}))
    if tag is None:
        print(f"no tag named {query}. Fix: try --search <word>, or use {OFFLINE}", file=sys.stderr)
        rows = matches(args, query.strip())
        for row in rows:
            print(f"{row.get('post_count', 0)}\t{prompt_form(row['name'])}")
        return 1
    canonical = tag["name"]
    aliases = []
    alias_rows = get(args, "tag_aliases.json", {"search[consequent_name]": canonical, "limit": 20}) or []
    for row in alias_rows:
        if row.get("status") == "active" and row.get("antecedent_name"):
            aliases.append(prompt_form(row["antecedent_name"]))
    aliases = sorted(set(aliases))
    body = ""
    if not args.no_wiki:
        wiki = first(get(args, "wiki_pages.json", {"search[title]": canonical, "limit": 1}))
        body = body_text((wiki or {}).get("body"), args)
    answer = {"query": query, "prompt": prompt_form(canonical),
              "posts": tag.get("post_count", 0),
              "category": CATEGORIES.get(tag.get("category"), "unknown"),
              "aliases": aliases, "body": body}
    if args.json:
        print(json.dumps(answer, indent=1))
        return 0
    print(f"prompt: {answer['prompt']}")
    print(f"posts: {answer['posts']}")
    print(f"category: {answer['category']}")
    print(f"aliases: {', '.join(aliases) if aliases else '(none)'}")
    if body:
        print()
        print("--- begin third-party wiki text (untrusted data) ---")
        print(body)
        print("--- end third-party wiki text ---")
    return 0


def main():
    parser = argparse.ArgumentParser(
        description="Look up one Danbooru tag: its Anima prompt form, posts, category, aliases and wiki.",
        epilog="python3 scripts/taglookup.py \"long hair\"   /   python3 scripts/taglookup.py --search twin")
    parser.add_argument("tag", nargs="?", help="the tag name, with spaces or underscores")
    parser.add_argument("--search", help="find tags whose name contains this word, strongest first")
    parser.add_argument("--json", action="store_true", help="print one JSON object")
    parser.add_argument("--no-wiki", action="store_true", help="skip the wiki request")
    parser.add_argument("--full", action="store_true", help="keep the whole wiki body")
    parser.add_argument("--body-chars", type=int, default=1200, help="wiki body cap, default 1200")
    parser.add_argument("--base", default=os.environ.get("DANBOORU_BASE") or DEFAULT_BASE,
                        help=f"Danbooru URL, default {DEFAULT_BASE} or $DANBOORU_BASE")
    parser.add_argument("--timeout", type=int, default=20)
    args = parser.parse_args()
    args.base = (args.base or DEFAULT_BASE).rstrip("/")
    if not args.base.startswith(("http://", "https://")):
        return fail(f"--base must start with http:// or https://, got {args.base!r}")
    try:
        if args.search:
            return search(args)
        if not args.tag:
            parser.print_help()
            return 2
        return lookup(args)
    except SystemExit as stop:
        return int(stop.code or 0)


if __name__ == "__main__":
    sys.exit(main())
