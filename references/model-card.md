# Anima, the official model card, distilled

Source: https://huggingface.co/circlestone-labs/Anima (README fetched 2026-12-03, repo revision `1bb9a04`), plus the author's CivitAI release notes for each version (model 2458426). This file quotes the card where the wording matters and stays close to it elsewhere; the live card is the authority whenever this file and the card disagree.

Model licence: CircleStone Labs Non-Commercial License. Outputs may be used commercially; the weights and derivatives may not, outside the carve-outs in the licence.

## What it is

A 2 billion parameter text-to-image model built by CircleStone Labs with Comfy Org, derived from `nvidia/Cosmos-Predict2-2B-Text2Image`. Focused on anime concepts, characters and styles, plus a wide range of other non-photorealistic content. It will not work well at realism.

Training: several million anime images plus about 800k non-anime artistic images. No synthetic data. Anime knowledge cut-off: September 2025.

Text encoder: `qwen_3_06b_base`, a 0.6B Qwen3 language model, with an adapter that separates booru tags from prose. The model is trained on Danbooru-style tags, natural language captions, and combinations of both.

## Versions

| Version | Card wording | Notes from the release note |
|---|---|---|
| Anima-Base | The pretrained, unrefined base model. Maximum flexibility, diversity and style adherence. LoRAs should be trained using this version. | Default style is plain and neutral, especially without artist or quality tags. |
| Anima-Aesthetic | Fine-tuned for better consistency and a higher quality default art style. v1.0b is an aesthetics-only full finetune, without the style adjustment and stabilization LoRAs merged in. | The author prefers 1.0 over 1.0b; 1.0b tends toward a 2.5D, shiny, plastic look. |
| Anima-Turbo | Distilled for fast generations. Use at CFG 1 and 8-12 steps. The distillation gives a strong default style and reduces diversity. | The author recommends starting with Turbo. 1.2 is trained for 8 steps, CFG 1, `euler`; 1.2b is flatter, more neutral and pitched at style LoRAs. |

## Generation settings

