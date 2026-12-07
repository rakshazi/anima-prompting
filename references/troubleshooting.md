# Troubleshooting

Fix the prompt, then the settings, then the weights. The graph is rarely the problem: a wrong node fails loudly, while a wrong noun renders quietly.

## Strip the prompt down

When a frame is wrong and the cause is not obvious, cut it to the bone and add blocks back one at a time:

1. **Remove the LoRAs.** A style LoRA hides the prompt's own look.
2. **Remove the weights.** A weighted clause can deform the frame before it lands.
3. **Remove extra artists.** Keep one, or none.
4. **Remove the score tags.** Keep `masterpiece, best quality` or drop the quality block entirely.
5. **Reduce to one subject, one action, one place.** Render at 512x512.
6. **Add back one block per render:** identity, pose, place, style, then the LoRA.

The first frame that breaks tells you which block carries the defect. This costs four or five small renders and saves a dozen full-size guesses.

## Sort the seed from the prompt

Run the same prompt on four seeds. A defect on one seed is the seed; a defect on three or four is the prompt or the model's prior. A missing hand, a split tail or an invented sign on one seed gets a re-roll. The same defect on every seed needs a prompt fix: a noun, an owner, a camera, a positive clause.

This is also the honest way to test a fix. Change one clause, run four seeds, and keep the change only when the defect goes away on most of them.

**Compare on Base.** A prompt-quality A/B belongs on `anima-base-v1.0` at 30 steps, CFG 4.5. Turbo is distilled for speed, its detail and variety are compressed, and a finetune or a merge on top can hide a weak prompt behind a strong look. A comparison run on Turbo answers a question about that checkpoint. Two complex prompts on Base answer the question about the prompt. An artist or style A/B runs on the checkpoint you will ship: the artist table in [references/styles.md](references/styles.md) was measured on Turbo v1.2 at 10 steps, CFG 1.

## Symptom table

| Symptom | Cause | Fix |
|---|---|---|
| Flat generic style | quality prefix with no artist or medium, or pure tags | add one `@artist` or one medium tag; for a flat look, drop the quality prefix |
| Empty background | `simple background` was the only location word | replace it with a location and one or two anchors, then add depth prose |
| Merged characters | features listed as tags with no owner | one sentence per character, in reading order, feature inside the sentence |
| Cloned pair | count plus action, no features | give each person a full identity packet before the interaction clause |
| Clothing override | a location or act implies clothes; `completely nude` sits early | put the nude clause immediately before the act tags, or name the garment last |
| Extra tail | the tail clause is vague and the camera is behind | use the single-tail clause in [Failure table](references/adult.md#failure-table); crop one plume out of frame |
| Extra limb | a complex lift or a three-body act | simplify the lift, crop tighter, or split into two frames |
| Bad hands | interlocked or dynamic poses | use a static pose, keep hands apart, or crop them at the frame edge |
| Invented text | a sign was requested; `no text` garbled it | remove the sign noun, or shorten the phrase; `no text` cannot delete a requested sign |
| Censored look | `censored` in the positive, or a rating mismatch | put `censored` in the negative only above CFG 1, and match the rating to what is visible |
| Burned colours | CFG above 2 on Turbo | return to CFG 1.0; the negative needs guidance, and Turbo has none |
| Default busty build | no build tag, so the prior fills it | name the build: `small breasts`, `medium breasts`, `slim`, `toned` |
| Tag ignored | a near-empty tag, or a tag with no owner | describe the thing in prose, or weight the tag at 1.5 |
| Wrong character | a written feature overrode the character tag, or the tag is too thin to carry her | delete every feature clause and keep `name, series`; if she is still wrong, check her post count and build a verified identity packet, or use a character LoRA |
| An element appears twice | the same noun sits in the tag block and in the prose | keep one home for it: the tag or the sentence |
| Two or three copies of her on one canvas | a clause asks for what the crop hides: legwear under a bust portrait, a room beside `white background`, a thought bubble, two framing tags, or a layout spelled in words | cut the outfit to what the shot shows, drop the furniture and the bubble, keep one framing anchor and at most two hand actions; see [One figure per frame](references/composition.md#one-figure-per-frame) |
| A blink returns with the eyes open | the eye band missed the eyes, which happens on a tilted or half turned face | widen the band to `y` 18% to 60% of the face box, nearly the full width; see [Frame sets](references/frame-sets.md) |
| An inpainted mouth is a black blob over the chin | a masked inpaint gives free rein inside the band, and a wide open mouth is larger than the band | use plain img2img at 0.55 for mouths and whole expressions, and keep the masked band for eyes |
| A pasted band looks smeared or double-edged | the patch was scaled onto a face box detected again on the changed frame | skip the re-frame when every pixel outside the mask is identical; see [Frame sets](references/frame-sets.md#re-framing-a-patch-that-never-moved-destroys-the-face) |
| A whole set of frames drifts | one base frame was off, and its derives inherit it | fix the base, then re-render every derive of that scene |
| A stripe of stretched pixels at the bottom | the composition filled the floor by repeating its last row | raise the scale until the artwork reaches the floor, place the window lower, or keep the frame's own edge |
| Ears cut by the top edge, in every framing | the model fills the canvas and the cut is in the artwork | drop a looking-up camera, then outpaint the top strip so the model draws the ear tips; see [A frame that is cut by its own edge](references/frame-sets.md#a-frame-that-is-cut-by-its-own-edge) |
| The face reads badly at 256 px | the face occupies too little of the frame | compose the face to about 45% of the height and keep two or three large props |
| A tag does nothing | the tag has no training exposure | run `scripts/taglookup.py --audit`; a 0-post name is a phrase, so swap in the strong form or back it with prose |
| LoRA dead | file outside the loader list, or a non-Anima base | check `/object_info/LoraLoaderModelOnly`, then the file's base model |
| Subject small at the edge | a wide ratio with a standing prompt | place her with prose: "on the left third", "in the centre" |
| Text illegible | a long phrase on a small sign | shorten to one or two words; short signs render |
| Retro or painterly look collapsed to anime | the quality prefix is still on | drop the prefix, add a medium tag or the dataset route |

The last row is the most common: the prefix is a style choice, and it wins over a medium tag when both are present. [references/styles.md](references/styles.md) has the dial.

## The rating and the clothing

If a frame that should be explicit comes back clothed, the cause is usually a location or an act that implies clothing. The model renders the outfit that the scene expects. Put the nude clause directly before the act tags, and keep the location neutral. The same rule explains a sheer slip dress on a `safe` bed frame: the bed and the rating pull a bedroom register, and the clothing noun decides what she wears.

The reverse also holds: a fully clothed frame with `explicit` still gets a sexual register from the rating. Match the rating to the most explicit thing visible and let the nouns do the rest.

## Settings checks

- **CFG 1.0** for Turbo. Anything above 2 starts to burn colour and simplify the frame.
- **10 steps** as the default; 4 for a draft, 16 for a cleaner finish.
- **`er_sde` and `simple`** as the default sampler pair. `euler` reads softer and windswept, `euler_ancestral` softer still, `dpmpp_2m_sde_gpu` glossier and more varied.
- **512 to 1536 per edge**, both divisible by 16. A wide frame needs placement prose; a square frame at 2048 can hide an arm.
- **The negative at CFG 1** changes nothing. Spend the tokens on the positive.

Adult-specific symptoms, including the tail split, the busty default and the clothing override under a sex act, are in [Failure table](references/adult.md#failure-table).
