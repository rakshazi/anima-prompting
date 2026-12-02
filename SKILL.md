---
name: anima-prompting
description: >-
  Write, repair and render prompts for Anima, the 2B anime and illustration model: Danbooru/booru tags, score and
  quality tags, @artist style tags, multi-character scenes, 4koma and character sheets, Anima LoRAs, ComfyUI
  rendering, batch and seed sweeps. Use when the user asks for an Anima prompt or render, a
  booru-tag prompt, a score_7 or quality-tag question, an artist style, a two-girl or three-girl scene, a comic or
  design sheet, Anima LoRA strength or trigger words, a flat or empty-background fix, a tag spelling, a bad Anima
  frame that needs diagnosis, a first ComfyUI install or a missing Anima file, an img2img or masked edit on an
  existing anime frame, or a character who must stay the same across frames. Not for SDXL, Illustrious, Pony, Flux,
  Krea 2 or Midjourney prompts, or their LoRAs.
license: CC-BY-SA-4.0. Full text in LICENSE.
compatibility: >-
  Writing prompts and settings needs file reads only. Rendering needs python3 and a reachable ComfyUI (default
  http://127.0.0.1:8188, or $COMFY_URL) with the Anima diffusion file, encoder and VAE installed; Pillow for the
  webp and contact-sheet helpers. Reading a frame needs a client that can display images; a text-only client reports
  the path and says the frame was not judged.
metadata:
  version: "1.0.1"
  author: rakshazi
  source: https://github.com/rakshazi/anima-prompting
  tested-on: >-
    ComfyUI 0.47.0; anima-turbo-v1.2, anima-turbo-v1.2b and anima-base-v1.0; the official Turbo, Highres/Aesthetic
    Boost and RL LoRAs; qwen_3_06b_base as stable_diffusion; qwen_image_vae; 10 steps, CFG 1.0, er_sde/simple as
    the default, with five-seed sweeps for the quality prefix, `anime coloring`, v1.2b and the Turbo, Highres and
    RL LoRAs
---

# Anima Prompting

Anima is a 2B-parameter diffusion transformer for anime, illustration and non-photoreal art, built by CircleStone Labs with Comfy Org on top of NVIDIA Cosmos. Its text encoder is `qwen_3_06b_base`, a 0.6B Qwen3 model with an adapter that separates booru tags from prose, it reads tags and sentences together.

Use it for characters, scenes, styles, posters, comics and adult work. It will not render photorealism, it will not carry a paragraph of on-image text, and it is a different architecture from SDXL: SDXL, Illustrious, Pony and Flux LoRAs do not load.

## Mental model

- **Tags name things, prose places them.** `silver hair` says what; "the girl on the left has short silver hair" says who and where. A tag list with two girls swapped their outfits; the same facts in two sentences bound each feature to the correct girl.
- **Quality and score tags are a style dial.** `masterpiece, best quality, score_7` returns glossy modern anime, and the skill's older examples lead with it. The 1.2 card recommends omitting the prefix, because 1.2 already lands glossy and detailed; the card's Aesthetic note and the official Turbo LoRA card say score tags can push the frame into slop. A five-seed sweep on this box kept both variants detailed, with the prefix adding gloss and contrast on most seeds and changing little on two. Treat it as an optional gloss dial, and drop it for a flat, retro or print look.
- **`anime coloring` is the flat lever on 1.2.** The tag, alias `cel shading \(2d\)`, gives hard-edged 2D highlights and shadows and a simpler background. Across five seeds it kept the hoodie and the white dress while flattening the face and background, so put the outfit tags after it and check the frame.
- **The encoder is small and literal.** One visible fact per clause, plain nouns, names in place of pronouns. An occluded detail that you describe will be drawn.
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
- The 1.2 card tunes the checkpoint for 8 steps, CFG 1 and `euler`, and every new author example uses that pair. The tested default here stays 10 steps `er_sde`; an 8-step `euler` frame at 1024 took 10 s against 15 s and held.
- v1.2b is the flatter build: less shading and detail; the card puts it closer to Base and pitches it for style LoRAs. Load it with `--unet`; the presets stay on v1.2.
- The official Turbo LoRA turns Base into a fast sampler, and the Highres/Aesthetic Boost and RL LoRAs are finish levers. The strengths and uses are in `references/loras.md`, "Official LoRAs".
- Resolution 512 to 1536 per edge, both divisible by 16. A wide frame needs placement prose; 2048 works and costs time.
- Encoder `qwen_3_06b_base.safetensors` loaded as `stable_diffusion`; VAE `qwen_image_vae.safetensors`.
- CFG above 1 turns the negative branch on. Above 2 the frame starts to burn colour and simplify.
- The model card calls the sampler `euler_a`; ComfyUI lists it as `euler_ancestral`.
- `--preset` selects the model file and its steps and CFG; explicit steps, CFG, unet, encoder and VAE override it. The commands are in `references/rendering.md`.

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
masterpiece, best quality, score_7, safe, 1girl, solo, silver hair, blue eyes, white dress, standing, looking at viewer, simple background
```

Add the prose after the tags when the frame needs a room, a relation or a second person. Order inside a block is free; the block order is the convention.

On 1.2 the card recommends dropping the quality prefix and the score tag; the same tags minus that prefix read as the card's detailed 2.5D look. Add `anime coloring` when the brief wants flat traditional anime.

## Every prompt

1. Lowercase tags, spaces in place of underscores, escaped parentheses. `score_7` keeps its underscore, and so do the emote tags such as `›_‹`. Prose keeps normal English capitalization for character and series names.
2. Exactly one rating: `safe`, `sensitive`, `nsfw`, `explicit`.
3. `@` in front of every artist. A bare name did nothing; `@wlop` changed the whole frame.
4. One artist at a time, or two when a blend is wanted.
5. Weight only a concept that under-reacts, at 1.5 to 2.0, one clause at a time.
6. Add no SDXL negative at CFG 1. Above CFG 1, use the card negative.
7. Tags for identity, prose for relations: who is left, what is behind whom, who holds what.
8. Describe only what the camera can see. A hidden detail gets drawn.
9. Remove contradictions: `standing` with `lying`, `safe` with `explicit`, `simple background` with a detailed room.
10. Drop aspirational detail words. `highly detailed, ultra-detailed, intricate details` added no detail in the probe and softened the field.
11. For a LoRA, put its trigger at the front and pass the file on the model branch.

## End to end

1. **Check the server.** The health check is in `references/rendering.md`, "The scripts".
2. **Get the files.** A first install, a missing loader file or a LoRA: `references/comfyui-install.md`.
3. **Write the prompt.** Run the workflow below, then run `scripts/check_prompt.py`; its flags are in `references/rendering.md`, "The prompt check".
4. **Render.** The commands, the scenes schema and the seed sweep are in `references/rendering.md`. For a before-and-after, read `examples/README.md`.
5. **Read the webp.** Count the heads and limbs, check the face, the outfit, the background and any text, then give a verdict: `lands`, `lands with a flaw`, `needs help` or `fails`.
6. **Report.** The prompt, the settings, the frame path and the verdict. When no server is reachable, deliver the prompt, the settings and the exact command from `references/rendering.md`, and say the render did not happen. That is a complete answer.

## Workflow

1. **Classify** the brief: character, scene, style, layout, LoRA or adult.
2. **Read one route** from "Routes" below, the one that matches the class.
3. **Pin the request** in one sentence: subjects, count, action, place, style, rating, and anything that must be absent.
4. **Expand only what is unspecified.** Describe the elements the user asked for.
5. **Pick the form:** pure tags for a single character, hybrid for a scene, pure prose for a room or on-image text, a dataset route for non-anime art.
6. **Draft the tags** in block order. Look up any tag you are unsure of in `references/tags.md`.
7. **Add the prose block.** One sentence per person, in reading order, relations made explicit.
8. **Check the traps** in `references/core.md`, "Trap tags": `simple background`, `line art`, `wet`, `lace`, `high contrast`, `cel shading`, `blurry`.
9. **Set the rating** from the most explicit thing visible.
10. **Multi-character pass:** a full identity packet for every person, a feature for every person, the interaction clause last.
11. **Assemble and check:** run `scripts/check_prompt.py`; it names underscores, a missing or doubled rating, a `solo` count clash, unescaped parentheses and a `simple background` beside a location.
12. **Negative only above CFG 1.** At CFG 1, move the fix into the positive.
13. **Weight only when a concept under-reacts.** One clause, 1.5 to 2.0.
14. **Check against the pinned request.** Every asked element present, nothing invented that changes the scene.
15. **Emit or render** in the output shape below.

## When the brief contains

| Brief | Do this | Read |
|---|---|---|
| an anime character | count, identity packet, one pose, one place | `references/core.md`, "Character identity" |
| a known character | name, series, visible appearance; a tag when the character has real representation | `references/core.md`, "Character identity" |
| two or more characters | count, one sentence each, left to right, a feature for every person | `references/multi-character.md` |
| a named style | one `@artist` or one medium tag, then a same-seed A/B | `references/styles.md` |
| a non-anime or painterly look | put `deviantart` or `ye-pop` on line one and caption on line three | `references/core.md`, "Dataset tags" |
| a background that must not be empty | location, one or two anchors, depth prose, time and weather | `references/composition.md`, "Background construction" |
| on-image text | a short phrase in quotes; one or two words is reliable | `references/troubleshooting.md` |
| a LoRA | model-only chain, trigger at the front, same-seed strength ladder | `references/loras.md` |
| an edit to an existing frame | img2img for a restyle, a mask for a local change; denoise sets how much changes | `references/editing.md` |
| a bad result | strip to one subject and add blocks back one at a time | `references/troubleshooting.md` |
| a flat or retro look | drop the quality prefix, add a medium or era tag; on 1.2 add `anime coloring` for flat 2D anime | `references/styles.md` |
| a flatter, more neutral look for a style LoRA | 1.2b at 8 steps, `euler`, no quality tags | `references/styles.md` |
| a gloss and saturation boost at 1536 or 2048 | the official Highres/Aesthetic Boost at 1.0 | `references/loras.md` |
| a fast sampler on Base | the official Turbo LoRA at 1.0, 8 steps, `euler` | `references/loras.md` |
| a 4koma or strip | the panel count, `Panel N:` sentences, one identity at the top | `references/composition.md`, "4koma and comic panels" |
| an exact pose | one pose tag, then prose for the limb that carries the weight | `references/composition.md`, "Pose tags" |
| a character sheet | front, side and back views, `simple background` | `references/composition.md`, "Character design sheets" |
| an adult scene | the adult block, the act noun, the contact point, the camera that shows it | `references/adult.md` |
| a resolution outside 512-1536 | test one frame first; read the size note | `references/rendering.md`, "Sizes" |
| an SDXL, Pony or Flux LoRA | wrong base; use an Anima file | `references/loras.md` |

## Routes

The scripts are `comfy.py` (client), `render.py` (text-to-image), `edit.py` (img2img and inpaint), `check_prompt.py` (prompt check), `contact_sheet.py` (sheets) and `taglookup.py` (Danbooru). `rendering.md` carries the render commands, `editing.md` the edit commands, and `tags.md` the lookup commands.

- `references/core.md`: read before writing any prompt. Tag language, spelling, block order, quality and rating rules, artists, weights, dataset tags, trap tags, character identity, the model's limits.
- `references/tags.md`: read when a spelling, a meaning or a post count matters. The offline vocabulary and the live lookup.
- `references/composition.md`: read for camera, framing, pose tags, light, background construction, design sheets and 4koma.
- `references/multi-character.md`: read for two or more people: count, reading order, the bleed rule, the ceiling.
- `references/styles.md`: read for a look: the quality dial, the 1.2 no-quality default, `anime coloring`, a nine-artist index, medium tags, era, dataset routes and eight tested recipes.
- `references/loras.md`: read to install, wire, trigger or tune an Anima LoRA, including the official Turbo, Highres and RL files and the training recipe.
- `references/rendering.md`: read before a render: the commands, the graph, the scenes schema, the card variants, sizes, timings and the failure table.
- `references/editing.md`: read before an edit: img2img, masked inpaint, denoise, masks and the edit failure table.
- `references/comfyui-install.md`: read for a first install, a missing file, a CivitAI download, the official LoRAs or the licence.
- `references/troubleshooting.md`: read when a frame misfires: the strip-down, the seed sort and the symptom table.
- `references/adult.md`: read for an explicit scene: anatomy, acts, contact points, fluids, expressions, props, text bubbles, editing and the failure table.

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
masterpiece, best quality, score_7, safe, 1girl, solo, green eyes, black hoodie, sitting, windowsill, night, city lights, looking at viewer

The girl sits on a wide windowsill, one knee up, the hoodie loose over her hands. City lights fill the window behind her and a cool rim light traces her shoulder.

SETTINGS
turbo, 10 steps, CFG 1.0, er_sde, simple, 1024x1024, seed 424242
```

There is no NEGATIVE line at CFG 1, because the branch is inert. Above CFG 1, add the card negative after a `NEGATIVE` heading.

For a render, add the frame path and one verdict:

- `lands`: every asked element is present, with no defect that changes the read.
- `lands with a flaw`: one named defect, such as a hand or a sign, plus the one-clause fix.
- `needs help`: an asked element is missing; name it and the clause to add.
- `fails`: the subject, anatomy or composition is broken; strip to one subject per `references/troubleshooting.md`.

When the client cannot display images, report the path and say the frame was not judged. For a prompt-only answer, stop after the settings. When a frame misfires, change one clause and run four seeds before you reword the whole prompt: a defect on three or four seeds is the prompt, a defect on one is the seed.

Editing this skill: read AGENTS.md in this directory first.
