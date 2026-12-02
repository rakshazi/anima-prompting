# Anima core: the tag language and the rules that hold

## Anima's tag language

Anima is a 2B-parameter diffusion transformer derived from `nvidia/Cosmos-Predict2-2B-Text2Image`, made by CircleStone Labs with Comfy Org. Its text encoder is `qwen_3_06b_base`, a small Qwen3 language model, plus an adapter that separates booru tags from prose. The training set is several million anime images plus about 800k non-anime artistic images from LAION-POP (`ye-pop`) and DeviantArt. No synthetic data was used. The anime knowledge cutoff is September 2025.

The practical consequence: **tags name things, prose places and relates them.** A tag is a compact label with a dataset-wide meaning. A sentence carries the relation that booru vocabulary cannot express: who stands where, what touches what, which girl owns which dress. Use both. A prompt of pure tags holds a subject and loses the scene; a prompt of pure prose holds the scene and drifts on style.

Anima is a separate architecture from SDXL and from Krea 2. SDXL habits do not transfer: a 30-clause negative, CFG 7, and a pile of `8k, ultra detailed, trending on artstation` do different things here, mostly nothing. The model is also not a photoreal model; it renders illustrations, and a photography brief lands as a painted illustration.

Tag dropout was part of training. You do not need every true tag about a frame. A grounded prompt with the tags that carry the frame beats an exhaustive list, and the model fills the rest with its priors (which is also how a default busty build or a blank background appears).

## Spelling and syntax

Write tags in lowercase. Replace underscores with spaces. `score_7` and the emote tags keep their underscore, because those families are spelled that way; every other tag uses spaces. Escape literal parentheses with a backslash: `ask \(artist\)`, `amatsukaze \(kancolle\)`. Separate tags with a comma and one space. The encoder does not fuzzy-match: `long air` is a different token from `long hair` and will do nothing useful.

Prose keeps normal English capitalization for character and series names; the lowercase rule is for tags. When Danbooru and Gelbooru spell a tag differently, use the Gelbooru form (card).

```
long hair, blue eyes, white dress, looking at viewer
ask \(artist\), amatsukaze \(kancolle\), score_7
```

Newlines between blocks are fine; the Qwen tokenizer keeps them. Markdown scaffolding, JSON and bullet lists add noise and no control. A tag with no wiki page can still work as a phrase (`platinum-blonde high twintails` landed in the pseudo-tag probe), so invent a compact phrase when booru has no label, and check the spelling of a real tag before you use it.

For a spelling, a post count, a category, aliases and the wiki body, `scripts/taglookup.py` is the live lookup; the command block and the offline lists are in `references/tags.md`.

## Tag order

The card's convention, worth keeping because it matches training order:

```
[quality/meta/year/safety tags] [count] [character] [series] [@artist] [general tags]
```

then the prose block. Within a block, order is free. A reversed tag list produced the same concepts and the same style in the order probe, so spend attention on which block a tag belongs to; the sequence inside it is free.

The card's full example, tags only:

```
year 2025, newest, normal quality, score_5, highres, safe, 1girl, oomuro sakurako, yuru yuri, @nnn yryr, smile, brown hair, hat, solo, fur-trimmed gloves, open mouth, long hair, gift box, fang, skirt, red gloves, blunt bangs, gloves, one eye closed, shirt, brown eyes, santa costume, red hat, skin fang, twitter username, white background, holding bag, fur trim, simple background, brown skirt, bag, gift bag, looking at viewer, santa hat, ;d, red shirt, box, gift, fur-trimmed headwear, holding, red capelet, holding box, capelet
```

The prose block goes after the tags, or you can weave tags into the sentences ("boorified prose"). The hybrid frame held the subject and the room in the probe, and it reads better than a wall of tags when the scene has relations.

For pure natural language, write at least two sentences (card). A one-line prose prompt under-specifies the frame, and the card says it can produce unexpected content.

## Quality, year, meta and safety tags

The card's recommended positive prefix:

```
masterpiece, best quality, score_7, safe, 
```

The card's recommended negative:

```
worst quality, low quality, score_1, score_2, score_3, artist name, blurry, jpeg artifacts, chromatic aberration
```

The negative does nothing at CFG 1. It is worth pasting only when CFG is above 1.0, and then it changes the frame: at CFG 4.5 the card negative turned a glossy white ball gown into a black-and-white ink drawing with a black face and screentone shadows. At CFG 1 the same prompt with and without it produced pixel-identical files.

Human quality words: `masterpiece`, `best quality`, `good quality`, `normal quality`, `low quality`, `worst quality`. Aesthetic-anchor words: `score_9` down to `score_1`. Both families work alone or together. Pick one position on the ladder and stay there; layering three score tags "for safety" pushes a specific glossy look harder.

