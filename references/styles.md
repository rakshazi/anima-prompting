# Style: the levers that move the look

Style comes from four places, in descending order of strength: the dataset route, an `@artist` tag, a medium or style tag, and the quality prefix. Set them in that order. The tag syntax is in [references/core.md](references/core.md); the scene and camera are in [references/composition.md](references/composition.md).

## The quality prefix is a style dial

The same subject with and without the prefix is two different models:

| Prefix | Look |
|---|---|
| none | desaturated, blue-grey, painterly texture, softer face |
| `masterpiece, best quality` | glossy modern anime, bright skin, clean ground |
| plus `score_7` | nearly the same as the pair, slightly softer hair |
| plus `highres, absurdres` | more gloss, brighter, higher-contrast detail |

So the prefix is the first thing to remove when the brief asks for flat, retro, vintage, painterly or print-like work. Keep the safety rating when the frame needs one. On Aesthetic the quality words are redundant and the score tags are counterproductive; that rule is a card claim and is labelled in [references/core.md](references/core.md).

The author's 1.2 release note recommends no quality tags: the version is already tuned toward a detailed 2.5D look. The Aesthetic note and the Turbo LoRA card say score tags push the frame into slop. On a 1024 character scene at 8 steps with `euler` across five seeds, both variants read as detailed; the prefix added gloss and contrast on most seeds and changed little on two, so on 1.2 the prefix is an optional gloss dial and `score_7` is off by default. Turbo v1.2b is flatter still: five seeds on this box and the author's same-seed grid show less shading and detail than 1.2; the card puts it closer to Base and pitches it for style LoRAs. Use 1.2 for detail and 1.2b when a style LoRA needs room, both at 8 steps, `euler`, CFG 1.

## Artist tags

An artist tag is the strongest style switch that fits in one token, and the `@` makes it work. The rows below were measured on Turbo v1.2 at 10 steps, CFG 1; an artist A/B runs on the checkpoint you will ship. The four measured frames, same subject and seed:

| Tag | Look |
|---|---|
| `@wlop` | painterly semi-real face, red lips, jeweled gown, dark teal ground, a signature mark in the corner |
| `@kantoku` | round-eyed cute twintails, pastel light, lace top |
| `@ask \(artist\)` | sharp mature face, red eyeshadow, white high-neck blouse, darker light |
| `@guweiz` | semi-real face, cinematic soft light, dark ground, a calm expression |
| `@rossdraws` | glossy large eyes, sparkle, polished high-collar look |
| `@sakimichan` | glossy semi-real face, mature features, deep neckline |
| `@krenz cushart` | painterly, muted violet, rougher edges, a camisole |
| `@yoshitaka amano` | cool sharp line, pale palette, ornate high collar |
| `@range murata` | flat retro anime, simplified shapes, a ribbon |
| `@wlop, @kantoku` | a blend: twintails, painterly shading, lace |

