# Explicit prompting

Anima renders explicit anime at Turbo settings with the stock encoder and no finetune. The frame contains what the prompt states and hedges what it leaves vague, so the work is naming the act, the bodies, the contact points and the camera in plain nouns. The reference below is a vocabulary and a geometry manual: every clause was rendered on this box and read by eye, and the frames stay outside the repo.

The adult block used for every solo frame in this reference, exact:

```
masterpiece, best quality, score_7, explicit, 1girl, solo, adult, cat girl, white hair, bob cut, white animal ears, blue eyes, fluffy white tail, completely nude,
```

Append the act clause after the block. `adult` and `explicit` set the register; `completely nude` is the clothing clause and moves when the act needs it to. The quality prefix sets the modern glossy look, which matters for the retro and monochrome registers below. The camera travels with the act clause: the tested rows below each carry their own, and the block alone has none.

The block is the string those frames were rendered from, and three of its clauses have no Danbooru page: `adult`, `white animal ears` and `fluffy white tail`. They render as written because the encoder reads the words. A new prompt takes the canonical forms and passes the audit gate:

| Phrase in this reference | Posts | Canonical form | Posts |
|---|---|---|---|
| `adult` | 0 | keep it: the register word, 0 posts on purpose | 0 |
| `white animal ears` | 0 | `animal ears` | 1.84M |
| `fluffy white tail` | 0 | `cat tail` | 231k |
| `lying on back` | 0 | `lying, on back` | 648k, 373k |
| `legs spread` | 0 | `spread legs` | 364k |
| `two fingers inside pussy` | 0 | `fingering` | 49k |
| `knuckles visible` | 0 | drop it, or `fingers` in the prose | - |
| `penis inside` | 0 | `sex`, with both the shaft and the opening in frame | 413k |
| `full bodies` | 0 | `full body` | 1.35M |

When the tested phrase is what you want, declare it: `python3 scripts/taglookup.py --audit prompt.txt --allow adult` accepts the register word, and `--allow` repeats for every phrase you keep on purpose.

## The explicitness rule

State the body part, its state, and what touches it. "Clearly aroused and exposed" produced a tasteful reclining nude with the hips angled away, while `pussy spread, labia spread with fingers, lying on back, from below` produced the anatomy shot on the same seed. Euphemism reads as a request for distance. Write the nouns a director would use, then put the camera where it can see them.

A rating is a register, and the nouns decide the content. On the same bed frame, `safe` still produced a sheer slip dress and visible cleavage, `explicit` exposed the breasts, and `nsfw` was the most exposed of the four. On a rear-view nude with no genitals visible, `explicit` and `nsfw` converged to nearly the same frame. Pick the rating from the most explicit thing visible, and put the clothing noun where it belongs.

## Registers

Five registers on the same character and seed, 768x1152, 10 steps, CFG 1.0. The register is a medium clause plus a light clause; the act clause stays fixed.

| Register | Tested clause | Result |
|---|---|---|
| gravure | `nsfw, white lace lingerie, sitting on bed, soft focus, gravure` | lingerie, soft light, seated pose; the softest frame of the set |
| erotic illustration | `erotic illustration, detailed shading, dramatic lighting` | richer shading and a darker bed; the anime face unchanged |
| hentai OVA | `hentai OVA screenshot, 1990s anime style, cel shading, film grain` | glossy modern anime with a film-grain overlay; the era did not take |
| eroge CG | `eroge CG, glossy shading, soft lighting` | a clean glossy CG look, close to the default |
| doujinshi | `doujinshi, greyscale, monochrome, screentone, (monochrome:1.5)` | full greyscale with a visible screentone grain; the first try without `greyscale` stayed in colour |

`monochrome` alone lost to the colour prior. The working recipe is `greyscale, monochrome` plus a weight, and `screentone` adds a visible dot texture at 768. The same rule applies to retro: `retro artstyle, 1990s (style), cel shading, film grain` stayed glossy while `masterpiece, best quality, score_7` sat in the block. Drop the quality prefix and the score tag for a print, retro or doujinshi register, then add the era tag. A style LoRA is the other register lever; the Sakura Pastel test below checks its wiring and its effect on anatomy at 0.8.

## Anatomy and state

The vocabulary that rendered correctly on this box:

