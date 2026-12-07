# Frame sets: many frames of one character who must not move

A frame set is a batch of images played in sequence: a blink after an idle, a mouth opening while text streams, an expression swapped for a beat. The constraint is not "same character", it is "identical frame except the feature that changed". A set that looks right frame by frame can still flicker, because a jump of 2% in face scale reads as a twitch when it plays 60 times a second.

Measured on a 254 frame set for a terminal mascot: 161 base frames, 93 derived frames, all from one seed and one prompt family.

## A derive is the same frame with one band repainted

Build the base frames first, as full renders. Then make every variant from its base: mask the region that changes, repaint only that, composite it back. Everything outside the mask stays byte identical, which is what stops the flicker.

Two techniques, and the choice is not taste:

| The change | Mode | Denoise | Why |
|---|---|---|---|
| a blink, a closed eye, a wink, a peek | masked inpaint, band over the eyes | 0.72 | a closed eye is a small stylized shape, and the frame must not move at all |
| a gaze: to the viewer, away, left, right | masked inpaint, same eye band | 0.60 | only the pupil moves, so the band needs less freedom than a blink |
| a mouth opening, talking, a tongue | plain img2img | 0.50 to 0.55 | inside a band the model invents a mouth bigger than the band, which lands as a black shape over the chin |
| a whole expression: gritted teeth, angry brows, a pout, a sweat drop | plain img2img | 0.55 | it moves eyes, brows and mouth together, so any band narrow enough to be safe cuts through one of them |

Measured failures behind those rows:

- A blink at denoise 1.0 inside an eye band grew the mouth past the chin and lost the jaw line. The mask does not make 1.0 safe, it only decides where the invention happens.
- A gaze at 0.72 came back with both irises smeared, because a pupil move is too weak a cue to regenerate from noise. The same band at 0.60 kept the eyes crisp.
- A wide open mouth inside a mouth band came back as a black blob covering the lower face at 1.0, and as a smear at 0.7. Plain img2img at 0.55 drew a mouth that fits the face.

## The band must be wider than the feature and wider than the face tilt

Bands are fractions of a detected face box, so they assume the face is level and mostly frontal.

| Band | Fractions of the face box | Note |
|---|---|---|
| eyes | `x` 1% to 99%, `y` 18% to 60% | wide on purpose: a tilted or half turned face puts the eyes outside a tighter band, and a blink whose band misses the eyes returns with the eyes still open |
| mouth | `x` 20% to 80%, `y` 52% to 88% | a mouth mask that ends on the lower lip blends the new mouth into the old one |
| mouth, wide open | `x` 10% to 90%, `y` 46% to 96% | a tongue out needs the chin inside the band |
| whole face | `x` 2% to 98%, `y` 20% to 74% | eyes, brows, mouth and cheeks together |

## Re-framing a patch that never moved destroys the face

A masked inpaint is already in place. Running a face detector again on the changed frame returns a box up to 6% different, because the changed eyes or mouth move the detection, and scaling the patch onto that box is what smears lips, jaws and eyes.

Test before aligning anything: every pixel outside the mask is identical to the base, so the patch belongs to its frame and needs no transform. Only a *freshly rendered* patch, from a different seed or a re-render, is re-framed onto the base's face box.

```python
keep = np.asarray(mask.convert("L"), dtype=np.float32) < 24
diff = np.abs(np.asarray(base, np.float32) - np.asarray(patch, np.float32))
in_place = keep.any() and diff[keep].max() <= 2.0
```

## Check a derive by measuring

Two numbers per derive, both cheap:

| Measure | Correct | Broken |
|---|---|---|
| change outside the mask | 0 grey levels, or up to 8 from the composite's feather | above 8 means a leak, a moved band or a broken graph |
| change inside the mask | 20% to 90% of the band | near 0 is a dud whose prompt did nothing |

The share inside the band is the number nobody checks. A blink that returns with the eyes still open looks fine in a contact sheet and fails in the animation.

## A base frame problem multiplies

Every derive is cut from its base's frame, so a base defect does not stay local:

- A base drawn as a character sheet with three copies of her yields derives cut out of a sheet.
- A base whose background survives the cut as a lit screen leaves a slab of colour in every derived frame.
- A base whose face is tilted beyond the band's assumption yields a whole family of derives with the eyes still open.

Fix the base, then re-render its derives. A prompt change to a base scene invalidates every derive of that scene, and the counter that names the files will not tell you so: keep a ledger that records how each derive was made (`mode`, `denoise`, `band`) and clear the entries whose base changed.

## Versioned outputs

The renderer numbers every file from one global counter, so a re-render of one scene produces `stem_00007_` while its neighbour sits at `stem_00003_`. Assume one version per stem and the pipeline breaks:

- resolve a stem to its newest version by sort, so a stale path never wins
- delete superseded versions before measuring, so a face box measured on the old frame is not applied to the new one
- keep the stem as the ledger key, so the pipeline stays idempotent across re-renders

## A frame that is cut by its own edge

The model fills the canvas: across 161 bust frames it put her ear tips against the top edge, and the cut is baked into the artwork, so no composition can recover it. Framing tags do not help. Measured 0 px of headroom for `bust portrait`, `upper body`, `cowboy shot` and `full body`, at 1024 square, 1024x1280 and 1024x1536, and under `from above` and `from front`.

Two levers do work:

1. **Drop a camera that looks up.** `from above, looking up` put the head against the top edge on every scene tried; `from front, eye level` measured 41 px of headroom on the same scene, same seed, same prompt.
2. **Outpaint the top strip.** Extend the canvas upward by 13% to 20% of its height with the paper colour, mask the strip plus a 6 px ramp into the artwork, and run a masked inpaint whose prompt names only the top of the head (`the top of her head, white bob hair, white cat ears with pink inner fur, white background`) at denoise 0.8. The model finishes the ear tips and the join is invisible. This fixed 163 of 167 frames, and it is the only step that recovers ears that the render cut off.

Verify it by measuring the empty share above the artwork, and keep the strip at least 13%: a 13% strip at denoise 0.9 still left the hair touching the new edge on a third of the frames, while 18% to 20% at 0.78 cleared them.

## Reading at the output size

A frame that plays at 256 px cannot carry fine detail. Two levers, both measured:

- **Face target.** Compose the face to 45% of the frame height (460 px of a 1024 canvas) rather than 39% (400 px). At 256 that is a 115 px face against a 100 px one, and the eyes, the hair clip and the mouth all survive the downscale.
- **Detail budget.** Props and pattern at bust scale turn to mush at 256; a keyboard, a mug or a magnifier reads because it is a single large shape. Two or three props per frame, each touching her, survive the downscale; a screen, a room or a crowd does not.

Crop about the face and a tight bust comes out consistent: the same head position and size in every frame, which is what makes the set look drawn by one hand.

## The composition filler trap

Filling the empty floor under a subject by repeating the canvas's last row is not a crop: it stretches whatever sat on that row into vertical stripes. On this set it smeared a keyboard, a pair of knees and a towel, on 175 of 263 frames, and the smeared band is what a viewer notices first because it moves with the character.

If the window is shorter than the frame, the choices are to raise the scale until the artwork reaches the floor (bounded, about 8%), to place the window lower so the artwork ends at the floor, or to accept the frame's own edge. A silent row-repeat is none of the three.

## Frames and their props

A prop that floats free of the body is cut out as a second blob. That is a prop: on a 256 px frame a keyboard under her hands measured 10% to 13% of the figure's blob, while a real second view measured 36% to 63%. Compare blob areas against the largest one and the props stop looking like duplicates.
