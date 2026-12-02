# Worked examples

Six same-seed pairs. The left frame is the plausible generic prompt, the right frame is what this skill does instead. Every frame is 1024x1024, seed 424242, 10 steps, CFG 1.0, `er_sde` / `simple`, on `anima-turbo-v1.2`. The prompts are exact, so a clone can rerun either side.

| Pair | What the pair shows |
|---|---|
| [Two girls](#two-girls) | a tag list swaps the outfits; one sentence per girl binds them |
| [Artist](#artist) | a bare artist name does nothing; `@wlop` changes the rendering |
| [4koma](#4koma) | a panel count without panel sentences gives four copies; panel sentences give a strip |
| [Character sheet](#character-sheet) | a bare request gives two views; named views give three |
| [Background](#background) | `simple background` alone gives a void; a location and depth prose give a street |
| [LoRA](#lora) | the same seed with and without Sakura Pastel at 0.8 |

## Two girls

| Generic | Skill |
|---|---|
| ![two girls from a tag list, outfits swapped](01-two-girls-tags.webp) | ![two girls bound by per-person sentences](01-two-girls-prose.webp) |

```text
masterpiece, best quality, score_7, safe, 2girls, silver hair, black hair, white dress, red dress, standing in a park, looking at viewer
```

```text
masterpiece, best quality, score_7, safe, 2girls, standing in a park. The girl on the left has short silver hair and a white dress. The girl on the right has long black hair and a red dress. Both look at the viewer.
```

The tag list gave the left girl the black hair and the red dress, the swap the reference warns about. The prose sentence put silver and white on the left, black and red on the right. Order in the tag list says nothing about order in the frame; `references/multi-character.md` has the rule.

## Artist

| Generic | Skill |
|---|---|
| ![bare artist name, no style change](02-artist-bare.webp) | ![at-prefixed artist tag with the WWLO signature](02-artist-at.webp) |

```text
masterpiece, best quality, score_7, safe, 1girl, solo, silver hair, blue eyes, white dress, upper body, looking at viewer, simple background, wlop
```

```text
masterpiece, best quality, score_7, safe, 1girl, solo, silver hair, blue eyes, white dress, upper body, looking at viewer, simple background, @wlop
```

The bare name returned the default anime face. `@wlop` returned the painterly rendering, the ornate silver dress and the artist's signature. The `@` is the tag, and it belongs in the artist block; `references/styles.md` has the audition protocol.

## 4koma

| Generic | Skill |
|---|---|
| ![four identical portraits](03-4koma-tags.webp) | ![four panels with distinct actions](03-4koma-panels.webp) |

```text
masterpiece, best quality, score_7, safe, 4koma, comic, four panels, 1girl, solo, silver hair, blue eyes, white dress
```

```text
4koma, comic, four panels, 1girl, solo, silver hair, blue eyes, white dress. Panel 1: she stands in a park. Panel 2: she sits on a bench. Panel 3: she looks at the viewer. Panel 4: she smiles.
```

The panel count made a 2x2 grid of four copies. The `Panel N:` sentences made four different moments of one character. The second prompt drops the quality prefix on purpose, which is the tested 4koma recipe in `references/composition.md`, "4koma and comic panels".

## Character sheet

| Generic | Skill |
|---|---|
| ![front and back views](04-sheet-bare.webp) | ![front, three-quarter and back views](04-sheet-views.webp) |

```text
masterpiece, best quality, score_7, safe, character design sheet, 1girl, solo, silver hair, blue eyes, white dress
```

```text
character design sheet, front view, side view, back view, expression sheet, multiple views of the same character, 1girl, silver hair, blue eyes, white dress, simple background
```

The bare request gave a front and a back view. The named views gave front, three-quarter and back on a clean background. The expression page is still missing: expressions need their own frame, or a second sheet with `expression sheet` alone. That limit is recorded in `references/composition.md`, "Character design sheets".

## Background

| Generic | Skill |
|---|---|
| ![white void behind the character](05-background-tag.webp) | ![city street with signs and depth](05-background-prose.webp) |

```text
masterpiece, best quality, score_7, safe, 1girl, solo, silver hair, blue eyes, white dress, standing, looking at viewer, simple background
```

```text
masterpiece, best quality, score_7, safe, 1girl, solo, silver hair, blue eyes, white dress, standing, city street, looking at viewer, A silver-haired girl stands in the foreground of a busy city street. Shop signs and wet pavement fill the middle ground, and tall buildings fade into the distance behind her.
```

`simple background` is a location word, and alone it wins. The location tag plus one prose sentence for the middle ground and the distance produced the street. Adding `scenery, detailed background` to the bare location helped less than the prose; `references/composition.md`, "Background construction" has the comparison.

## LoRA

| Generic | Skill |
|---|---|
| ![the base render without the LoRA](06-lora-off.webp) | ![Sakura Pastel at 0.8 with the trigger](06-lora-on.webp) |

```text
masterpiece, best quality, score_7, safe, 1girl, solo, silver hair, blue eyes, white dress, standing, looking at viewer, simple background
```

```text
skrpastel, masterpiece, best quality, score_7, safe, 1girl, solo, silver hair, blue eyes, white dress, standing, looking at viewer, simple background
```

The skill frame is the same seed with `sakuraPastel_anima_v1.safetensors:0.8` on `LoraLoaderModelOnly`, the trigger `skrpastel` at the front of the prompt. The palette softens, the hair takes a lavender tint and the rendering turns pastel. The wiring and the measured band are in `references/loras.md`; the command is in `references/rendering.md`.

## Rerun a pair

`examples/scenes.json` holds the three scene prompts that fit the scenes schema. For a pair, pass each prompt with `--seed 424242 --size 1024x1024`; the LoRA frame adds `--lora "sakuraPastel_anima_v1.safetensors:0.8"`. The images and the JSON are CC0; the text is CC-BY-SA-4.0.