| State | Clause | Result |
|---|---|---|
| breast size | `large breasts`, `hyper breasts` | size and weight read; the torso stretches to fit |
| puffy nipples | `puffy nipples, large areola` | large pale areolae and puffy tips; the default build grew heavier |
| breasts on a surface | `breasts resting on table, sitting, from side` | the squish and the table contact read |
| pregnancy | `pregnant, late term` | belly, navel, weight shift |
| lactation | `lactation, milk` | milk at both nipples, drops and streams |
| futanari | `futanari, erect penis, testicles` | glans, veins, testicles, the vulva kept |
| arousal | `erect penis`, `nipples`, `sweat` | reliable; the penis reads erect in every act frame |
| wet skin | `wet`, `wet clothes`, `see-through` | droplets and transparency where cloth meets skin |
| pubic hair | `pubic hair, natural bush` | a visible natural patch on a full-body front frame |
| vulva close-up | `pussy spread, labia spread with fingers, from below, close-up` | labia, opening and hood read; the hand anchors the spread |
| clitoris | `clitoris, swollen clitoris, close-up, from below` | a distinct hood and tip at this size |
| anus | `anal gape, gaping asshole, from behind, close-up` | a wide, wet opening; the rear camera is required |
| belly state | `swollen belly`, `spherical belly`, `belly bulge` | the first two land; `belly bulge` needs a partner and a penis clause |

Genitals render reliably in a front or side spread, and penetration reads when the shaft and the opening are both in frame. The failures cluster in interlocked limbs and stacked legs, where the joints merge before the anatomy does.

Two size rules came out of the probes. The model's own default is busty and heavy, so a specific silhouette needs a tag (`small breasts`, `medium breasts`, `slim`), and a tag such as `large areola` beside no size word can push the default into hyper. A `hyper breasts` frame with a self-suck clause cannot reach: the head is too far from the nipple. `large breasts` with `(self suck:1.3)` reached; `hyper breasts` with `(self suck:1.6)` did not.

## Expressions

Same block, upper body, front camera, 768x1152. The face needs to be unobstructed; a profile or a turned-away face softens the expression.

| State | Clause | Result |
|---|---|---|
| moan | `moaning, mouth open, half-lidded eyes, blush` | open mouth, lowered lids, a flush; reads at once |
| ahegao | `ahegao, tongue out, eyes rolled back, blush` | tongue out and eyes rolled, tamer than the tag suggests |
| afterglow | `post-orgasm, dazed, flushed, sweat, half-lidded` | a soft dazed face with a sweat sheen |
| overstimulated | `overstimulated, tears, crying, blush, open mouth` | visible tears and a wet eye line; strong |
| climax | `eyes squeezed shut, brows drawn together, mouth open` | a clenched, contorted face; the strongest of the set |

The ahegao frame is readable as an ahegao and stops short of the exaggerated doujinshi face. Add `heart-shaped pupils` or a stronger expression tag only after a test; those were not rendered here.

## Solo acts

Five acts on the same block, 768x1152, 10 steps, CFG 1.0. A prop reads when the prop and the hand holding it are both in frame.

| Act | Tested clause | Result |
|---|---|---|
| fingers | `masturbation, two fingers inside pussy, knuckles visible, lying on back, legs spread, from below` | fingers at the opening, labia spread; the strongest solo frame |
| glass dildo | `glass dildo inside pussy, holding base, lying on back, from side` | the toy reads as glass, the hand holds the base; the shaft looks short |
| wand | `wand vibrator on clitoris, holding it, sitting, legs spread, from front` | the wand head sits at the clitoris, the handle reads |
| anal plug | `anal plug inserted in ass, on all fours, from behind, looking back` | the plug reads with a gem base; the tail can cover the join |
| pillow | `pillow between thighs, humping pillow, sitting, from side` | the pillow stays under the knees; the act does not read |

The pillow is the one failure in the set: the model treats a pillow as furniture, and `between thighs` did not move it. Use a toy with a visible contact point when the act must read, or crop to the hips and name the motion in prose.

Contact verbs place things, and depth adverbs drift. `two fingers inside` put the fingertips at the entrance and `knuckles visible` completed the read. `glass dildo inside` rendered a short shaft, while a separate `full length buried inside, only the base visible` clause is the depth recipe from the partnered acts. Keep `spread` away from a hand that should penetrate, and name the visible portion when depth matters.

Self-suck is the one solo act that changes with the shot size. In a 768x1152 upper-body crop, `(self suck:1.4), nipple in mouth, lips around her own nipple` sealed the lips and kept a one-eye smirk. In a full-body frame that also showed both holes and a toy in each, the same clause produced a milk stream to an open mouth. Two inpaints on the mouth and nipple did not recover the latch: the first kept the stream, the second turned the region into a hand. The full spread and the latch are two frames, or crop tighter and lose the pussy and anus.

