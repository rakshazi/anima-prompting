# anima-prompting

> See [rakshazi.me/blog/anima-prompting-skill/](https://rakshazi.me/blog/anima-prompting-skill/) for the story behind this skill, bad jokes and unhinged takes included. The skill prose is written by AI with my ~~artisanial~~ human "heeeey, make it X! And then Y! And then do n=5 trial with the same goal to see how different the results will be!" ([model lab verification](https://rakshazi.me/blog/model-lab-skill/), yup), so this is the result: full pipeline from installing ComfyUI -> preparing Anima -> writing prompts -> generating (and editing) images -> your satisfaction.

An agent skill for **Anima**, the 2B anime and illustration model from CircleStone Labs and Comfy Org. Anima reads Danbooru-style tags and natural-language captions together, through a 0.6B Qwen3 encoder with an adapter that separates the two. Tags name things; sentences place them. This skill teaches that split, then renders the result on ComfyUI.

It covers a single character, a two-girl or three-girl scene, artist and medium styles, dataset-routed painterly work, 4koma and character sheets, Anima LoRAs, img2img and masked inpaint, short on-image text, and explicit adult scenes. It also covers the misfires: a blank background, a cloned pair, a bare artist name that does nothing, a tail that splits, a `simple background` that eats the room.

## Tested means a local render

Every claim in this repo comes from frames rendered on ComfyUI 0.47.0 with `anima-turbo-v1.2`, `anima-turbo-v1.2b`, `anima-base-v1.0` and the official Turbo, Highres/Aesthetic Boost and RL LoRAs where the table says so, and read by eye. The default is 10 steps, CFG 1.0, `er_sde` / `simple`; the settings probes vary steps, CFG and sampler, and a table states the settings when they differ from that default. The probe ids in the reference tables (`t1`, `b4`) point at those frames. Prompt effects are seed sweeps, n=3 for a wording nit and n=5 for a new setting, model, LoRA or rule. Card claims that could not be tested on this box, mainly the Aesthetic settings, are labelled `card`. The character-identity, long-prompt and tag-strength sweeps ran on turbo v1.2 at 10 steps, CFG 1.0, 1024x1024; the three-to-five-character and bloated-prompt sweeps ran on `anima-base-v1.0` at 24 steps, CFG 4.5, because a prompt comparison belongs on Base.

## Three prompt rules that cost a render to learn

- **Identity lives in the character tag.** `hatsune miku, vocaloid` alone drew the right girl on 5 seeds of 5. Her real features added to it changed nothing. A wrong feature replaced her on 5 of 5, as tags and as prose. So the skill never invents a canon feature, and `check_prompt.py` flags one beside a named character.
- **Length is fine, binding is not.** A 25-tag cafe scene swapped the owners of the hair and the outfits on 5 seeds of 5. The same fifteen facts as twelve caveman sentences bound every feature to the right girl on 5 of 5. Tags carry the nouns, sentences carry the ownership, and the hybrid does both.
- **A tag is only a tag when the dataset taught it.** `grey hair` has 1,074,620 posts and `silver hair` has none, and the prompt that needs silver hair wants the first. `assets/tagcounts.json` ships a dated count for every tag the skill lists, and `taglookup.py --audit` checks a whole prompt in one command.

## What's inside

| File | What it holds |
|---|---|
| `SKILL.md` | the model, the mental model, settings, prompt architecture, workflow, brief routing |
| `references/routes.md` | the brief-to-route table: one row per kind of ask, with the file and section that answers it |
| `references/model-card.md` | the official card distilled: versions, settings, the quoted prompting rules, dataset tags, natural-language tips, limitations, finetuning |
| `references/core.md` | tag language, spelling, block order, quality and ratings, artists, weights, dataset tags, traps, tag strength, identity, prose for the encoder |
| `references/tags.md` | the bare vocabulary by group, the alias and ambiguity corrections, the lookup and the audit commands |
| `references/composition.md` | camera, lens, pose tags, light, background construction, design sheets, 4koma |
| `references/multi-character.md` | count tags, per-person sentences, reading order, the bleed rule, the ceiling |
| `references/styles.md` | the quality dial, the 1.2 no-quality default, `anime coloring`, a nine-artist index, medium tags, era, dataset routes, eight tested recipes, the print trap |
| `references/loras.md` | model-only wiring, trigger words, official LoRAs, the measured strength band, training recipe, failure table |
| `references/rendering.md` | the graph, wiring rules, queue loop, scripts, commands, scenes schema, sizes, timings, failures |
| `references/editing.md` | img2img and masked inpaint, denoise and mask rules, edit commands, failures |
| `references/comfyui-install.md` | ComfyUI install, folder map, the three files and URLs, CivitAI recipe, official LoRAs, licence |
| `references/troubleshooting.md` | the strip-down, the four-seed sort, the symptom table |
| `references/adult.md` | the explicit block, anatomy and state, acts and geometry, props, failure modes |
| `scripts/comfy.py` | health check, HTTP, queue, wait, download, webp shrink, size parsing |
| `scripts/render.py` | graph builder, scenes batch, seed sweep, asset generator, model list |
| `scripts/edit.py` | img2img and masked inpaint on an existing frame, edit assets |
| `scripts/check_prompt.py` | prompt lint for tag form, ratings, counts and parentheses |
| `scripts/snapshot_schema.py` | regenerates the object_info fixture after a ComfyUI upgrade |
| `scripts/contact_sheet.py` | labelled thumbnail grid for a batch |
| `scripts/taglookup.py` | Danbooru lookup, the shipped post-count snapshot, the tag-block audit and the Gelbooru spelling check |
| `tests/test_scripts.py` | offline graph, edit, size, schema, prompt check, upload and asset tests |
| `tests/test_live.py` | schema validation against a live ComfyUI, skipped when none answers |
| `tests/fixtures/object_info.json` | the committed input/enum schema the offline tests compare against |
| `assets/anima-turbo.txt2img.json` | the shipped text-to-image graph |
| `assets/anima-turbo-lora.txt2img.json` | the same graph with one model-only LoRA |
| `assets/anima-turbo-img2img.json`, `assets/anima-turbo-inpaint.json` | the two edit graphs |
| `assets/tagcheck.txt` | the dated tag lookup receipt behind `references/tags.md` |
| `assets/characters.txt` | the 1,000 strongest Danbooru character tags, read by `check_prompt.py` to spot a written feature beside a canon character |
| `assets/tagcounts.json` | the dated Danbooru and Gelbooru post counts for every tag in `references/tags.md` and every canonical form it recommends, read before the API |
| `examples/scenes.json` | a three-scene batch a clone can run |
| `examples/README.md`, `examples/prompts.json` | six same-seed pairs, both prompts per pair |
| `examples/*.webp` | the twelve gallery frames, CC0 |
| `evals/lint.py` | body budget, reference map, anchor resolution, repeated literals, host paths |
| `evals/trigger-queries.json` | queries that should and should not activate the skill |
| `evals/evals.json` | fourteen cases with observable assertions |
| `LICENSE`, `LICENSES/`, `REUSE.toml` | the mixed licence and its per-path mapping |

## Examples

Six same-seed pairs, generic prompt against the skill prompt: [examples/README.md](examples/README.md). The first pair is the two-girl swap the references warn about; the second is the bare artist name against `@wlop`.

| Tags, outfits swapped | Prose, outfits bound |
|---|---|
| ![two girls from a tag list](examples/01-two-girls-tags.webp) | ![two girls bound by prose](examples/01-two-girls-prose.webp) |

## Install

Clone the repo into your agent's skills directory and keep the folder name `anima-prompting`; the skill's `name` field matches it. Common destinations are `~/.claude/skills/` and `~/.omp/agent/skills/`, or the project's `.pi/agent/skills/`. If your client ships `agentskills`, run `agentskills validate anima-prompting` after the clone. Nothing compiles and there is no package to install beyond Python 3 and Pillow.

```bash
git clone https://github.com/rakshazi/anima-prompting
```

For a render, ComfyUI needs the three Anima files. `references/comfyui-install.md` has the folder map, the download commands and the licence.

## Use

- "Write an Anima prompt for a silver-haired girl in a white dress on a rainy city street."
- "Make a two-character scene: left girl short silver hair and a white dress, right girl long black hair and a red dress."
- "Turn this photo brief into a painterly Anima illustration with a non-anime look."
- "The background keeps coming back empty. Fix the prompt."
- "Give me an Anima 4koma about a girl who finds a cat."
- "What does `twintails` mean, and how many posts does it have?"
- "Render this at 1152x1728 with seed 424242 and show me the frame."
- "My Anima LoRA does nothing. What is wrong?"
- "Should I use Turbo v1.2, v1.2b, or Base with the Turbo LoRA?"
- "Write an explicit scene with the adult block and these tags."

## The adult file

> Taking advantage of the element of surprise to insert my very valuable handcrafted human comment:
> Yes, I know you are here for this one. And trust me, I ensure it is actually worth it, just don't expect proprietary models to use it, otherwise the skill is suitable for any provider.

`references/adult.md` is the explicit reference: the tested adult block, the anatomy and state vocabulary, the acts that rendered with their exact clauses, the contact-point rule, props and wardrobe, and the failure modes. It is technique for an explicit model, written for an agent that has to produce a working prompt.

## Credits

- Anima by CircleStone Labs and Comfy Org, built on NVIDIA Cosmos. The model card is authoritative for versions, settings and licence.
- Tag data from Danbooru and Gelbooru; the live lookup uses the Danbooru API.
- The Sakura Pastel LoRA by its CivitAI author (model 3018493), used for the measured strength band.
- The official Turbo, Highres/Aesthetic Boost and RL LoRAs by CircleStone Labs (CivitAI models 2560840, 2540444 and 2583128), used for the official LoRA table.
- The Greg Rutkowski Style LoRA by CircleStone Labs (CivitAI model 2536147), whose card supplies the training recipe.
- Prompting research: the MIT `Volnovik/anima-prompting` skill, CivitAI article 33857 ("Anima Generation Guide: Part 4, Prompting") and the Anima model card. Ideas only. The long-prompt, character-identity, tag-strength and Base-comparison sweeps came from that conversation, and each one was re-measured here.
- Post-count snapshot: generated from the Danbooru API on 2026-12-03 (`assets/tagcounts.json`), tag data WTFPL.
- Spelling cross-check: Gelbooru's autocomplete endpoint, 434 tag names probed on 2026-12-03. 351 of the 399 comparable names carry posts on both sites, 7 exist only on Gelbooru (`wink` is the big one, 115k) and 1 only on Danbooru (`looking away`); `taglookup.py --both` reports both counts and the spelling to use.
- ComfyUI by the ComfyUI project and its contributors.

## Licence

Mixed, per path:

- Markdown documentation: CC-BY-SA-4.0
- Code, tests, evals and configuration: GPL-3.0-or-later
- Assets and templates: CC0-1.0

Full texts are in `LICENSES/`, and `REUSE.toml` holds the per-path mapping. The Anima weights have their own non-commercial licence; see `references/comfyui-install.md`, "Licence".
