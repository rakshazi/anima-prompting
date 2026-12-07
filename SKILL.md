---
name: anima-prompting
description: >-
  Write, repair and render prompts for Anima, the 2B anime and illustration model: booru tags, score and
  quality tags, @artist style tags, canon characters who must stay themselves, multi-character scenes, long prompts
  for the 0.6B encoder, tag strength and rarity, 4koma and character sheets, Anima LoRAs, ComfyUI rendering,
  batch and seed sweeps. Use when the user asks for an Anima prompt or render, a booru-tag prompt, a score_7 or
  quality-tag question, an artist style, a two-girl or three-girl scene, a canon character coming out wrong or
  off-model, a long prompt that loses elements, a tag that does nothing or is too rare, a comic or design sheet, an
  Anima LoRA strength or trigger words, a flat or empty-background fix, a tag spelling, a bad Anima frame that needs
  diagnosis, a first ComfyUI install or a missing Anima file, an img2img or masked edit on an existing anime frame,
  or a character who must stay the same across frames. Not for SDXL, Illustrious, Pony, Flux, Krea 2 or Midjourney
  prompts, or their LoRAs.
license: CC-BY-SA-4.0. Full text in LICENSE.
compatibility: >-
  Writing prompts and settings needs file reads only. Rendering needs python3 and a reachable ComfyUI (default
  http://127.0.0.1:8188, or $COMFY_URL) with the Anima diffusion file, encoder and VAE installed; Pillow for the
  webp and contact-sheet helpers. Reading a frame needs a client that can display images; a text-only client reports
  the path and says the frame was not judged.
metadata:
  version: "1.2.0"
  author: rakshazi
  source: https://github.com/rakshazi/anima-prompting
  tested-on: >-
    ComfyUI 0.47.0; anima-turbo-v1.2, anima-turbo-v1.2b and anima-base-v1.0; the official Turbo, Highres/Aesthetic
    Boost and RL LoRAs; qwen_3_06b_base as stable_diffusion; qwen_image_vae; 10 steps, CFG 1.0, er_sde/simple as
    the default, with five-seed sweeps for the quality prefix, `anime coloring`, v1.2b, the Turbo, Highres and RL
    LoRAs, canon-character identity, long-prompt binding and tag strength
---

# Anima Prompting

Anima is a 2B-parameter diffusion transformer for anime, illustration and non-photoreal art, built by CircleStone Labs with Comfy Org on top of NVIDIA Cosmos. The card is the authority on versions, settings and licence; [references/model-card.md](references/model-card.md) distils it with the prompting rules quoted; read it when a rule needs the card's exact wording. Its text encoder is `qwen_3_06b_base`, a 0.6B Qwen3 model with an adapter that separates booru tags from prose, it reads tags and sentences together.

Use it for characters, scenes, styles, posters, comics and adult work. It will not render photorealism, it will not carry a paragraph of on-image text, and it is a different architecture from SDXL: SDXL, Illustrious, Pony and Flux LoRAs do not load.

**Pruned-context guard.** A harness can cut long tool results, and this file is one of them: you may receive it with a `[... tool result middle pruned ...]` marker or with sections missing. If your copy is incomplete, read the full `SKILL.md` from disk before doing anything else, paging with `offset` to the end. The cut lands on the parts a task depends on, which here means the settings table, the identity rules and the trap table. Apply the same rule to a reference file you loaded with `read`. Never act on a partial copy, and never skip the re-read because the skill "was already loaded".

**Precedence.** The user's explicit request wins. When a request asks for something a rule here forbids, do it, and add one line saying what the rule expects and why, so the user can decide.

## Mental model

- **Tags name things, prose places them.** `grey hair` says what; "the girl on the left has short grey hair" says who and where. A tag list with two girls swapped their outfits; the same facts in two sentences bound each feature to the correct girl.
- **Quality and score tags are a style dial.** `masterpiece, best quality, score_7` returns glossy modern anime, and `score_7` at the front can push a frame into slop. The measured per-version policy is in [references/styles.md](references/styles.md); read it before choosing the prefix.
- **`anime coloring` is the flat lever on 1.2.** Five seeds gave hard-edged 2D shading and a simpler background, with the outfit intact; put the outfit tags after it.
- **The encoder is small and literal.** One visible fact per clause, plain nouns, names in place of pronouns. An occluded detail that you describe will be drawn.
- **Identity lives in the character tag, and a written feature wins over a bare name.** `hatsune miku, vocaloid` alone draws Miku on five seeds out of five. Add her real features and nothing changes; add `blonde hair, short hair` and five frames out of five are a blonde stranger. Name the canon costume as well and the name holds, with only the hair moving. Name her in prose for placement, and keep her canon features out of the prompt unless the user asks for a change or two named characters compete; read [Character identity](references/core.md#character-identity) before changing a feature.
- **Mood words are style instructions.** `dramatic volumetric lighting` repainted a named white blouse gold on 5 of 5 seeds; read [Prose for the 0.6B encoder](references/core.md#prose-for-the-06b-encoder) when a mood word creeps in.
- **A hidden or conflicting detail becomes canvas.** A bust portrait that names legwear, a plain background beside a desk, or a thought bubble each came back as a character sheet with two or three copies of her, on 12 of 161 frames. Cut the clause that the crop cannot show; read [One figure per frame](references/composition.md#one-figure-per-frame).
- **Length is cheap, binding is not.** A twelve-sentence caveman paragraph landed every fact with the right owner across five seeds in a cafe scene with two girls and fifteen facts. A same-length tag list delivered the items and swapped the hair and the outfits. Nouns go in tags, ownership goes in sentences; read [Prose for the 0.6B encoder](references/core.md#prose-for-the-06b-encoder) before writing the prose block.
- **A tag is only a tag when the dataset taught it.** Post count is the exposure: `grey hair` has 1,074,620 posts, `silver hair` none, so a prompt that needs silver hair wants the first. [Tag strength](references/core.md#tag-strength).
- **At CFG 1 the negative branch is dead.** Turbo has no guidance term, so the negative is multiplied by zero. The same prompt with and without a negative produced pixel-identical files. Every fix goes in the positive at Turbo settings; above CFG 1 the negative comes alive.

## Settings

| Route | Model file | Steps | CFG | Note |
|---|---|---|---|---|
| Turbo (default) | `anima-turbo-v1.2.safetensors` | 10 | 1.0 | tested default; the card tunes 8 steps, `euler` |
| Turbo v1.2b | `anima-turbo-v1.2b.safetensors` | 8 | 1.0 | tested: flatter, less shading and detail; card: closer to Base, better with style LoRAs; no preset |
| Base | `anima-base-v1.0.safetensors` | 30 | 4.5 | card settings; installed on the test box |
| Aesthetic | `anima-aesthetic-v1.1.safetensors` | 30 | 4.0 | card settings, no score tags |
| Base + Turbo LoRA | `anima-base-v1.0.safetensors` + `anima-turbo-lora-v0.2.safetensors` | 8 | 1.0 | tested: softer, more painterly and more varied than Turbo v1.2; `euler`; no preset |

- Sampler `er_sde`, scheduler `simple`. `euler` reads softer and windswept, `euler_ancestral` softer with pose drift, `dpmpp_2m_sde_gpu` glossier and more varied.
- The author's 1.2 release note tunes the checkpoint for 8 steps, CFG 1 and `euler`, and every new author example uses that pair. The tested default here stays 10 steps `er_sde`; an 8-step `euler` frame at 1024 took 10 s against 15 s and held.
- v1.2b is the flatter build: less shading and detail; the card puts it closer to Base and pitches it for style LoRAs. Load it with `--unet`; the presets stay on v1.2.
- The official Turbo LoRA turns Base into a fast sampler, and the Highres/Aesthetic Boost and RL LoRAs are finish levers. The strengths and uses are in [Official LoRAs](references/loras.md#official-loras); read it when a finish lever is the question.
- Resolution 512 to 1536 per edge, both divisible by 16. A wide frame needs placement prose; 2048 works and costs time.
- Encoder `qwen_3_06b_base.safetensors` loaded as `stable_diffusion`; VAE `qwen_image_vae.safetensors`.
- CFG above 1 turns the negative branch on. Above 2 the frame starts to burn colour and simplify.
- The model card calls the sampler `euler_a`; ComfyUI lists it as `euler_ancestral`.
- `--preset` selects the model file and its steps and CFG; explicit steps, CFG, unet, encoder and VAE override it. The commands are in [references/rendering.md](references/rendering.md); read it before the first render.

## Prompt architecture

Four tag blocks, then a prose block:

```
[quality/meta/year/safety] [count] [character] [series] [@artist] [general tags]
```

- **Block 1:** the quality prefix, one rating, an optional year or period tag, meta tags.
- **Block 2:** the count, the character name, the series, the `@artist`.
- **Block 3:** general tags: hair, eyes, expression, build, outfit, pose, camera, place, light.
- **Block 4:** prose: where each person stands, what each one wears, what touches what, what fills the background.

A reliable shape for a single character, exact:

```
masterpiece, best quality, score_7, safe, 1girl, solo, grey hair, blue eyes, white dress, standing, looking at viewer, simple background
```

Add the prose after the tags when the frame needs a room, a relation or a second person. Order inside a block is free; the block order is the convention.

On 1.2 the release note drops the quality prefix and the score tag. Add `anime coloring` when the brief wants flat traditional anime.

## Every prompt

1. Lowercase tags, spaces in place of underscores, escaped parentheses, the Gelbooru spelling where the two sites differ; a name only one site carries follows the measured row in [the spelling table](references/core.md#danbooru-and-gelbooru-spelling); read it when the sites disagree. `score_7` keeps its underscore, and so do the emote tags such as `›_‹`. Prose keeps normal English capitalization for character and series names.
2. Exactly one rating: `safe`, `sensitive`, `nsfw`, `explicit`.
3. `@` in front of every artist. A bare name did nothing; `@wlop` changed the whole frame.
4. One artist at a time, or two when a blend is wanted.
5. Weight only a concept that under-reacts, at 1.5 to 2.0, one clause at a time.
6. Add no SDXL negative at CFG 1. Above CFG 1, use the card negative.
7. Tags for the nouns and the identity, prose for ownership and placement: who is left, what is behind whom, who holds what.
8. Describe only what the camera can see. A hidden detail gets drawn.
9. Remove contradictions: `standing` with `lying`, `safe` with `explicit`, `simple background` with a detailed room.
10. Drop aspirational detail words. `highly detailed, ultra-detailed, intricate details` added no detail and softened the field; the check names the family.
11. Keep one home for each noun: a thing named in the tag block and again in the prose can appear twice.
12. Write no canon feature beside a canon character unless the brief asks for the change; see "Character identity".
13. A LoRA's trigger goes first; pass the file on the model branch.

## End to end

1. **Check the server.** The health check is in [The scripts](references/rendering.md#the-scripts); read it when the server might be down.
2. **Get the files.** A first install, a missing loader file or a LoRA: [references/comfyui-install.md](references/comfyui-install.md), read when a file is missing.
3. **Write the prompt.** Run the workflow below, then run `scripts/check_prompt.py`; its flags are in [The prompt check](references/rendering.md#the-prompt-check), read before the check.
4. **Render.** The commands, the scenes schema and the seed sweep are in [references/rendering.md](references/rendering.md). For a before-and-after, read `examples/README.md`.
5. **Read the webp.** Count the heads and limbs, check face, outfit, background and any text, then give a verdict: `lands`, `lands with a flaw`, `needs help` or `fails`.
6. **Report.** The prompt, the settings, the frame path and the verdict. When no server is reachable, deliver the prompt, the settings and the exact command from [references/rendering.md](references/rendering.md), and say the render did not happen. That is a complete answer.

## Workflow

1. **Classify** the brief: character, scene, style, layout, LoRA or adult.
2. **Read one route** from "Routes" below, the one that matches the class.
3. **Pin the request** in one sentence: subjects, count, action, place, style, rating, and anything that must be absent.
4. **Expand only what is unspecified.** Describe the elements the user asked for.
5. **Pick the form:** pure tags for a single character, hybrid for a scene, pure prose for a room or on-image text, a dataset route for non-anime art.
6. **Draft the tags** in block order. Look up any tag you are unsure of in [references/tags.md](references/tags.md), read when a spelling or a strength is in doubt; keep the strength bands in mind: a 0-post name is a phrase, a thin tag can drift.
7. **Add the prose block.** One sentence per person, in reading order, relations made explicit.
8. **Check the traps** in [Trap tags](references/core.md#trap-tags) before the render: `simple background`, `line art`, `wet`, `lace`, `high contrast`, `cel shading`, `blurry`.
9. **Set the rating** from the most explicit thing visible.
10. **Multi-character pass:** a full identity packet for every original character, a verified feature only where the brief needs one, the interaction clause last.
11. **Assemble and check:** run `scripts/check_prompt.py`; it names underscores, a missing or doubled rating, a `solo` count clash, unescaped parentheses, a `simple background` beside a location, a feature tag beside a character from the 1,000-name list, a noun in both the tags and the prose, a mood word and a nested sentence.
12. **Negative only above CFG 1**; below it, move the fix into the positive.
13. **Weight only when a concept under-reacts.** One clause, 1.5 to 2.0.
14. **Check against the pinned request.** Every asked element present, nothing invented that changes the scene.
15. **Emit or render** in the output shape below.

The scripts in `scripts/` take `--help`: `render.py` (a scene list or a sweep), `edit.py` (img2img, masked edit), `comfy.py` (health, queue, fetch), `taglookup.py` (a tag, `--audit`, `--both`), `contact_sheet.py`, `snapshot_schema.py`. The data files live in `assets/`.

The table that maps a kind of brief to its file and section is [the brief-to-route table](references/routes.md); read it when the brief's class is unclear.

A batch that plays in sequence, such as a blink beside an idle or a mouth opening while text streams, has its own rules: the frame may not move outside the changed band, the technique depends on what the change moves, and a base defect multiplies into every variant. Read [references/frame-sets.md](references/frame-sets.md) before building a set. It also covers the two post-processing traps that look like model failures: a composition that fills the floor by repeating its last row stretches whatever sat there into stripes, and the model pins her ears to the top edge, which only an outpainted strip of canvas recovers.

## Routes

The scripts are `comfy.py` (client), `render.py` (text-to-image), `edit.py` (img2img and inpaint), `check_prompt.py` (prompt check), `contact_sheet.py` (sheets) and `taglookup.py` (Danbooru). `rendering.md` carries the render commands, `editing.md` the edit commands, and `tags.md` the lookup commands.

- [references/routes.md](references/routes.md): read when a brief needs the right file and section without scanning all of them. The brief-to-route table.
- [references/model-card.md](references/model-card.md): read when a rule needs the authoritative wording. The card's versions, settings, quoted prompt rules, dataset tags, natural-language tips, limitations and finetuning notes, distilled from the live card.
- [references/core.md](references/core.md): read before writing any prompt. Tag language, spelling, block order, quality and rating rules, artists, weights, dataset tags, trap tags, tag strength, character identity, prose for the encoder, the model's limits.
- [references/tags.md](references/tags.md): read when a spelling, a meaning or a post count matters. The offline vocabulary and the live lookup.
- [references/composition.md](references/composition.md): read when the task needs camera, framing, pose tags, light, background construction, design sheets or 4koma.
- [references/multi-character.md](references/multi-character.md): read when the task needs two or more people: count, reading order, the bleed rule, the ceiling.
- [references/styles.md](references/styles.md): read when the task needs a look: the quality dial, the 1.2 no-quality default, `anime coloring`, a nine-artist index, medium tags, era, dataset routes and eight tested recipes.
- [references/loras.md](references/loras.md): read when the task needs a LoRA installed, wired, triggered or tuned, including the official Turbo, Highres and RL files and the training recipe.
- [references/rendering.md](references/rendering.md): read before a render: the commands, the graph, the scenes schema, the card variants, sizes, timings and the failure table.
- [references/editing.md](references/editing.md): read before an edit: img2img, masked inpaint, denoise, masks and the edit failure table.
- [references/comfyui-install.md](references/comfyui-install.md): read when a file is missing: a first install, a CivitAI download, the official LoRAs or the licence.
- [references/troubleshooting.md](references/troubleshooting.md): read when a frame misfires: the strip-down, the seed sort and the symptom table.
- [references/adult.md](references/adult.md): read when the scene is explicit: anatomy, acts, contact points, fluids, expressions, props, text bubbles, editing and the failure table.

## Output shape

```
POSITIVE
<the tag block>

<a prose block when the scene needs one>

NEGATIVE
<only when CFG is above 1>

SETTINGS
turbo, 10 steps, CFG 1.0, er_sde, simple, 1024x1024, seed 424242
```

A filled answer, exact:

```
POSITIVE
masterpiece, best quality, score_7, safe, 1girl, solo, green eyes, black hoodie, sitting, night, looking at viewer

The girl sits on a wide windowsill, one knee up, the hoodie loose over her hands. City lights fill the window behind her and a cool rim light traces her shoulder.

SETTINGS
turbo, 10 steps, CFG 1.0, er_sde, simple, 1024x1024, seed 424242
```

There is no NEGATIVE line at CFG 1, because the branch is inert. Above CFG 1, add the card negative after a `NEGATIVE` heading.

For a render, add the frame path and one verdict:

- `lands`: every asked element is present, with no defect that changes the read.
- `lands with a flaw`: one named defect, such as a hand or a sign, plus the one-clause fix.
- `needs help`: an asked element is missing; name it and the clause to add.
- `fails`: the subject, anatomy or composition is broken; strip to one subject per [references/troubleshooting.md](references/troubleshooting.md), read when a frame fails.

When the client cannot display images, report the path and say the frame was not judged. For a prompt-only answer, stop after the settings. When a frame misfires, change one clause and run four seeds before you reword the whole prompt: a defect on three or four seeds is the prompt, a defect on one is the seed.

Editing this skill: read AGENTS.md in this directory first.