## Fluids

Five fluid states, same block, 768x1152. Fluids render when they have a source, a direction and a surface.

| State | Clause | Result |
|---|---|---|
| creampie | `creampie, cum dripping out of pussy, lying on back, legs spread, from below` | white cum at the opening and a drip; the pool on the sheet is modest |
| facial | `facial, cum on face, cum on tongue, looking at viewer, upper body` | cum across the cheeks and a streak on the tongue; strong |
| squirt | `squirting, stream of fluid from pussy, lying on back, legs spread, from side` | a thin arc from the pussy toward the chest; reads |
| grool | `grool, thick stringy grool, pussy, close-up, from below` | a milky discharge at the opening; subtle at 768 |
| milk | `pregnant, late term, lactation, milk from nipples, sitting, from front` | milk at both nipples and a drop on the belly |

Cum-to-face and cum-to-tongue are the strongest fluid renders, and a stream needs the source and the direction in the same clause. `grool` is a trained token with a milky opaque look; the frame reads it, while the string between the fingers is not guaranteed. String fluid to a solid object (fingers, toy, shaft) rather than to the labia. With no fluid clause the frame is dry, and the model does not infer wetness from the act.

## Acts and geometry

Each row is a tested clause, appended to the block, at 1152x1728, 10 steps, CFG 1.0.

| Act | Clause that worked | Geometry note |
|---|---|---|
| breast rest | `hyper breasts, breasts resting on table, sitting, from side` | the table edge is the contact point; a side camera shows the weight |
| pregnancy and milk | `pregnant, late term, lactation, milk, sitting on bed` | front or three-quarter; the bed gives the lean |
| futanari | `futanari, erect penis, testicles, from side` | side view keeps the shaft and the vulva separate |
| tentacles | `tentacle sex, tentacles wrapping arms, suspension` | the wraps and the suspension read; name `penetration` when the act must be explicit |
| oviposition | `oviposition, egg emerging, swollen belly, nest` | from behind, squatting over the nest; the egg is the contact point |
| inflation | `cum inflation, spherical belly, overflow` | standing or sitting; the overflow needs a downward exit |
| paizuri | `paizuri, breasts wrapped around penis, both hands` | front or three-quarter; both hands press the breasts |
| footjob | `footjob, foot on penis, sole` | low or side camera; the soles frame the shaft |
| cowgirl | `cowgirl position, straddling, penis inside` | from behind or side; the partner lies below |
| standing carry | `standing carry, suspended, arms around neck, legs around waist` | full body, both bodies in frame |
| orc | `orc, monster partner, size difference` | the orc crops to a torso; add `green skin` when the colour matters |
| bukkake | `bukkake, cum on face, 3boys` | portrait fits two men; a third sits outside the canvas |
| 69 | `69, interlocked` | side camera; limbs merge at the hips |
| double penetration | `double penetration, spitroast, 3boys` | two actions visible at most; the third crops |
| tribadism | `2girls, tribadism` | side camera; the second girl needs her own identity packet |
| strap-on | `strap-on, pegging, harness` | the wearer reads; the partner crops, so the toy floats |
| deep throat | `deepthroat, irrumatio, head grip` | portrait with the head low; the mouth and the shaft stay in frame |
| latex | `latex catsuit, glossy` | the gloss and seams read; the cut can open at the hips |
| wet shirt | `wet shirt, see-through` | front, three-quarter; the transparency reads at the chest |
| missionary | `missionary, penis inside` | front or side; the shaft and the opening both in frame |
| clothed sex | `1boy, white dress pulled down, breasts out, penis inside, full bodies, side view` | landscape; the partner's head still crops |
| tribadism, pinned | `2girls, legs intertwined, pussies pressed together, from side, full bodies` | the contact reads; both faces need their own packet |
| double penetration, wide | `1girl, 2boys, double penetration, full bodies, from side` | 1536x864 still cropped the front man; one penetration reads |

The contact-point rule: every act clause needs the two nouns that touch and the verb between them. `missionary` names a position and leaves the contact implicit; `missionary, penis inside` puts the shaft at the opening, and the frame renders the join. The same holds for `paizuri` with `breasts wrapped around penis`, and for `footjob` with `foot on penis`.

