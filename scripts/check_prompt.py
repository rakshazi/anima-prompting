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
# a crop and a garment the crop hides are a contradiction, and the model resolves it by adding canvas
CROPS = ("head and shoulders", "bust portrait", "upper body", "portrait", "close-up",
         "face focus", "cowboy shot")
LOWER_BODY = ("thighhighs", "thigh highs", "pantyhose", "miniskirt", "pleated skirt", "zettai ryouiki",
              "shoes", "boots", "feet", "bare legs", "kneesocks", "garter belt", "panties", "shorts")
PANES = ("thought bubble", "speech bubble", "split screen", "multiple views", "two views",
         "three views", "character sheet", "expression sheet", "reference sheet")
FURNITURE = ("desk", "table", "chair", "bed", "sofa", "couch", "shelf", "monitor", "computer",
             "terminal", "window", "door", "floor")
ASPIRATIONAL = re.compile(r"\b(highly detailed|ultra[- ]detailed|intricate details|8k|4k)\b")
BLOAT = re.compile(r"\b(award[- ]winning|trending on artstation|professional photography|hyper[- ]detailed|"
                   r"breathtaking|stunning|masterful|volumetric (?:lighting|fog)|soft bokeh|perfect anatomy)\b", re.I)
NESTED = re.compile(r"\b(while|whereas|who is|who has|that the|which the)\b", re.I)
NAMED = re.compile(r"\b[A-Z][\w'-]+(?: [A-Z][\w'-]+)* from [A-Z][\w' -]+")
APPEARANCE = re.compile(r"\b(?:hair|eyes?|pigtails?|twintails?|ponytail|braid|bangs|build|height)\b", re.I)
COLOURS = ("black", "brown", "blonde", "silver", "grey", "gray", "white", "red", "pink", "purple",
           "blue", "green", "orange", "aqua", "teal", "multicolored", "two-tone", "streaked")
SKIP_DUPLICATE = {"safe", "sensitive", "nsfw", "explicit", "solo", "1girl", "1boy", "1other"}
CHARACTERS = Path(__file__).resolve().parent.parent / "assets" / "characters.txt"
HAIR = re.compile(r"\b(?:" + "|".join(COLOURS) + r"|short|long|very long) (?:hair|twintails?|ponytail|braid|bangs)\b", re.I)
EYES = re.compile(r"\b(?:" + "|".join(COLOURS) + r") eyes\b", re.I)
FEATURE = re.compile(r"\b(?:(?:" + "|".join(COLOURS) + r"|short|long|very long) (?:hair|twintails?|ponytail|braid|bangs)"
                     r"|(?:" + "|".join(COLOURS) + r") eyes|ahoge|hair ribbon|hairband|hair ornament|pigtails?|side ponytail"
                     r"|drill hair|single braid|twin braids)\b", re.I)


def character_set():
    """The shipped character names, normalised for a tag-block match."""
    try:
        lines = CHARACTERS.read_text(encoding="utf-8").splitlines()
    except OSError:
        return set()
    return {normalise(line) for line in lines if line.strip() and not line.startswith("#")}


def normalise(text):
    return re.sub(r"\s+", " ", text.replace("\\(", "(").replace("\\)", ")").replace("_", " ")).strip().casefold()


def named_in_prompt(body, extra=""):
    """A character tag the prompt carries, from the shipped list or an explicit --character."""
    known = character_set()
    if extra:
        known = known | {normalise(extra)}
    segments = {normalise(part) for part in re.split(r"[,.;\n]", body) if part.strip()}
    for segment in sorted(segments, key=len, reverse=True):
        if segment in known:
            return segment
    return ""


def clean_token(token):
    return token.strip().strip(".,;:").strip()


def tag_shaped(part):
    """A comma segment that reads as a tag: a few lowercase words with no sentence in it."""
    words = part.split()
    if not words or len(words) > 4:
        return False
    if any(word[:1].isupper() for word in words[1:]):
        return False
    return not re.search(r"\b(the|her|his|she|he|has|wears|holds|sits|stands|is|are|and|with|on|in)\b",
                         part.lower())


