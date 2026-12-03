# Multi-character scenes

Five named characters with a position and a feature each is reliable on Base with one sentence per person, and the count tag plus reading-order placement do most of the work. The evidence is two sweeps: the five multi-character probes at seed 424242, 1024x1024, 10 steps, CFG 1.0 on turbo v1.2, and the three-to-five-character sweep on base v1.0 at 24 steps, CFG 4.5, five seeds each.

## Count tags

`1girl`, `2girls`, `3girls`, `1boy`, `2boys`, `1other`, and the pair forms `1girl, 1boy`. Put the count tag in the character block, before any general tag. A count tag sets how many bodies the model allocates; a general tag says nothing about which body gets which feature. `multiple girls` leaves the count open and is the weaker choice when the frame needs an exact number.

`6+girls` is a literal crowd count. The author's `6+girls. a very large number of chibi Hatsune Miku in a pile` came back as a chibi pile, and five seeds on this box all produced a dense Miku pile, one a pyramid and one a full-frame grid. It does not bind six individual characters; the ceiling below still applies.

`solo` contradicts a count above one and cancels the second person. Use `solo focus` when one person carries the image and another is present.

## One sentence per character

The tested two-girl prompt, exact:

```
masterpiece, best quality, score_7, safe, 2girls, standing in a park. The girl on the left has short silver hair and a white dress. The girl on the right has long black hair and a red dress. Both look at the viewer.
```

The run used `silver hair`, which has no Danbooru page. The canonical tag is `grey hair` (1.07M posts); both render the same silver, so a new prompt takes `grey hair`.

The left girl came back with a short silver bob and a white dress, the right girl with long black hair and a red dress, and the two faces were distinct. The same prompt as a tag list:

```
masterpiece, best quality, score_7, safe, 2girls, silver hair, black hair, white dress, red dress, standing in a park, looking at viewer
```

came back with the two girls and the two dresses, and the pairing swapped: silver and white landed on the right girl, black and red on the left. The count and the items arrived; the binding did not. A tag list has no grammar for "the left girl owns the silver hair".

The same scene as a long tag list, as long prose and as a hybrid is measured in [Prose for the 0.6B encoder](references/core.md#prose-for-the-06b-encoder): across five seeds the tag list swapped the owners on every frame, the prose bound them on every frame, and the hybrid did both and duplicated the one object that was named twice.

The rule follows: **one sentence per character, in reading order, with the placement word inside the sentence.** Repeat the placement in every sentence. "The girl on the left has short silver hair and a white dress. The girl on the right has long black hair and a red dress. Both look at the viewer." The last sentence is optional and useful when both share a gaze or an action.

## The identity packet per person

Give each character the same four fields, and give every character all four:

- hair: colour, length, style
- eyes: colour
- build: one phrase
- outfit: garment and colour, plus one distinguishing piece

The pairs matter more than the adjectives. "Short silver hair" against "long black hair" separates the two silhouettes at a glance. Two characters with the same hair length and the same dress colour will merge, and the model resolves the ambiguity by cloning.

For a canon character, the name plus series goes in that character's sentence ("Asuna from Blue Archive sits on the left"). The name tag still helps identity, and the sentence carries placement. For an original character, the four fields are the identity; reuse them verbatim across frames.

## Reading order and placement

Place people left to right, then top to bottom. The tested three-girl prompt, exact:

```
masterpiece, best quality, score_7, safe, 3girls, standing in a park. The girl on the left has short silver hair and a white dress. The girl in the center has long black hair and a red dress. The girl on the right has blonde hair and a blue dress. All three look at the viewer.
```

All three positions matched their sentences: white dress on the left, black hair and red dress in the centre, blonde and blue on the right. Three distinct faces appeared. The reading order held.

For an asymmetric frame, name a frame edge or a landmark: "on the left third, by the tree", "in the centre foreground", "behind her, on the right". Keep one placement clause per person, and keep the clauses in the same order as the bodies.

## The bleed rule

If you describe a feature for one character, describe it for every character. An undescribed feature is inherited from the described one, or dropped. The single-tag probe showed the drop: `2girls, silver hair, standing in a park` produced two black-haired girls in black tops and jeans, with the silver hair lost. The tag had nowhere to attach.

The bleed applies to expression, hand position, hair state, clothing and accessories. If the left girl smiles, say what the right girl's mouth does. If one wears a ribbon, say whether the other does. The fix is one clause per person per feature, and a short sentence is enough.

## Interaction clauses

An interaction needs a subject, a verb and an object, and both bodies named:

```
2girls, standing in a park, holding hands, looking at viewer
```

That frame delivered two girls holding hands in the park, and both read as near-clones: same black hair, same jeans, same tee. The action landed, the identity did not, because the prompt named no features. Add the per-person packet before the interaction clause.

For a carry, a hug, a dance or a fight, name who does what: "the taller girl carries the shorter one in her arms", "the left girl hugs the right girl from behind". Possessive limbs are the failure point: a hand that belongs to nobody lands on the wrong body. See [Acts and geometry](references/adult.md#acts-and-geometry) for the same rule under contact.

## How far the count goes

The five-seed sweep on Base (v1.0, 24 steps, CFG 4.5, 1024x1024), a park standing scene, one sentence per girl with her position, hair, eyes and outfit, plus one or two interaction clauses:

| People | Bodies | Positions | Features bound | Interaction |
|---|---|---|---|---|
| 3 | 5 of 5 | 5 of 5 | 5 of 5 | the hug landed 5 of 5 |
| 4 | 5 of 5 | 5 of 5 | 5 of 5 | the hug 5 of 5; the second action, a photo taken with a phone, on two of five |
| 5 | 5 of 5 | 5 of 5 | 5 of 5 | the hug 5 of 5; the second action, the basket shown to the far right girl, on some seeds |

The earlier ceiling, four bodies cropped and faces cloned, came from a short prompt on Turbo with no packet per person. The count holds to five when every girl gets her own sentence with her position and her features, and the model is Base. The second interaction clause is the fragile one: its prop decides, so a phone in hand or a basket held toward someone survives better than a verb alone.

The adult sweep still hit a wall at three bodies in a physical act, which is the harder case: a three-person act frame kept two torsos and two actions, and the third sat outside the canvas. For a scene above five people, or a physical tangle of three or more, split it into two frames or widen the canvas and accept smaller bodies.

## Failure table

| Symptom | Cause | Fix |
|---|---|---|
| Merged faces | two characters with the same hair and build | give each a different hair length or colour and a different outfit silhouette |
| Borrowed hair or outfit | features listed as tags with no owner | one sentence per person, feature inside the sentence |
| Missing clothing | a garment described for one person only | describe the garment for every person, including "bare shoulders" or "no hat" |
| Duplicated subject | one described person and a vague second | give the second a full packet, and keep the count tag |
| Swapped pairing | tag order used as a left/right cue | move the pairing into prose and repeat the placement word |
| Cloned pair | count plus action, no features | add the per-person packet before the action clause |

For a character who must stay identical across frames, a character LoRA is the stronger tool; see [references/loras.md](references/loras.md). For placement and frame edges, see [references/composition.md](references/composition.md).