Each row is a same-subject, same-seed frame: the first four at 1024x1024, the next six at 512x512. Every one changed the face, the palette or the line weight, so the tag is a real lever and not a colour wash. One artist at a time is the reliable unit. Two can blend when one alone is too narrow. Watch the corners: `@wlop` signed the frame. The bare name without `@` did nothing, so the syntax rule is in [Artist tags](references/core.md#artist-tags).

An audition takes one minute at 512: fix the subject block, the camera and the seed, render one artist per frame, and compare the face, the palette and the line. Keep the tag that changes the read, drop the one that only tints the frame. A tag that produces a signature is still usable; crop the corner or accept it, because `no text` is weak against a trained mark.

## Style and medium tags

The eight tested recipes below each held together, except the era recipe. The tags that did the work:

| Tag family | Examples | What they gave |
|---|---|---|
| anime still | `anime screenshot`, `official art`, `highres` | a framed anime still, environment included |
| anime coloring | `anime coloring`, `cel shading \(2d\)` | hard-edged 2D highlights and shadows, a flat traditional anime look |
| watercolour | `watercolor \(medium\)`, `traditional media`, `paper texture`, `soft edges` | paper grain, soft edges, painted face |
| oil | `oil painting \(medium\)`, `impasto`, `canvas texture`, `thick brush strokes` | canvas grain, thick paint, painted face |
| ink | `lineart`, `monochrome`, `ink` | black-and-white line drawing, ink splatter |
| western comic | `western comics \(style\)`, `comic book`, `halftone`, `bold outlines` | halftone shading, heavy outline |
| retro | `1980s \(style\)`, `retro artstyle`, `film grain`, `muted palette` | muted grain; the face stayed modern |
| painterly digital | `digital painting`, `painterly`, `visible brush strokes`, `soft light` | loose brushwork, soft light |
| flat poster | `flat color`, `vector art`, `minimal shading`, `poster`, `bold shapes` | flat fills, bold shapes, poster colour |

The medium tags are `(medium)` tags with escaped parentheses. Keep the escape; the prompt form is `oil painting \(medium\)`, and a raw `oil painting (medium)` adds two loose parenthetical tokens.

`anime coloring` is the flat lever on 1.2. Across five seeds on a hoodie and a white-dress prompt it produced hard-edged highlights and shadows, a simpler background and a flatter face, and kept the outfit. It pairs with the card's no-quality default: drop the prefix, add `anime coloring`, and keep `safe` and the scene nouns.

## Year and period tags

`year 2025`, `year 2024`, `newest`, `recent`, `mid`, `early`, `old` steer era. In the one era probe, `1980s \(style\)` with `retro artstyle, film grain, muted palette` produced muted grain and a modern face: the palette moved, the era did not arrive. Treat an era tag as a palette hint, pair it with a medium tag or an artist from that era, and check the frame before you trust the label.

## The dataset routes

Two routes reach the non-anime training data, and they are stronger than any style tag:

| Route | Use for |
|---|---|
| `deviantart` | digital painting, concept art, painterly illustration, a titled work |
| `ye-pop` | abstract, editorial, gallery-like art, an alt-text caption |

The syntax and the tested captions are in [Dataset tags](references/core.md#dataset-tags). The decision rule: when the brief asks for a non-anime look and the anime prior keeps winning, route first and add style tags second.

## Eight tested recipes

Each line is copy-ready and uses the same subject, seed 424242, 1024x1024, 10 steps, CFG 1.0. The recorded frames keep the full prefix so they compare with the runs above; on 1.2 the prefix is optional and `score_7` is off by default, so drop `score_7` when you want the flatter look.

**Modern TV anime.** A framed still with a window and curtains behind her; the environment came with the tag.

```
masterpiece, best quality, score_7, safe, anime screenshot, official art, highres, 1girl, solo, silver hair, blue eyes, white dress, standing, looking at viewer
```

**Watercolour.** Paper texture, soft edges, painted lips and nose, a field behind.

```
masterpiece, best quality, score_7, safe, watercolor \(medium\), traditional media, paper texture, soft edges, 1girl, solo, silver hair, blue eyes, white dress, standing, looking at viewer
```

**Oil painting.** Canvas grain, impasto, a painted face on a dark ground.

```
masterpiece, best quality, score_7, safe, oil painting \(medium\), impasto, canvas texture, thick brush strokes, 1girl, solo, silver hair, blue eyes, white dress, standing, looking at viewer
```

**Ink lineart.** Black and white, ink splatter, spotlights, a gown and a black shawl.

```
masterpiece, best quality, score_7, safe, lineart, monochrome, ink, white background, 1girl, solo, silver hair, blue eyes, white dress, standing, looking at viewer
```

**Western comic.** Halftone shading, bold outline, high contrast, a dark red ground.

```
masterpiece, best quality, score_7, safe, western comics \(style\), comic book, halftone, bold outlines, 1girl, solo, silver hair, blue eyes, white dress, standing, looking at viewer
```

**Painterly digital.** Loose brushwork, soft light, a semi-real face.

```
masterpiece, best quality, score_7, safe, digital painting, painterly, visible brush strokes, soft light, 1girl, solo, silver hair, blue eyes, white dress, standing, looking at viewer
```

**Flat poster.** Minimal shading, bold shapes, a red ground, a flat white dress.

```
masterpiece, best quality, score_7, safe, flat color, vector art, minimal shading, poster, bold shapes, 1girl, solo, silver hair, blue eyes, white dress, standing, looking at viewer
```

**Retro, the weak one.** Muted grain and a grey-green palette; the face stayed modern semi-real.

```
masterpiece, best quality, score_7, safe, 1980s \(style\), retro artstyle, film grain, muted palette, 1girl, solo, silver hair, blue eyes, white dress, standing, looking at viewer
```

For the retro look, drop the quality prefix and route through `deviantart` with a caption, or use an artist whose work reads as that era. The era tag alone is a palette hint.

## The print trap

Print language is a trap on scenery. On this box's earlier background-plate run, `halftone dot texture`, `clean ink linework`, `flat cel shading`, `tech-magazine cartoon mood` and `editorial illustration` turned large empty scenery into coarse hatching: walls tiled with dot screens, thick strokes where soft gradients belong. At 10 steps the dots resolved as rough marks. The same words on a character were fine, because the halftone landed in shadow shapes and read as intentional screen tone. [Trap tags](references/core.md#trap-tags) has the short rows; this paragraph is the scenery case.

If a little print texture is wanted on a character, `fine halftone dots only inside shadow areas` holds without ruining flat surfaces. Raising the step count does not fix a print brief; it converts coarse hatching into a flat poster.

The clean scenery tail, for a background that has to stay soft and detailed:

```
warm cream paper tones with charcoal shadows and one hot orange accent, detailed anime illustration, soft shading, clean colors, cinematic lighting, detailed background art, sharp focus, no text
```

Use it as the last line of a background prompt, after the location and the anchors. The palette words do the colour work, the medium words keep the render soft, and `no text` keeps invented signage out.
