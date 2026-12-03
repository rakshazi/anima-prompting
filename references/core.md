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

For a spelling, a post count, a category, aliases and the wiki body, `scripts/taglookup.py` is the live lookup; the command block and the offline lists are in [references/tags.md](references/tags.md).

### Danbooru and Gelbooru spelling

The card says: "When using a tag that is different between Danbooru and Gelbooru, prefer the Gelbooru version." The two vocabularies agree almost everywhere: across the 399 tags this skill lists, 351 carry posts on both sites, 7 exist only on Gelbooru, 1 only on Danbooru, and 40 on neither (those are the empty pages in [Rows that need a correction](references/tags.md#rows-that-need-a-correction)). The Gelbooru column ran against its autocomplete endpoint on 2026-12-03 and now ships inside `assets/tagcounts.json`, so `--both` answers from the snapshot for any listed name.

| Tag | Danbooru | Gelbooru | What the prompt uses |
|---|---|---|---|
| `wink` | 0 | 115,030 | either: `wink` and `one eye closed` each produced the wink on 5 of 5 seeds |
| `stockings` | 0 | 5,986 | `thighhighs`, which is strong on both sites |
| `painted nails` | 0 | 1,974 | `nail polish` (358k) |
| `night sky` | 0 | 1,716 | `night, sky` |
| `face focus` | 0 | 128 | `portrait` (153k) |
| `looking away` | 30,540 | 0 | `looking away`; Gelbooru has no strong form |
| `low quality`, `normal quality` | 0 | 24, 1 | the card's quality words, used as words |

`python3 scripts/taglookup.py "<tag>" --both` prints the Danbooru answer, the Gelbooru count and one line on which spelling to use. Run it for a character, a series or a niche act: those split between the sites more often than the general vocabulary does, and a character tag that one site spells `name (series)` with a space while the other uses underscores is worth the extra call.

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

## Prose for the 0.6B encoder

The encoder is `qwen_3_06b_base`, a small Qwen3 with an adapter for booru tags. It reads sentences, and the card asks for at least two. Length is cheap: a twelve-sentence, 92-word body carried a two-girl cafe scene and all fifteen facts landed with the right owner on 5 of 5 seeds. What breaks is ownership, duplication, nesting and decoration.

The rules, in the order they fail:

- **One visible fact per sentence.** "Mina sits at the table on the left." "Mina wears a white blouse." Two facts in one sentence still land when they share an owner; a second relation in the same sentence starts to leak.
- **Name the owner inside the sentence.** "Mina wears a white blouse", never "she wears it". A pronoun crosses to the wrong girl, and a tag list has no owner at all.
- **Keep the placement word inside the sentence that owns the feature.** "The girl on the left has short black hair", never a separate "on the left" clause.
- **One relation level.** "The left girl hugs the center girl" is one level. "The left girl hugs the center girl who holds the basket that the boy dropped" is three, and the guide says double-nesting fails.
- **One noun, one home.** A thing named in the tag block and again in the prose can appear twice: `cat` plus "A cat sleeps on the bookshelf" gave two cats on 2 of the 5 seeds in both sweeps, while the tag alone and the sentence alone each gave one.
- **No invisible detail.** The colour of a lollipop in her mouth, the eyes behind a visor, anatomy under a closed garment: the model draws what you describe. A view from behind has no face to describe.
- **No aspirational adjectives.** `highly detailed`, `ultra-detailed`, `intricate details`, `8k` and their family added no detail in the trap probe and softened the field. They cost tokens the encoder needs for nouns.
- **Standard capitalization for names.** "Hatsune Miku from Vocaloid", "Sousou no Frieren", `hatsune miku` in the tag block.

### The measured comparison, two girls and fifteen facts

| Arm | Owner pairing | Small objects | Gaze | Notes |
|---|---|---|---|---|
| 25 tags, no sentence | 0 of 5 correct | cat 5 of 5, teacup 5 of 5, bookshelf 5 of 5 | `looking at viewer` 5 of 5 | the items arrive and the owners swap: black bob in the red hoodie, blonde in the white blouse |
| 12 caveman sentences, each girl named | 5 of 5 correct | cat 4 of 5, teacup 5 of 5, bookshelf 5 of 5 | the closing "both look at the viewer" 0 of 5 | the prose binds features to girls, and a shared gaze instruction weakens in a sentence |
| tags for the nouns plus three short sentences | 5 of 5 correct | cat 5 of 5, teacup 5 of 5, bookshelf 5 of 5 | `looking at viewer` as a tag | two cats on 2 of 5, from the noun in both places |

The tag list delivered the items and lost the owners. The prose delivered the owners and cost one duplicate. The hybrid delivered the most and needs the duplicate rule to stay clean. The practical shape is the hybrid: **nouns as tags, ownership and placement as one short sentence per person, one place for each object.**

### What an overcomplicated prompt does

The same cafe scene, fifteen facts, written the way an LLM writes it (base v1.0, 24 steps, CFG 4.5, five seeds): a mood-word list (`ultra-detailed`, `cinematic masterpiece`, `dramatic volumetric lighting`, `intricate details`, `8k`, `trending on ArtStation`, `professional photography`, `award-winning composition`, `hyper-detailed faces`, `soft bokeh`), one `while ... who ... and ...` sentence for both girls, and the tag block in the tail. Five seeds on Base, beside the skill's hybrid shape:

| Arm | Facts | Palette | Look |
|---|---|---|---|
| the mood-word shape | all fifteen landed, 5 of 5 | the `white blouse` rendered yellow-gold on 5 of 5 | high contrast, over-lit, rim light on every edge |
| the skill's hybrid | all fifteen landed, 5 of 5 | the white blouse stayed white on 5 of 5 | soft cafe light, a mid-tone palette |

The mood words did not lose the facts in this test: they acted as a style instruction and recoloured the garment. That is what makes them expensive. `white blouse` is a fact, and `dramatic volumetric lighting` repaints it; the writer asked for a white blouse and got a gold one on every seed. Cut the mood words, or spend them on purpose: if the frame wants gold light, say gold light, and pick the garment colour that survives it.

The rewrite routine for an LLM draft, in order:

1. Split every `while`, `and then` and `who is` clause into its own sentence.
2. Give each person a sentence that starts with her name or her placement.
3. Turn every decorative phrase into a tag or delete it: "cinematic dramatic lighting" becomes `cinematic lighting` or `backlighting`; "award-winning professional photography" becomes nothing.
4. Keep each object in one place: a tag, or a sentence, never both.
5. Move every noun that a booru tag names into the tag block, and leave the prose for who, where and what touches what.

An overcomplicated prompt is a real failure mode, and the writer causes it: the encoder maps every phrase it receives, and a pile of mood words competes with the nouns that place the frame. Cut the mood words, keep the nouns, and one fact per sentence.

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

The four tags follow Danbooru's rating guide (general, sensitive, questionable, explicit with the Anima name in brackets):

| Anima tag | Danbooru name | the content it covers |
|---|---|---|
| `safe` | general | Completely SFW: fully clothed characters, portraits, chibi, scenery, innocent affection, cartoon violence, smoking or drinking. The default for a brief with nothing sexual in it. |
| `sensitive` | sensitive | Ecchi and suggestive: revealing clothes, swimsuits, underwear, focus on breasts, ass, midriff, thighs or feet, pantyshots, see-through or wet clothes, subtle cameltoe. Any mild fanservice. |
| `nsfw` | questionable | Softcore: simple nudity or near-nudity, the groin area exposed, implied sex, with no explicit act and no exposed genitals. |
| `explicit` | explicit | Hardcore: explicit sex acts, exposed genitals, bodily fluids, extreme gore. |

Rules that held in the probes:

- The four are categories, so pick the one the frame shows. They are not a ladder the agent climbs for safety.
- Never mix two. `safe` inside an explicit scene is a self-conflict, and the render softens.
- A scene that sits between two ratings takes the less explicit one, with one line naming what in the frame decides it; the prompt always carries one.
- `censored` belongs in the negative when explicit content must be uncensored. It never belongs in the positive.
- The tag sets a dataset register, and the scene's nouns set the content: a bed and a rating pull a bedroom register, and the clothing noun decides what she wears.

What the probes showed. In the original probe, a silver-haired girl on a plain ground, the no-prefix frame came back desaturated blue-grey with a painterly texture and a less refined face. With `masterpiece, best quality` it was glossy modern anime on a bright ground. Adding `score_7` changed little beside the quality pair. Adding `highres, absurdres` raised the gloss and shortened the dress. The prefix is a style dial as much as a quality dial; drop it for flat, retro or painterly looks, and see [references/styles.md](references/styles.md) for the dial positions.

The quality prefix on each version is measured in [The quality prefix is a style dial](references/styles.md#the-quality-prefix-is-a-style-dial): 1.2 and 1.2b treat it as an optional gloss dial with `score_7` off by default, Base still wants it, and Aesthetic wants no score tags.

The rating probe on a bed scene: `safe` still produced a sheer slip dress and visible cleavage; `explicit` exposed the breasts; `nsfw` was the most exposed of the four; the unrated frame sat close to `safe`. The tag sets a dataset register, and the scene's nouns set the content. On a rear-view nude with no genitals visible, `explicit` and `nsfw` converged to nearly the same frame. Choose the rating by what is visible, and put the clothing and pose nouns in the prompt where they matter.

`Base` and `Aesthetic` differ on the score tags: the card says to use no `score_*` in either prompt on Aesthetic, because the model is already quality-tuned and the anchors push it into slop. That is a card claim; Aesthetic is not installed on the box this skill was tested on, so the score rule for Aesthetic is labelled `card` here.

## Artist tags

Put `@` in front of every artist tag. The effect depends on it. A bare `wlop` beside a clean anime portrait produced effectively the same frame as no artist; `@wlop` produced a painterly semi-real face, red lips, a jeweled gown, a dark teal ground and a signature mark in the corner. The bare name is a weak token; the `@` form is the style switch.

One artist at a time is the reliable unit. `@kantoku` gave round-eyed cute twintails and pastel light; `@ask \(artist\)` gave a sharp mature face with red eyeshadow; each is distinct. Two at once (`@wlop, @kantoku`) blended into a twintailed, painterly frame that held together, so a blend is a usable second step when one artist is too strong or too narrow.

An artist tag can bring the artist's signature or watermark with it. `@wlop` wrote a signature mark into the frame (the glyphs varied between runs: `WWLO` in one, `DY(c)WLOP` in another). If the frame must stay clean, add `no text` and check the corners, or pick a different artist.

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

The background trap has a second half. `simple background` is a location word, so it competes with the other location words and wins when it is the only one. A prompt that asks for a city street and then appends `simple background` keeps the street; a prompt that puts `simple background` in place of the street gets the void. See [references/composition.md](references/composition.md) for the background construction that held the populated frame.

## Tag strength

A tag is a compact label whose meaning is the aggregate of the images trained under it. Danbooru's post count is the exposure, and it answers one question: did the model learn the label's booru meaning. It does not promise that the concept will win against a competing default. `scripts/taglookup.py` reads a count, and the audit checks a whole tag block (commands in [The lookup](references/tags.md#the-lookup)).

| Posts | Band | What the string does | What to do |
|---|---|---|---|
| 10,000 and up | strong | The documented meaning is learned. | Use it, and still read the render. |
| 300 to 9,999 | thin | A real tag with thin exposure. The meaning usually lands. | Verify with one render. |
| 1 to 299 | weak | Too few images to carry a meaning, so the words carry it. | Back it with a strong parent tag or a prose clause. |
| 0 | not a tag | The name has a page with no posts, or no page at all. The encoder reads the words, so an ordinary phrase still lands. | Use it when the words say what you want, or swap in the canonical tag. |

The measured rows, one prompt, one variable, five seeds each:

- `downpants` (428 posts) rendered its documented meaning, the view down the back of the pants, on 5 of 5 frames. A hard pruning floor at 300 posts would have thrown away a working tag.
- `pants pull` (17k) pulled the waistband down with a hand on 5 of 5, a different image from `downpants` on every seed.
- `silver hair` (0 posts) and `grey hair` (1.07M) produced near-identical frames on 5 of 5 from the same seed: the empty page still reads as English words.
- `hair intakes` (290k) left no visible intakes on 5 of 5 beside `long hair`. A learned label can lose to a competing default, so the count screens a tag and a render proves it.

The practical shape: for a look, reach for the canonical tag, because its dataset bias is the look. `grey hair` (1.07M) over `silver hair` (0), `thighhighs` (1.58M) over `stockings` (0), `holding hands` (152k) over `handholding` (0), `maid` (221k) over `maid outfit` (0), `nail polish` (358k) over `painted nails` (0), `one eye closed` (646k) over `wink` (0). [Rows that need a correction](references/tags.md#rows-that-need-a-correction) holds the full list, each row checked against the API.

A weak tag is also a hint that the concept is untagged. The model accepts an invented tag-shaped phrase better than a long prose workaround (`platinum-blonde high twintails`), so a rare concept gets a compact phrase that reads as English, next to a strong general tag.

## Character identity

The identity of a canon character lives in the character tag. The tag carries the canon look; a written feature clause is a separate, stronger instruction that fights it, and it wins when the name is the only identification in the prompt.

What the probes showed, five seeds each, turbo v1.2 at 10 steps, CFG 1.0, 1024x1024, seeds 424242, 771, 9001, 12345 and 2024. Miku appeared on 5 of 5 frames with the tag alone, on 5 of 5 with her real features added, and on 0 of 5 with wrong features, as tags or as prose:

| Prompt | Result |
|---|---|
| `hatsune miku, vocaloid` alone | The correct Miku: teal very long twintails, aqua eyes, headphones, tie, detached sleeves. |
| The same plus her canon features as tags (`aqua hair, very long hair, twintails, aqua eyes`) | The same girl. The features cost tokens and changed the face slightly, with no gain in identity. |
| The same plus wrong features as tags (`blonde hair, short hair, red eyes`) | Blonde short-haired girls on 5 of 5. The headphones survived on one seed, the teal tie on another, and Miku on none. |
| The same plus wrong features as prose ("Hatsune Miku from Vocaloid has short blonde hair and red eyes") | Identity gone on 5 of 5: a blonde bob with red eyes in a black top, with no costume residue beyond a hint of teal on one seed. |

The costume is the anchor. The same five seeds with the wrong-feature clause beside `detached sleeves, necktie, headphones` kept Miku on 5 of 5: `blonde hair` moved the colour on 1 of 5 and `short hair` shortened it on 3 of 5, while the headset, tie, sleeves and "01" held in every frame. The bare name loses; a canon costume or a character LoRA holds it.

So the rule has two halves:

- **Write the name and the series, and let the tag carry the look.** Identify her as "Hatsune Miku from Vocaloid" in one prose sentence for placement, pose and action; the tag block keeps `hatsune miku, vocaloid`.
- **Write a feature only in three cases: the user asks to change it, the character tag is too thin to carry her, or two or more named characters compete in one frame (the card's own multi-character case).** Over a bare name a written feature wins, so an invented one replaces the character, and a verified one is the only kind that can help; with the canon costume named, the name holds and the feature moves the hair.

The second half is why an agent's memory is the failure point. The card's anime cut-off is September 2025, and a remembered hair colour is a coin flip on any character outside the first page of a search. When a feature is wanted, read it off the character's wiki page in the tag database, or off the reference sheet the user supplied. [references/model-card.md](references/model-card.md) quotes the card's own instruction to name a character and then describe her appearance, which is this rule with the verification step attached: the description is safe when it is right.

A sparse character tag is the other case. A character with a few hundred posts or no page at all is a weak token (see "Tag strength"), so the name alone can drop her or merge her with the second character. Build the identity from verified features instead, or use a character LoRA when the face must hold across frames; [references/loras.md](references/loras.md) covers the LoRA route. Never fill the gap from memory.

An original character needs an identity packet: hair colour and style, eye colour, build, outfit, and one mark that survives a pose change. Reuse the packet verbatim across frames and seeds. The packet plus a fixed seed is the cheap consistency trick; a LoRA is the expensive one. The card's multi-character advice, to name a character and describe her appearance, applies to every original character in the frame.

## What Anima is not

- **A photorealism model.** The card says it will not work well at realism, and it means skin, lenses and photographic light. A photo brief returns a painting of a photo.
- **A long-text renderer.** Short signs work: OPEN and THE QUICK BROWN FOX came back correct. A sign that also carried `no text` came back with invented lettering, and a two-word phrase split across two signs produced one correct plaque and one garbled sign.
- **An SDXL or Illustrious or Pony model.** Those LoRAs do not load here; the weight keys are for the Anima diffusion transformer, and the graph uses `LoraLoaderModelOnly` with an Anima file. See [references/loras.md](references/loras.md).
- **A model that needs every tag.** Tag dropout means the tags that carry the frame are enough. Add tags to change the frame, and stop when the frame is specified.
- **An edit route.** img2img and masked inpaint have their own graph and reference: [references/editing.md](references/editing.md). The text-to-image graph stays the default.