- Resolution: 512² to 1536² per edge.
- Steps and CFG: 30-50 steps at CFG 4-5 for Base and Aesthetic.
- Samplers the author names: `er_sde` (neutral, flat colours, sharp lines, the author's default), `euler_a` (softer, thinner lines, tolerates a higher CFG), `dpmpp_2m_sde_gpu` (more variety, can get wild), `euler` (basic, more creative than `er_sde`, good with Turbo and Aesthetic).
- Painterly or realistic texture: the `beta57` scheduler (ComfyUI RES4LYF pack) emphasises low-noise timesteps.

## Prompting rules, quoted

- "Use lowercase for tags, and spaces instead of underscores. Score tags are the only tags that use underscores."
- Recommended positive prefix: `masterpiece, best quality, score_7, safe, `
- Recommended negative: `worst quality, low quality, score_1, score_2, score_3, artist name, blurry, jpeg artifacts, chromatic aberration`
- "When using a tag that is different between Danbooru and Gelbooru, prefer the Gelbooru version."
- "Prompt weighting works, but needs a weight higher than typically used for SDXL. Example: `(chibi:2)`"
- Tag order: `[quality/meta/year/safety tags] [1girl/1boy/1other etc] [character] [series] [artist] [general tags]`. Within a section the order is free.
- Tag dropout: "The model was trained with random tag dropout. You don't need to include every single relevant tag for the image."

### Aesthetic version

Anima-Aesthetic is fine-tuned only on high quality images with the quality tags stripped from the captions. Quality tags are unnecessary, though `masterpiece, best quality, ` is safe to leave in. The card recommends no `score_*` tags in the positive or the negative: "the score tags can push it too hard into slop territory".

### Turbo v1.2 release note

"Trained specifically for 8 steps, CFG 1, Euler sampler. Euler ancestral also works for a softer look. I recommend not using ANY quality tags (even masterpiece, best quality), and only adding them if you think it improves that particular prompt. By default, the model already tends towards a 'high quality', 2.5D-ish, detailed style. It responds strongly to 'anime coloring' if you want a flatter, more traditional anime aesthetic."

### Tag families

- Quality, human score: `masterpiece`, `best quality`, `good quality`, `normal quality`, `low quality`, `worst quality`.
- Quality, PonyV7 aesthetic model: `score_9` down to `score_1`. Either family, both, or neither; all combinations work.
- Time: `year 2025`, `year 2024`, ... and period tags `newest`, `recent`, `mid`, `early`, `old`.
- Meta: `highres`, `absurdres`, `anime screenshot`, `jpeg artifacts`, `official art`.
- Safety: `safe`, `sensitive`, `nsfw`, `explicit`.
- Artist: prefix every artist with `@`. "**You must put @ in front of the artist.** The effect will be very weak if you don't."

### The card's full tag example

`year 2025, newest, normal quality, score_5, highres, safe, 1girl, oomuro sakurako, yuru yuri, @nnn yryr, smile, brown hair, hat, solo, fur-trimmed gloves, open mouth, long hair, gift box, fang, skirt, red gloves, blunt bangs, gloves, one eye closed, shirt, brown eyes, santa costume, red hat, skin fang, twitter username, white background, holding bag, fur trim, simple background, brown skirt, bag, gift bag, looking at viewer, santa hat, ;d, red shirt, box, gift, fur-trimmed headwear, holding, red capelet, holding box, capelet`

## Dataset tags

Two non-anime datasets were added to the training: LAION-POP (`ye-pop`) and DeviantArt, both filtered to exclude photos. Captions from them carry a dataset tag at the very beginning of the prompt, followed by a newline. The optional second line is the alt-text (`ye-pop`) or the work title (`deviantart`).

```
ye-pop
For Sale: Others by Arun Prem
Abstract, oil painting of three faceless, blue-skinned figures. Left: white, draped figure; center: yellow-shirted, dark-haired figure; right: red-veiled, dark-haired figure carrying another. Bold, textured colors, minimalist style.
```

```
deviantart
Flame
Digital painting of a fiery dragon with glowing yellow eyes, black horns, and a long, sinuous tail, perched on a glowing, molten rock formation.
```

## Natural language, quoted

- "Follow standard English capitalization rules for character and series names."
- "If using pure natural langauge, more descriptive is better. Aim for at least 2 sentences. Extremely short prompts can give unexpected results."
- "You can mix tags and natural language in arbitrary order."
- "You can put quality / artist tags at the beginning of a natural language prompt."
- "Name a character, then describe their basic appearance." The card's example: `Digital artwork of Fern from Sousou no Frieren, with long purple hair and purple eyes, wearing a black coat over a white dress with puffy sleeves...`
- "This is extra important when prompting for multiple characters. If you just list off character names with no description of appearance, the model can get confused."

The last two rules are the card's own instruction to describe a named character's appearance. What this skill adds is the measured consequence: a described feature overrides the character tag, so the feature has to be right. See [Character identity](references/core.md#character-identity).

## Limitations, quoted

- "The model doesn't do realism well. This is intended."
- "The model may generate undesired content, especially if the prompt is short or lacking details. Avoid this by using the appropriate safety tags in the positive and negative prompts, and by writing sufficiently detailed prompts."
- "The model isn't great at text rendering. It can generally do single words and sometimes short phrases, but lengthy text rendering won't work well."
- "The base version is a true base model. It hasn't been aesthetic tuned on a curated dataset. The default style is very plain and neutral."

## Finetuning tips, quoted

- "**Don't train the LLM adapter.**" In `diffusion-pipe`, `llm_adapter_lr=0`; sd-scripts has an equivalent. "The adapter itself contains a surprising amount of knowledge and is easy to degrade by training it."
- "Use a low learning rate. For a rank 32 LoRA, start with 2e-5 and adjust up or down from there."
- "The model has an extremely large and diverse amount of visual concepts baked in already. A light touch is all you need."

The training recipe this skill uses is in [references/loras.md](references/loras.md).
