# Composition, camera and background

Everything here is about where the subject sits and what fills the rest of the frame. The tag syntax lives in [references/core.md](references/core.md); the vocabulary lives in [references/tags.md](references/tags.md).

## Camera and framing

These six camera tags were rendered at 1024x1024 on the same subject, seed 424242, 10 steps, CFG 1.0. Each line below is the exact prompt:

```
masterpiece, best quality, score_7, safe, 1girl, solo, grey hair, blue eyes, white dress, standing, looking at viewer, simple background, from above
masterpiece, best quality, score_7, safe, 1girl, solo, grey hair, blue eyes, white dress, standing, looking at viewer, simple background, from below
masterpiece, best quality, score_7, safe, 1girl, solo, grey hair, blue eyes, white dress, standing, looking at viewer, simple background, wide shot
masterpiece, best quality, score_7, safe, 1girl, solo, grey hair, blue eyes, white dress, standing, looking at viewer, simple background, close-up
masterpiece, best quality, score_7, safe, 1girl, solo, grey hair, blue eyes, white dress, standing, looking at viewer, simple background, dutch angle
masterpiece, best quality, score_7, safe, 1girl, solo, grey hair, blue eyes, white dress, standing, looking at viewer, simple background, from behind
```

| Tag | Result |
|---|---|
| `from above` | high angle, face tilted up at the camera |
| `from below` | low angle, legs in the foreground, skirt lifted by perspective |
| `wide shot` | full figure small in the frame, environment has room |
| `close-up` | face fills the frame, eyes and mouth carry the image |
| `dutch angle` | the frame tilts, the body runs on a diagonal |
| `from behind` | back to camera, head turned slightly |

`upper body`, `cowboy shot` and `full body` are the standard framing tags with no probe of their own; they are in [references/tags.md](references/tags.md). `eye level` and `three-quarter view` have empty pages on Danbooru, so write those two as prose (`seen from eye level`, `turned three-quarters to the viewer`) and rely on `from side` or `from behind` when a real tag will do.

A wide frame needs placement prose. At 1536x864 the standing prompt put the girl small at the right edge and left most of the canvas empty, while at 1152x1728 the same prompt filled the frame. When the ratio is wider than 4:3, say where she stands: "on the left third, facing right" or "in the centre, the street opening to the right".

## Pose tags

Eight poses on the same subject, seed 424242, 1024x1024. One pose tag per frame, then prose for the limb that carries the weight.

| Tag | Result |
|---|---|
| `standing` | control pose, hands at the sides, the frame reads at once |
| `sitting` | on the ground, legs to one side, one hand behind for support |
| `kneeling` | one knee down, body upright |
| `lying, on back` | on her back, legs up and bent, the dress bunches; one leg can twist |
| `all fours` | head near the floor, hips high; the face can disappear behind the hair |
| `arms up` | both hands behind the head, elbows wide |
| `hand on own hip` | one hand at the waist, the other relaxed |
| `looking back` | body away, head over the shoulder |