def check(text, character=""):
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

    plain = next((tag for tag in ("simple background", "white background", "plain background")
                  if tag in body), "")
    if plain:
        beside = [word for word in FURNITURE if word in body] + [word for word in LOCATIONS if word in body]
        if beside:
            notes.append(f"`{plain}` beside {', '.join(beside)}; "
                         "that pair draws a room, and a room draws a second panel")

    crop = [word for word in CROPS if word in body]
    lower = [word for word in LOWER_BODY if word in body]
    if crop and lower and "full body" not in body:
        notes.append(f"{crop[0]} beside {lower[0]}; the garment is outside the crop, so the model "
                     "draws a second full-body view to show it")

    pane = [word for word in PANES if word in body]
    if pane and "comic" not in body and "4koma" not in body:
        notes.append(f"`{pane[0]}` is a container; it gets filled with a second drawing of her, "
                     "which counts as a second character")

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

    bloat = BLOAT.findall(body)
    if bloat:
        words = ", ".join(f"`{word}`" for word in dict.fromkeys(bloat))
        notes.append(f"{words} are mood words with no visible instruction; name the thing or drop it")

    nested = NESTED.search(body)
    if nested:
        notes.append(f"`{nested.group(0)}` nests a second relation in a sentence; split it, one fact per sentence")

    for part in re.split(r"[.\n]", body):
        if len(part.split()) > 40:
            notes.append("a sentence over 40 words; split it, one visible fact per sentence")
            break

    scores = re.findall(r"\bscore_\d+\b", body)
    if len(scores) > 1:
        notes.append(f"{len(scores)} score tags; keep one")
    if len(body) > 2000:
        notes.append("very long prompt; keep the tag block and one sentence per person")

    listed = named_in_prompt(body, character)
    if listed:
        features = list(dict.fromkeys(match.group(0) for match in FEATURE.finditer(body)))
        if features:
            quoted = ", ".join(f"`{feature}`" for feature in features)
            notes.append(f"{quoted} beside the character `{listed}`; a written feature overrides a bare "
                         "character tag (measured), so keep it only when it is the intended change")
    named = NAMED.search(body)
    if named:
        colour_hair = re.search(r"\b(?:" + "|".join(COLOURS) + r") (?:hair|eyes)\b", body, re.I)
        if colour_hair:
            notes.append(f"`{colour_hair.group(0)}` beside {named.group(0)!r}; a written feature overrides "
                         "the character tag (measured), so keep it only when it is the intended change")
        else:
            appearance = APPEARANCE.search(body)
            if appearance:
                notes.append(f"`{appearance.group(0)}` beside {named.group(0)!r}; the character tag already "
                             "carries the canon look (measured), so keep the clause only when it is intended")

    segments = [part.strip().strip(",;:") for part in re.split(r"[,\.\n]", body)]
    tags = [part for part in segments if tag_shaped(part)]
    prose = [part for part in segments if part and not tag_shaped(part) and len(part.split()) > 1]
    for token in tags:
        if token.lower() in SKIP_DUPLICATE or SCORE.match(token) or len(token) < 3:
            continue
        if named and token.lower() in named.group(0).lower():
            continue
        if any(re.search(rf"\b{re.escape(token)}\b", part, re.I) for part in prose):
            notes.append(f"`{token}` is a tag and appears in the prose; one noun in both places can "
                         "duplicate the object (measured: two cats), so keep one")
            break
    return errors, notes


def report(name, errors, notes):
    label = f"[{name}] " if name else ""
    for message in errors:
        print(f"error: {label}{message}")
    for message in notes:
        print(f"note:  {label}{message}")


def fail(message):
    print(f"fail: {message}", file=sys.stderr)
    raise SystemExit(2)


def load_scenes(path):
    try:
        scenes = json.loads(Path(path).read_text())
    except OSError as error:
        fail(f"cannot read {path} ({error}). Fix: pass a scenes file that exists")
    except ValueError as error:
        fail(f"{path} is not JSON ({error}). Fix: one JSON list of scene objects")
    if not isinstance(scenes, list) or not scenes:
        fail(f"{path} is not a non-empty list. Fix: one JSON list of scene objects")
    return scenes


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--prompt", help="the prompt text")
    source.add_argument("--prompt-file", help="a file holding the prompt")
    source.add_argument("--scenes", help="a scenes JSON file; every prompt is checked")
    parser.add_argument("--character", default="",
                        help="a character tag the prompt names, for a name the shipped list lacks")
    parser.add_argument("--strict", action="store_true", help="exit 1 on notes too")
    parser.add_argument("--json", action="store_true", help="print a JSON report")
    args = parser.parse_args(argv)

    if args.scenes:
        items = [(scene.get("name", "scene"), scene.get("prompt", "")) for scene in load_scenes(args.scenes)]
    elif args.prompt_file:
        try:
            items = [(None, Path(args.prompt_file).read_text())]
        except OSError as error:
            fail(f"cannot read {args.prompt_file} ({error}). Fix: check the path")
    elif args.prompt is not None:
        items = [(None, args.prompt)]
    elif not sys.stdin.isatty():
        items = [(None, sys.stdin.read())]
    else:
        parser.error("pass --prompt, --prompt-file, --scenes, or pipe the prompt on stdin")

    total_errors = total_notes = 0
    results = []
    for name, text in items:
        errors, notes = check(text, args.character)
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