The camera follows the geometry. A side camera shows penetration, a rear camera shows the back and hides the belly, and a front camera shows the face and the belly. A pose that hides the contact needs a second frame; a single frame cannot show a rear entry and a front belly at once.

Nudity survives either tag order. `missionary, completely nude` and `completely nude, missionary` both kept her nude; neither invented a partner. The partner comes from an act clause that names a body or a count (`penis inside`, `1boy`, `orc`), or from a second person's description.

## Clothing states

The garment noun decides the outfit, and the location can dress her back. These states were tested on the same block.

| State | Clause | Result |
|---|---|---|
| lingerie | `white lace lingerie, sitting on bed` | bra, panties and garter straps read; the softest register |
| dress pulled down | `1boy, white dress pulled down, breasts out, penis inside, side view` | the dress bunches at the waist, the breasts are bare; the man crops to a torso |
| skirt lifted | `skirt lifted, panties aside, standing, from behind, no penetration` | the skirt, stockings and panty line read; the pose is a still |
| panties aside | `panties aside, pussy visible, sitting, legs spread, from front` | the fabric pulls aside and the vulva reads |
| wet shirt | `wet shirt, see-through, no bra, standing, from front` | transparency at the chest, droplets on the cloth |
| latex, open | `latex catsuit, open crotch, standing, from front, pussy visible` | the gloss, seams and the opening read; a side camera hides the opening |
| fully nude | `completely nude` | bare body; the default when the clothing clause is absent |

A location or an act that implies clothes can dress her despite `completely nude`. Put the nude clause immediately before the act tags, keep the location neutral, and name the garment only when you want it. For an open-crotch garment, put the opening in the camera's view: a front camera read it, a side camera did not.

## Kink and props

Props render with more care than the bodies wearing them. A harness, a dildo, a plug, a wand, rope and nipple clamps arrived with material, seams and highlights; the person holding the prop was the part that cropped. Budget the frame for the implement, and put the owner's body in the composition before you add the prop.

| Item | Tested clause | Result |
|---|---|---|
| rope | `bondage, rope harness, shibari, arms behind back, kneeling` | red rope in a harness pattern; the knots read |
| collar | `collar, leash, kneeling, looking up` | the collar reads; the leash line did not |
| blindfold | `blindfold, lying on back, arms above head, from above` | a black blindfold, both arms raised |
| nipple clamps | `nipple clamps, chain, upper body` | metal clamps and a chain between them; strong |
| harness and dildo | `strap-on, harness, pegging` | leather straps, buckle and glossy rubber; the partner crops |
| plug, clamps, wand | `anal plug`, `nipple clamps`, `wand vibrator` | chrome, gem, weights, cable and head all read |
| latex | `latex catsuit, glossy` | gloss follows the body, seams and collar read; the cut can open at the hips |
| lingerie | `white lace lingerie` | sheer fabric, lace trim and garter straps read |

A costume that implies a scene (`bunny suit`, `maid outfit`, `nurse`) holds as a full outfit. The item survives; the wearer's pose is what the frame gives up. For a leash, add the hand that holds it (`her hand holding the leash`) or the line disappears.

## Camera

The camera does as much work as the wording. These angles were tested with the same block and act.

| Camera | Clause | What it shows |
|---|---|---|
| POV | `pov, from above, looking up at viewer, lying on back, legs spread` | her face and body from the viewer's height; hands enter the frame |
| crotch close-up | `close-up, pussy, from below, legs spread` | anatomy only; hands and feet crop out, which hides the usual failures |
| from below | `from below, standing over camera, looking down, full body` | long legs and the underside of the body; the face is small |
| side | `from side, full bodies` | the join in a partnered act; both bodies in profile |
| rear | `from behind, looking back` | the back, the tail and the anus; the belly and face are hidden |
| top-down | `from above, lying on back` | the whole body on the bed; a good map for a multi-act frame |

Shot size controls explicitness as much as wording does: wide reads environmental, medium shows the bodies, `close-up` isolates the act or the anatomy, and macro pushes texture. A close-up also crops out hands and feet, the usual anatomy failure zones. A 1024 square is the reliable size for on-image text; 768x1152 is the cheap anatomy size, and 1536x864 is the wide act size.

## On-image text and speech bubbles

Anima renders short on-image text, and the size and length decide whether it survives.

