# anima-prompting

Agent Skills repo: Markdown an image-prompting agent reads, plus the Python it runs. `SKILL.md` loads whole on activation; a `references/*.md` file loads when a task opens it; `scripts/*.py` runs when a frame has to exist.

## Commands

```bash
python3 evals/lint.py
python3 -m unittest discover -s tests
python3 scripts/render.py --write-assets assets
python3 scripts/taglookup.py "long hair"
```

The lint checks the body budget, the reference map, the section pointers, repeated literals and host paths. The tests cover graph wiring, the size grid, the scenes schema, the tag formatter and the shipped assets; the live test skips itself when no ComfyUI answers. Regenerate the assets after any wiring change; the asset test fails on drift. The tag lookup is the live Danbooru check, with the offline list in `references/tags.md`.

## Conventions

- A new finding gets one home: the section of the reference it belongs to, written as the rule plus the wording that worked. A finding that refines an existing rule edits that rule in place.
- `tested` means a render on this box showed it. A claim from the model card or a CivitAI guide that no frame exercised says `card` or `untested`.
- A claim that a prompt change moves the frame gets a seed sweep with fresh seeds: n=3 for a wording nit or a single-tag tweak, n=5 for a new setting, model, LoRA, or a rule. One prompt, one variable, the same prompt across the sweep. A claim that survives one seed is an anecdote.
- Point at a section in this form: `references/foo.md`, "Section". The lint resolves that form and no other.
- Prose is one line per paragraph: no hard wraps. Tables, fences, list items and frontmatter keep their own line breaks.
- A command has one home: `references/rendering.md`, except the tag lookup, whose home is `references/tags.md`. `SKILL.md` points at the file and never lists flags.
- The graph lives in `scripts/render.py`; `assets/*.json` is generated from it. Change the code, regenerate, and let the test compare the two.
- A new reference gets a row in the `README.md` table and a bullet in `SKILL.md`, "Routes". A new script gets a row in `references/rendering.md`, "The scripts".
- `SKILL.md` stays under 19800 bytes; the lint enforces it. Move a recipe to its reference before the body grows.

## Boundaries

- Never put a host path, an instance id, an API key or the owner's private LoRA catalogue in a shipped file. The public Anima file names and the official or otherwise public LoRAs are fine.
- Write technique, with no hedging or apologetic framing. The reader wants the clause that rendered.
- Keep `adult` as the identity word in the block.
- A tag name or a prompt line that appears in two references has one home; link to it from the other.

## Pointers

- `references/`: the ten route files. `SKILL.md`, "Routes" says when to read each one.
- `scripts/`: the graph builder, client, contact sheet and tag lookup.
- `tests/`: the offline suite and the live schema check.
- `evals/`: the lint, the trigger queries and the eight answer cases. Read `evals.json` when a change shifts what a correct answer contains.