Year and period tags: `year 2025`, `year 2024`, and `newest`, `recent`, `mid`, `early`, `old`. They steer era and art direction, and they belong in the first block.

Meta tags: `highres`, `absurdres`, `anime screenshot`, `official art`, `jpeg artifacts`. `highres` and `absurdres` add gloss and resolution cues; the pixel count is yours to choose. `anime screenshot` pulls a framed still with a background, which is useful when a character prompt keeps returning a plain ground.

Safety tags: `safe`, `sensitive`, `nsfw`, `explicit`. Put exactly one in the prompt and pick it from the most explicit thing actually visible. The tag is conditioning, and it changes styling as well as content.

What the probes showed. In the original probe, a silver-haired girl on a plain ground, the no-prefix frame came back desaturated blue-grey with a painterly texture and a less refined face. With `masterpiece, best quality` it was glossy modern anime on a bright ground. Adding `score_7` changed little beside the quality pair. Adding `highres, absurdres` raised the gloss and shortened the dress. The prefix is a style dial as much as a quality dial; drop it for flat, retro or painterly looks, and see `references/styles.md` for the dial positions.

The 1.2 card recommends no quality tags on Turbo v1.2, and says to add them only when a particular prompt improves. On a 1024 character scene at 8 steps with `euler` across five seeds, the same prompt with and without `masterpiece, best quality, score_7` stayed detailed in both variants; the prefix added gloss and contrast on most seeds and changed little on two. The Aesthetic note and the Turbo LoRA card say score tags can push the frame into slop. On 1.2 the prefix is an optional gloss dial and `score_7` is off by default; `anime coloring` is the flat route. Turbo v1.2b follows the same rule. Base still wants the prefix, and Aesthetic wants no score tags.

The rating probe on a bed scene: `safe` still produced a sheer slip dress and visible cleavage; `explicit` exposed the breasts; `nsfw` was the most exposed of the four; the unrated frame sat close to `safe`. The tag sets a dataset register, and the scene's nouns set the content. On a rear-view nude with no genitals visible, `explicit` and `nsfw` converged to nearly the same frame. Choose the rating by what is visible, and put the clothing and pose nouns in the prompt where they matter.

`Base` and `Aesthetic` differ on the score tags: the card says to use no `score_*` in either prompt on Aesthetic, because the model is already quality-tuned and the anchors push it into slop. That is a card claim; Aesthetic is not installed on the box this skill was tested on, so the score rule for Aesthetic is labelled `card` here.

## Artist tags

Put `@` in front of every artist tag. The effect depends on it. A bare `wlop` beside a clean anime portrait produced effectively the same frame as no artist; `@wlop` produced a painterly semi-real face, red lips, a jeweled gown, a dark teal ground and a WWLO signature in the corner. The bare name is a weak token; the `@` form is the style switch.

One artist at a time is the reliable unit. `@kantoku` gave round-eyed cute twintails and pastel light; `@ask \(artist\)` gave a sharp mature face with red eyeshadow; each is distinct. Two at once (`@wlop, @kantoku`) blended into a twintailed, painterly frame that held together, so a blend is a usable second step when one artist is too strong or too narrow.

An artist tag can bring the artist's signature or watermark with it. `@wlop` wrote a WWLO mark into the frame. If the frame must stay clean, add `no text` and check the corners, or pick a different artist.

The tested artist frames used the same subject block and seed, so the style change is the artist tag and not the composition. Keep a fixed subject block when you audition an artist.

## Weights

Syntax: `(tag:1.4)`, and the same form works around a phrase inside a sentence. The card's own example is `(chibi:2)`, and the warning that Anima needs a higher weight than SDXL is correct.

An artist weight goes inside the parentheses: `(@wlop:1.8)`. The `@` is part of the tag text, so `@(wlop:1.8)` weights the wrong token.

The tested ladder on `chibi`, same seed and subject:

| Weight | Result |
|---|---|
| none | a full chibi frame; the tag already lands |
| 1.2 | indistinguishable from 1.0 |
| 1.5 | a visibly larger head, shorter dress, smaller body |
| 2.0 | super-deformed, stubby legs, flat face, dress detail gone |

Use a weight when a concept is present but weak, and change one clause at a time. 1.5 to 2.0 is the working band for a concept that under-reacts. Above that the tag starts to deform anatomy and composition, which is the model following the weight rather than the noun. Weighting helps a colour, a garment detail, a body feature or a pose that the frame is ignoring. Weighting hurts hands, faces and multi-person scenes, where the deformation arrives before the concept does.

A weight in the negative has no effect at CFG 1, for the same reason the whole negative branch is dead there.

## Dataset tags

Two dataset routes unlock the non-anime training data. The tag goes at the very start of the prompt, on its own line, followed by a newline:

```
ye-pop
For Sale: Others by Arun Prem
Abstract, oil painting of three faceless, blue-skinned figures...
```

```
deviantart
Flame
Digital painting of a fiery dragon with glowing yellow eyes...
```

Line two is optional: the alt text for `ye-pop`, the work title for `deviantart`. Line three is the caption. Keep the dataset tag first; a quality prefix in front of it breaks the route.

What each buys, from the probes: `deviantart` with the dragon caption produced a full flame-bodied dragon on molten rock, a painterly concept-art frame with none of the anime default. `ye-pop` produced the three blue figures in white, yellow and red, with oil texture and faceless heads, matching the caption. `deviantart` on line one with an ordinary tag line on line two kept the anime girl and moved her into visible brushwork and a big cloudy sky, so the route is compatible with a character prompt.

Use the dataset route when the brief wants painterly, abstract, editorial or digital-art rendering, and when the anime prior keeps winning. Use it with a caption, since the dataset captions are natural language and the model expects that shape.

## Trap tags

An ordinary English word that is also a booru tag snaps the frame to the tag's dataset meaning. These rows showed a visible change in the trap probe; a word that showed nothing is left out.

| Tag | What it does | Write instead |
|---|---|---|
| `simple background` | As the only background instruction it produces a white void (b4). Beside a concrete location it was ignored (t1). | Name the location and one or two anchors: `city street, shop signs, wet pavement`. |
| `high contrast` | Posterized punch, darker shadows, stronger saturation. | Name the palette, or keep it when punch is the goal. |
| `line art` | Flat fills, bolder outline, less colour modelling. | `lineart` when a line drawing is the goal; otherwise drop the phrase. |
| `wet` | Soaked, transparent clothing, droplets, glistening skin. | `rain` for weather, `wet clothes` for the garment only. |
| `lace` | The garment becomes lace, or gains a lace panel. | `lace trim` for an accent, or name the fabric. |
| `blurry` | A faint edge softness; the figure stayed sharp at the end of a prompt. | Say what is out of focus, or use `depth of field`. |
| `cel shading` | Flat cel fills, bold outline, poster colour. | Keep it when that look is wanted, or use `anime coloring` for the 2D tag; drop both for soft shading. |

Three more words did nothing at the end of a full prompt: `monochrome`, `cosplay`, `anime`. They are weak levers there. `monochrome` is still a real tag and can win when it leads; `cosplay` means a character dressed as a different character, so it is the wrong word for a costume; `anime` is the model's default register and adds nothing.

The background trap has a second half. `simple background` is a location word, so it competes with the other location words and wins when it is the only one. A prompt that asks for a city street and then appends `simple background` keeps the street; a prompt that puts `simple background` in place of the street gets the void. See `references/composition.md` for the background construction that held the populated frame.

## Character identity

For a canon character, write the name, the series and the visible appearance. The card's cut-off is September 2025, so a character from a later work has no reliable tag.

A character with real representation is carried by the tag. `hatsune miku, vocaloid` alone produced the correct teal twintails, tie, detached sleeves and headphones in the probe. The prose sentence ("Hatsune Miku from Vocaloid stands...") kept the identity and improved the framing and detail, which is the useful division: tag for identity, sentence for placement, pose and what the frame must show.

A character with a sparse tag is the other case. A tag with a page and a few hundred posts can still work, but a near-empty tag is a weak token and can confuse the count or merge with another character. For a long-tail character, describe hair, eyes, build, outfit and one distinguishing feature in prose, and use the name as the anchor. When exact consistency across frames matters, a character LoRA is the reliable route; see `references/loras.md`.

An original character needs an identity packet: hair colour and style, eye colour, build, outfit, and one mark that survives a pose change. Reuse the packet verbatim across frames and seeds. The packet plus a fixed seed is the cheap consistency trick; a LoRA is the expensive one.

## What Anima is not

- **A photorealism model.** The card says it will not work well at realism, and it means skin, lenses and photographic light. A photo brief returns a painting of a photo.
- **A long-text renderer.** Short signs work: OPEN and THE QUICK BROWN FOX came back correct. A sign that also carried `no text` came back with invented lettering, and a two-word phrase split across two signs produced one correct plaque and one garbled sign.
- **An SDXL or Illustrious or Pony model.** Those LoRAs do not load here; the weight keys are for the Anima diffusion transformer, and the graph uses `LoraLoaderModelOnly` with an Anima file. See `references/loras.md`.
- **A model that needs every tag.** Tag dropout means the tags that carry the frame are enough. Add tags to change the frame, and stop when the frame is specified.
- **An edit route.** img2img and masked inpaint have their own graph and reference: `references/editing.md`. The text-to-image graph stays the default.