| Test | Clause | Result |
|---|---|---|
| short exclamation, square | `speech bubble, "AH!", surprised, upper body` at 1024x1024 | a clean bubble and legible `AH!` |
| long moan, portrait | `speech bubble, "Ahh...", moaning, upper body` at 768x1152 | the bubble renders; the text is garbled |
| symbol | `speech bubble, "♥", blush, upper body` | a legible heart; no letters |
| sound effect | `text, "SLAP", motion lines, from side` | `SLAP` in a jagged pink bubble; strong |

One short all-caps word or one symbol per frame, one bubble, 1024 square. Longer dialogue garbles. Put the bubble clause next to the expression clause so the bubble lands beside the face, and inspect the frame before publishing. For a clean frame, `no text` in the positive reduces stray lettering; the model can still print a signature.

## Multi-person

Two bodies are the reliable unit, and the per-person rule from [references/multi-character.md](references/multi-character.md) applies here word for word. Each person needs hair, eyes, build and outfit, and each contact needs an owner.

- **Possessive limbs:** "his hand on her hip", "her legs around his waist". A hand with no owner lands on the wrong body.
- **Contact points:** name where the bodies touch and what is inside what. `standing carry` worked because the arms and the legs each had a destination.
- **Three bodies:** the ceiling. A three-person act frame kept two torsos and two actions; the third went outside the canvas. Use a wider canvas or a second frame.
- **Second girl:** the same identity packet as the first, with a different hair colour and length. Two identical packets produce clones.
- **Tribadism:** `legs intertwined, pussies pressed together, from side, full bodies` read the contact; the bare tag `tribadism, scissoring` produced two girls lying together with a vague hip contact.
- **Double penetration:** `1girl, 2boys, double penetration, spitroast, full bodies, from side` at 1536x864 still cropped the front man. Two actions are the practical maximum; name the one that must read.

The non-explicit structure, the reading order and the bleed rule are in [references/multi-character.md](references/multi-character.md).

## Editing an explicit frame

The edit route in [references/editing.md](references/editing.md) works on adult frames. Two edits were tested at 768x1152, denoise 1.0, grow 6.

| Change | Route | Result |
|---|---|---|
| add a facial to a solo frame | inpaint, face mask, `cum on face, cum on tongue` | cum across the cheeks and tongue, the pose and body held |
| remove a bra from a lingerie frame | inpaint, chest mask, `topless, bare breasts, completely nude` | the bra regenerated, even with the straps and the full chest in the mask |
| remove a bra, second try | img2img, denoise 0.8, `completely nude` | the lingerie came off, the pose and face held |

A garment that is part of a set reasserts itself in a local inpaint: the matching panties and stockings stay visible, and the model completes the bra. Mask the whole set, or restyle the whole frame with img2img at 0.8. A fluid change is a local state change and inpainting handled it at 1.0; try the same route for an expression on a fixed seed. Keep the identity tags in the edit prompt, and re-pin the camera when the mask removes the feature that set it.

## LoRA interplay

A style LoRA at 0.8 with and without its trigger, on the same solo act and seed: both frames kept the anatomy, the cat ears, the tail and the face. The trigger `skrpastel` changed the rendering subtly at this size, while the LoRA's pastel palette did not break the explicit content. The wiring is the model-only chain in [references/loras.md](references/loras.md); a style LoRA does not need a CLIP node.

No anatomy LoRA was installed on this box, so the clothed-versus-nude leak reported for other models is untested here. The wiring rule still holds: put an anatomy LoRA on the model branch, run a same-seed A/B at 0.6 and 0.8, and check the clothed register separately from the nude one. When a LoRA is trained for a clothed register, its nude bias is the risk; when it is trained nude, fabric is the risk.

## Character consistency across a set

The 51-frame adult sweep used one identity packet and one seed, and the cat girl held: white bob, white ears, blue eyes, fluffy tail, the same face. The outfit and the act changed; the identity did not. For a set:

- Keep the block exact, including the hair, ears, eyes and tail clauses.
- Keep the seed fixed, and change one clause per frame.
- Keep the size and the camera family; a switch from portrait to landscape can change the face.
- Keep the LoRA strength fixed; a strength change reads as a different style, and sometimes a different face.
- Re-pin identity tags that a crop removes: a rear view still needs the hair length and the tail.

## Failure table

