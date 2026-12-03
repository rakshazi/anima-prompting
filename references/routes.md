# When the brief contains

The lookup from a kind of ask to the file and section that answers it. The route files carry the method; this table is the index.

| Brief | Do this | Read |
|---|---|---|
| an anime character | count, identity packet, one pose, one place | [Character identity](references/core.md#character-identity) |
| a known character | name, series, visible appearance; a tag when the character has real representation | [Character identity](references/core.md#character-identity) |
| two to five characters | count, one sentence each with her position and features, left to right; five holds on Base | [references/multi-character.md](references/multi-character.md) |
| a named style | one `@artist` or one medium tag, then a same-seed A/B | [references/styles.md](references/styles.md) |
| a non-anime or painterly look | put `deviantart` or `ye-pop` on line one and caption on line three | [Dataset tags](references/core.md#dataset-tags) |
| a background that must not be empty | location, one or two anchors, depth prose, time and weather | [Background construction](references/composition.md#background-construction) |
| on-image text | a short phrase in quotes; one or two words is reliable | [references/troubleshooting.md](references/troubleshooting.md) |
| a LoRA | model-only chain, trigger at the front, same-seed strength ladder | [references/loras.md](references/loras.md) |
| an edit to an existing frame | img2img for a restyle, a mask for a local change; denoise sets how much changes | [references/editing.md](references/editing.md) |
| a bad result | strip to one subject and add blocks back one at a time | [references/troubleshooting.md](references/troubleshooting.md) |
| a flat or retro look | drop the quality prefix, add a medium or era tag; on 1.2 add `anime coloring` for flat 2D anime | [references/styles.md](references/styles.md) |
| a flatter, more neutral look for a style LoRA | 1.2b at 8 steps, `euler`, no quality tags | [references/styles.md](references/styles.md) |
| a gloss and saturation boost at 1536 or 2048 | the official Highres/Aesthetic Boost at 1.0 | [references/loras.md](references/loras.md) |
| a fast sampler on Base | the official Turbo LoRA at 1.0, 8 steps, `euler` | [references/loras.md](references/loras.md) |
| a 4koma or strip | the panel count, `Panel N:` sentences, one identity at the top | [4koma and comic panels](references/composition.md#4koma-and-comic-panels) |
| an exact pose | one pose tag, then prose for the limb that carries the weight | [Pose tags](references/composition.md#pose-tags) |
| a character sheet | front, side and back views, `simple background` | [Character design sheets](references/composition.md#character-design-sheets) |
| an adult scene | the adult block, the act noun, the contact point, the camera that shows it | [references/adult.md](references/adult.md) |
| a resolution outside 512-1536 | test one frame first; read the size note | [Sizes](references/rendering.md#sizes) |
| an SDXL, Pony or Flux LoRA | wrong base; use an Anima file | [references/loras.md](references/loras.md) |