`lying, on back` and `all fours` are the two that need a second clause: name the supporting arm or the face (`face visible, looking at viewer`) and keep the hands out of the weight path. A pose that puts a hand or a foot under the body merges the joint before the anatomy reads. For an exact limb placement, use prose, and for a held object name the hand and the object together (`her hand on the hilt`, `holding a sword`); the prop gets the detail and the owner can crop. The prop tests are in [Kink and props](references/adult.md#kink-and-props).

## Lens and depth

| Tag | Use |
|---|---|
| `depth of field` | shallow focus, subject sharp |
| `blurry background` | background falls off |
| `bokeh` | discs of out-of-focus light |
| `foreshortening` | a near limb reads large |
| `perspective` | converging lines into depth |
| `fisheye` | curved wide lens |
| `panorama` | very wide frame |

These are vocabulary tags; no probe tested them as levers. The reliable depth trick in the probes was prose: name what sits in the foreground, the middle ground and the background. The city-street frame that held the most depth used exactly that shape.

## Composition tags and reading order

- `solo` keeps one person in frame. `solo focus` allows a second body while one carries the image.
- `close-up` and `from above` combine into a face-led frame; `wide shot` and `from below` combine into an environment-led frame.
- Booru has no positional tag. "On the left" is prose, and the prose works: with two girls, the left/right sentences bound each hair colour and dress to the correct girl. See [references/multi-character.md](references/multi-character.md) for the full rule.
- Read order is left to right, then top to bottom. Describe the leftmost person first, then the next, then the last. A prompt that interleaves two people invites swapped features.
- A character design sheet reads front, side, back. A 4koma reads panel by panel. Both layouts put the reading order in the prose.
- `projected inset` puts a larger projected image of a face or scene behind the subject, like a poster or a memory. The author's Metal Gear poster put `official art, @shinkawa youji, profile, projected inset` in the tag block and produced a Miku face above a kneeling Teto, with a second inset face behind. Five seeds on this box all reproduced the big projected face behind the kneeling figure, with a smaller second inset in some. Pair it with `official art` and one artist.

## Light

Name the source and the direction. A lamp on a nightstand, a window on the left, sun behind the trees: the model places the shadow from the noun, and a vague "beautiful lighting" gives a flat frame.

| Tag | Use |
|---|---|
| `backlighting` | light behind the subject, rim on the hair |
| `sunlight` | direct sun |
| `sunbeam` | a shaft through a gap |
| `light rays` | visible rays through air |
| `dappled sunlight` | light through leaves |
| `golden hour` | warm low sun |
| `sunset` | low warm sun with colour |
| `moonlight` | cool night light |
| `neon lights` | coloured signage |
| `chiaroscuro` | strong light and dark modelling |

These are vocabulary tags. In the probes the light came from scene nouns and prose rather than a lighting tag: a window in the room frame, a bedside lamp in the bedroom frame, wet pavement and shop windows in the city frame. Write the source first, then add a lighting tag when the scene needs a mood.

## Background construction

A background needs four things, in this order:

1. **A location noun:** `city street`, `bedroom`, `forest`, `classroom`. This is the word that decides the frame.
2. **One or two anchors:** `shop signs`, `a bench`, `a window`, `wet pavement`. Anchors give the eye something at middle distance.
3. **Depth:** what sits behind the anchors, in prose. `tall buildings fade into the distance behind her`.
4. **Time and weather:** `night`, `rain`, `sunset`, `fog`. These set the palette and the light direction.

The tested city-street prompt (e8-b3), exact:

```
masterpiece, best quality, score_7, safe, 1girl, solo, grey hair, blue eyes, white dress, standing, city street, looking at viewer, A girl with grey hair stands in the foreground of a busy city street. Shop signs and wet pavement fill the middle ground, and tall buildings fade into the distance behind her.
```

That frame had wet reflective pavement, lit shop windows, a legible sign and a deep perspective. Adding `scenery, detailed background` to the bare location (e8-b2) sharpened the storefronts. Replacing the location with `simple background` produced a white void. The location noun carries the frame; the anchors and the prose make it populated.

When a character prompt keeps returning a plain ground, add a location and one anchor before you add more quality tags. `anime screenshot` also pulls a framed still with a background, which is a useful second lever.

**A bare location tag can lose.** The three-girl and four-girl sweeps on Base carried `park, standing` in the tag block, with four to five identity sentences after it, and every frame out of ten came back on a white void. The location noun starts the frame, and the anchors plus the depth sentence are what make it appear; a tag alone beside a heavy character block did nothing on 10 of 10 seeds.

## One figure per frame

A bust portrait of one girl came back as a character sheet, two or three copies of her on one canvas, on 12 of 161 frames of a generated set. Every one traced back to a clause that asked for something the crop cannot show, and the model resolved the conflict by drawing a second view.

| What was in the prompt | What came back |
|---|---|
| `head and shoulders, bust portrait` beside `black pleated miniskirt, black thighhighs, zettai ryouiki` | the bust, plus a small full-body view so the legwear could appear |
| a plain background beside `desk, chair, keyboard` | a room, then a second panel to show it from another angle |
| `thought bubble` | a small second her inside the bubble, which counts as a second face |
| `drumming fingers, hand on chin` beside `head and shoulders, long shot` | two views, one per hand action |
| `face upper third, bust middle, hips lower half` | a vertical three-panel layout, because that is what the words describe |

Measured on the fix: `solo focus, upper body` alone held on one of three frames that still failed, a wider framing held on another, and removing the contradicting clause held on all of them. The clause was the cause, so cutting the clause was the fix.

The rules that removed all 15:

1. **Name only the outfit the shot shows.** A hidden detail gets drawn, and an outfit part outside the crop is a request for a wider crop.
2. **No furniture or scenery beside a plain background.** `white background` and a desk are a contradiction, and the model resolves contradictions by adding canvas.
3. **No bubble, panel or collage tags** unless the frame is a comic. A thought bubble is a container, and the model fills it with a second drawing of her.
4. **One framing anchor and at most two hand actions.** Two framing tags let the model satisfy both by drawing two frames; a third hand action has no room in one pose.
5. **No layout in words.** `face upper third, bust middle, hips lower half` is a panel grid spelled out in tags.

`solo focus` helps and does not fix the cause. On the 15 frames it held on some and not others; the contradiction was the cause and cutting it was the fix.

## The camera answers to the gag

The camera is part of the character's staging, so it is fixed across a set, with an exception for the take whose punchline sits below the waist. A skirt lift, a panty flash, a garter or a thigh gap cannot exist under a camera that looks down at her from above, and the frame will either hide the gag behind the skirt or break the perspective to show it. Give that one take its own camera (`from front, eye level` with a `cowboy shot`) and say why in the scene, so the next pass does not "fix" it back.

## Character design sheets

The tested prompt:

```
safe, character design sheet, front view, side view, back view, expression sheet, multiple views of the same character, 1girl, grey hair, blue eyes, white dress, simple background
```

The frame delivered three full-body views on white, front, three-quarter and back, with the same dress and blue trim in all three, and no expression page. The character stayed consistent across the views. The layout is a reference sheet, so `simple background` is correct here; it keeps the views readable.

For expressions, a second frame with `expression sheet, multiple expressions, same character` is the next step, or put the expressions in one 4koma. Treat `expression sheet` as a request the model may drop when three body views already fill the canvas.

## 4koma and comic panels

The tested 4koma prompt:

```
safe, 4koma, comic, four panels, 1girl, solo, grey hair, blue eyes, white dress. Panel 1: she stands in a park. Panel 2: she sits on a bench. Panel 3: she looks at the viewer. Panel 4: she smiles.
```

It produced a 2x2 grid of four panels, each with the stated action, the same character and the same park. The panel captions are the structure; `Panel 1:` and the rest are read as content, and the count `four panels` held.

The tested three-panel strip:

```
comic strip, three panels, 1girl, solo, grey hair, blue eyes, white dress. Panel 1: she opens a door. Panel 2: she sees a cat. Panel 3: she smiles.
```

It produced three vertical panels and a readable sequence: door, cat revealed, smile. A 4koma or strip is the one place where a deep nested structure is worth writing, because the panel is a real container the model was trained on. Keep the panel count in the tag and repeat it in the prose.

Character identity across panels is the weak point: describe the same identity packet once at the top and keep the panel sentences short, so the model has less room to invent a second outfit.