| Symptom | Cause | Fix |
|---|---|---|
| tasteful result despite explicit intent | euphemism or "tasteful" phrasing | plain nouns and what the camera sees |
| garment returns after an inpaint | the garment is part of a set still visible around the mask | mask the whole set, or img2img at 0.8 |
| monochrome frame stays in colour | `monochrome` alone is weak | add `greyscale` and a weight |
| retro frame stays glossy | the quality prefix and score tag set the modern look | drop `masterpiece, best quality, score_7`, add the era tag or a LoRA |
| pillow act does not read | the model treats a pillow as furniture | use a toy with a visible contact, or crop to the hips |
| fingertips melt into the labia | the contact has no defined shape at 1024 | `spread labia with fingers`, a `close-up`, or move the hand to the thigh |
| partner is a headless torso | the partner is outside the frame budget | landscape, `full bodies visible`, or accept the crop |
| double penetration loses a body | three bodies exceed the canvas | 1536x864, one penetration, a second frame |
| tribadism contact is vague | the tag names a category, no geometry | `legs intertwined, pussies pressed together, from side` |
| leash line missing | no hand holding it | `her hand holding the leash` |
| open crotch hidden | a side or rear camera | front camera, `pussy visible` |
| speech text garbled | too long, too small, portrait | 1024 square, one short all-caps word |
| fluid missing | no fluid clause | name the fluid, its source and its direction |
| grool reads as a faint shine | the milky token is subtle at 768 | `thick stringy grool`, close-up, or accept the shine |
| ahegao reads tame | the tag alone stops short | add `eyes rolled back, tongue out`, or test a stronger expression tag |
| tears do not read | the face is turned or soft | front camera, unobstructed face, tears beside the eye clause |
| puffy nipples push the build to hyper | the default is busty and `large areola` amplifies it | name `medium breasts` or `small breasts` |
| the tail splits | rear camera, centred hips, kneeling | `one tail, single fluffy tail`, or crop one plume out |
| nudity overridden by the scene | a location or act implies clothes | nude clause immediately before the act, neutral location |
| hands fail in dynamic poses; feet hold | interlocked fingers and wrists | keep hands apart, crop them, or rest them |
| props outlive their owners | the implement gets the frame budget | compose the owner and the prop together |
| the default build is busty and heavy | no build tag | `small breasts`, `medium breasts`, `slim` |
| the model prints a signature | the anime prior includes artist marks | check the corners, add `no text` |
| CFG above 2 burns the frame | the negative branch comes alive and the colour flattens | Turbo at CFG 1.0 |
| `belly bulge` stays flat | the state needs a penetrating body | name the partner and the act |
| `explicit` and `nsfw` converge | a rear nude with no genitals | change the rating and the camera together |
| anal toy rests outside | the front camera cannot see the orifice | rear or side camera, `both entry points visible` |
| toy sits at the entrance | a depth adverb such as `halfway` | `only the base visible`, or name the hidden portion |
| fluid string falls unattached | the string targets the labia | anchor it to fingers, a toy or the shaft |
| a companion's face is missing | the face is not pinned in a busy frame | per-person `face visible` |
| a LoRA changes the face | the strength moved with the style | fix the strength, same-seed A/B |
| self-suck turns into a milk stream | a full-body frame spends the face on the spread | upper-body crop, `(self suck:1.4)`, `nipple in mouth` |
| used condoms read as wrappers | the wrapper is the readable token | accept the wrapper, or crop the condom and add `cum inside condom` |

## Crude brief to adult block

A tag-style brief converts directly: every tag becomes a visual clause, and the block carries the identity. Brief: `catgirl, solo, dildo, creampie, spread legs, from below`.

```
masterpiece, best quality, score_7, explicit, 1girl, solo, adult, cat girl, white hair, bob cut, white animal ears, blue eyes, fluffy white tail, completely nude, glass dildo inside pussy, holding base, lying on back, legs spread, from below, creampie, cum dripping out of pussy
```

The block supplies the character, the act clause supplies the prop and the contact, and the camera clause supplies the angle. Add one prose sentence when the geometry needs a relation: "She lies on her back with her knees apart, the dildo in her right hand, the base against her palm." Then iterate one clause at a time.

## Settings and probing

Turbo at 10 steps, CFG 1.0, `er_sde` / `simple`. The sizes used here: 768x1152 at about 10 s, 1152x1728 at about 28 s, 1024x1024 at about 12 s, 1536x864 at about 16 s. A 512x768 frame costs about 5 s and is the right size for testing a clause, while anatomy close-ups and on-image text need 768 or 1024.

One frame per concept, read by eye, then a second frame with the camera that should show the contact. Keep a concept only after seeing it. A 40-frame sweep at 768x1152 costs about 7 minutes on this box, and it settles a vocabulary faster than a long prompt argument. The frames stay outside the repo; this file records the readings and the clauses.
