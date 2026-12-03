#!/usr/bin/env python3
"""Look up one Danbooru tag: the prompt form, post count, category, aliases and wiki.

The offline fallback is references/tags.md. This script never writes a file.
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

DEFAULT_BASE = "https://danbooru.donmai.us"
DEFAULT_GELBOORU = "https://gelbooru.com/index.php"
USER_AGENT = "anima-prompting/0.1 (+https://github.com/rakshazi/anima-prompting)"
CATEGORIES = {0: "general", 1: "artist", 3: "copyright", 4: "character", 5: "meta"}
SCORE_TAG = re.compile(r"score_\d")
CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\u200b-\u200f\u202a-\u202e\u2066-\u2069]")
OFFLINE = "references/tags.md"
CACHE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir,
                                     ".cache", "tagcounts.json"))
SNAPSHOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir,
                                         "assets", "tagcounts.json"))
SKIP = {"safe", "sensitive", "nsfw", "explicit"}
CARD = {"masterpiece", "best quality", "good quality", "normal quality", "low quality", "worst quality",
        "highres", "absurdres", "anime screenshot", "jpeg artifacts", "official art",
        "newest", "recent", "mid", "early", "old"}
BANDS = ((10000, "strong"), (300, "thin"), (1, "weak"), (0, "not a tag"))


def fail(message):
    print(f"fail: {message}", file=sys.stderr)
    return 2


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
        raise SystemExit(2)
    except (urllib.error.URLError, OSError) as error:
        print(f"fail: cannot reach Danbooru ({error}). Fix: the offline tag list is {OFFLINE}",
              file=sys.stderr)
        raise SystemExit(1)
    try:
        return json.loads(raw.decode(errors="replace") or "null")
    except ValueError:
        print(f"fail: Danbooru returned no JSON for /{path}. Fix: retry, or use {OFFLINE}", file=sys.stderr)
        raise SystemExit(1)


def gelbooru_snapshot(name):
    """A Gelbooru count from the dated snapshot, or None when the name is not in it."""
    try:
        with open(SNAPSHOT, encoding="utf-8") as handle:
            counts = (json.load(handle).get("gelbooru") or {}).get("tags") or {}
    except (OSError, ValueError, AttributeError):
        return None
    return counts.get(name)


def gelbooru_count(args, name):
    """The exact tag on Gelbooru and its post count, or None when the site lacks it."""
    if not getattr(args, "no_cache", False):
        past = gelbooru_snapshot(name)
        if past is not None:
            return past
    term = name.replace(" ", "_")
    query = {"page": "autocomplete2", "term": term, "type": "tag_query", "limit": 200}
    url = f"{args.gelbooru_base}?{urllib.parse.urlencode(query)}"
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        response = urllib.request.urlopen(request, timeout=args.timeout)
        try:
            rows = json.loads(response.read().decode(errors="replace") or "[]")
        finally:
            close = getattr(response, "close", None)
            if close:
                close()
    except (urllib.error.URLError, OSError, ValueError):
        return None
    for row in rows:
        if row.get("value") == term:
            return int(row.get("post_count") or 0)
    return None


def verdict(danbooru_posts, gelbooru_posts):
    """One line on which spelling the two sites share."""
    if gelbooru_posts is None:
        return "Gelbooru has no tag of this name; the Danbooru form is the only spelling"
    if gelbooru_posts == 0:
        return "Gelbooru lists the name with no posts; keep the Danbooru form"
    if danbooru_posts == 0:
        return "Danbooru has no posts under this name; the measured row in core.md decides the spelling"
    return "both sites carry the name; use either spelling"


def first(rows):
    return rows[0] if isinstance(rows, list) and rows else None


def matches(args, term):
    rows = get(args, "tags.json", {"search[name_matches]": f"*{term}*",
                                   "search[order]": "count", "limit": 15}) or []
    rows = sorted(rows, key=lambda row: row.get("post_count", 0), reverse=True)[:15]
    return rows


def band(posts):
    """The strength band a post count falls in."""
    for floor, name in BANDS:
        if posts >= floor:
            return name
    return "not a tag"


def audit_segments(text):
    """The tag-shaped segments of a prompt, in order, without counts and ratings."""
    segments = []
    for chunk in re.split(r"[,\n]", text or ""):
        item = chunk.strip().strip(".,;:")
        if not item or item.lower() in SKIP or item.lower() in CARD:
            continue
        if re.fullmatch(r"year \d{4}", item.lower()):
            continue
        item = re.sub(r"^\(\s*(.*?)\s*:\d+(?:\.\d+)?\s*\)$", r"\1", item)
        if re.fullmatch(r"\d+(?:girl|boy|other)s?|multiple (?:girls|boys)|score_\d+", item):
            continue
        if item.startswith("@"):
            continue
        if len(item) > 40 or len(item.split()) > 5:
            continue
        segments.append(item.replace("\\(", "(").replace("\\)", ")"))
    return segments


def read_cache():
    """The shipped post-count snapshot first, then whatever this machine has looked up."""
    cache = {}
    try:
        with open(SNAPSHOT, encoding="utf-8") as handle:
            for tag, row in (json.load(handle).get("tags") or {}).items():
                cache[tag.lower()] = {"prompt": row.get("canonical", tag), "posts": row.get("posts", 0)}
    except (OSError, ValueError, AttributeError):
        pass
    try:
        with open(CACHE, encoding="utf-8") as handle:
            cache.update(json.load(handle))
    except (OSError, ValueError):
        pass
    return cache


def write_cache(cache):
    try:
        os.makedirs(os.path.dirname(CACHE), exist_ok=True)
        with open(CACHE, "w", encoding="utf-8") as handle:
            json.dump(cache, handle, indent=0, sort_keys=True)
    except OSError:
        pass


def count(args, name, cache):
    """One post count for one tag name, from the cache or the API."""
    key = name.lower()
    if key in cache:
        return cache[key]
    if getattr(args, "offline", False):
        print(f"fail: offline: {name} is not in the shipped snapshot. Fix: rerun without --offline, "
              f"or use {OFFLINE}", file=sys.stderr)
        raise SystemExit(1)
    row = first(get(args, "tags.json", {"search[name]": name, "limit": 1}))
    if row is None and " " in name:
        row = first(get(args, "tags.json", {"search[name]": name.replace(" ", "_"), "limit": 1}))
    entry = {"prompt": prompt_form(row["name"]), "posts": row.get("post_count", 0)} if row else {
        "prompt": name, "posts": 0, "missing": True}
    cache[key] = entry
    if not getattr(args, "no_cache", False):
        write_cache(cache)
    time.sleep(args.delay)
    return entry


def audit(args):
    """Report the strength of every tag in a prompt, one line each."""
    text = args.audit
    if text == "-":
        text = sys.stdin.read()
    elif os.path.exists(text):
        with open(text, encoding="utf-8") as handle:
            text = handle.read()
    segments = audit_segments(text)
    if not segments:
        return fail("no tags to audit. Fix: pass the prompt as a comma separated list")
    cache = {} if args.no_cache else read_cache()
    allowed = {prompt_form(name).casefold() for name in args.allow}
    rows = []
    for segment in segments:
        entry = count(args, segment, cache)
        ok = entry["prompt"].casefold() in allowed
        rows.append((entry["posts"], band(entry["posts"]), entry["prompt"], entry.get("missing"), ok))
    if args.json:
        print(json.dumps([{"posts": posts, "band": level, "tag": tag, "no_page": bool(missing),
                           "allowed": ok} for posts, level, tag, missing, ok in rows], indent=1))
    else:
        width = max(len(level) for _, level, _, _, _ in rows)
        for posts, level, tag, missing, ok in rows:
            note = "  (allowed)" if ok else ("  (no wiki page, reads as a phrase)" if missing else "")
            print(f"{posts}\t{level.ljust(width)}\t{tag}{note}")
        weak = [tag for posts, level, tag, _, ok in rows if level in ("not a tag", "weak") and not ok]
        print()
        tail = " Fix: swap a weak tag for a strong one, or keep it as a deliberate phrase" if weak else ""
        print(f"{len(rows)} segment(s), {len(weak)} below 300 posts.{tail}")
    return 1 if any(level in ("not a tag", "weak") and not ok for _, level, _, _, ok in rows) else 0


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
    gelbooru = gelbooru_count(args, canonical) if args.both else None
    answer = {"query": query, "prompt": prompt_form(canonical),
              "posts": tag.get("post_count", 0),
              "category": CATEGORIES.get(tag.get("category"), "unknown"),
              "aliases": aliases, "body": body}
    if args.both:
        answer["gelbooru_posts"] = gelbooru
        answer["verdict"] = verdict(answer["posts"], gelbooru)
    if args.json:
        print(json.dumps(answer, indent=1))
        return 0
    print(f"prompt: {answer['prompt']}")
    print(f"posts: {answer['posts']}")
    print(f"category: {answer['category']}")
    print(f"aliases: {', '.join(aliases) if aliases else '(none)'}")
    if args.both:
        shown = "no tag" if gelbooru is None else f"{gelbooru} posts"
        print(f"gelbooru: {shown}")
        print(f"spelling: {answer['verdict']}")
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
    parser.add_argument("--audit", help="check a prompt's tags (text, a file, or - for stdin) and print post counts and bands; skips counts, ratings, artists, weights, quality words and prose")
    parser.add_argument("--delay", type=float, default=0.5, help="seconds between uncached requests, default 0.5")
    parser.add_argument("--no-cache", action="store_true", help="ignore the local post-count cache")
    parser.add_argument("--offline", action="store_true", help="use the shipped snapshot and fail on a tag it lacks")
    parser.add_argument("--both", action="store_true", help="also report the tag on Gelbooru and which spelling the measured row supports")
    parser.add_argument("--allow", action="append", default=[], metavar="TAG",
                        help="a tag the audit should accept below 300 posts, repeatable (the adult block's deliberate phrases)")
    parser.add_argument("--gelbooru-base", default=os.environ.get("GELBOORU_BASE") or DEFAULT_GELBOORU,
                        help=f"Gelbooru endpoint, default {DEFAULT_GELBOORU} or $GELBOORU_BASE")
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
        if args.audit is not None:
            return audit(args)
        if args.offline:
            return fail("--offline with a single lookup does nothing. Fix: use --audit with --offline")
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
