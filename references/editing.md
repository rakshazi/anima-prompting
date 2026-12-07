# Editing an existing frame

Anima renders img2img and masked inpaint with stock ComfyUI nodes. Use img2img to restyle or recolour a frame while keeping its layout, and masked inpaint to repaint one region: a face, a hand, a sign, a piece of clothing. The edit graph swaps the empty latent for an encoded source image; everything else stays the text-to-image graph.

## What was tested

Two edits on the same 512x512 turbo frame, seed 424242, 10 steps, CFG 1.0, `er_sde` / `simple`, read by eye. The source was a silver-haired girl in a white dress, upper body, plain grey background.

| Run | Mode | Settings | Prompt change | Result |
|---|---|---|---|---|
| img2img | `VAEEncode` | denoise 0.6 | `black hair, red eyes, smiling` | hair turned black, eyes red, the same pose and dress; the neckline gained a ruffle |
| inpaint | face mask, grow 6 | denoise 1.0 | `closed eyes, blush, smile` | eyes closed, cheeks flushed, a smile; blue earrings and a necklace appeared near the mask |

The tests ran at 512x512 because that is the fast size. The graph is size-agnostic; a 1024 edit costs about the same as a 1024 render. Sizes above 512, denoise above 0.8, feathered masks and batch edits are untested; treat them as a one-frame experiment before a series.

## The graph

Twelve nodes. The mask branch is the only difference from a render.

| Node | Class | Inputs |
|---|---|---|
| 1 | `UNETLoader` | `anima-turbo-v1.2.safetensors`, `weight_dtype: default` |
| 2 | `CLIPLoader` | `qwen_3_06b_base.safetensors`, `type: stable_diffusion` |
| 3 | `VAELoader` | `qwen_image_vae.safetensors` |
| 4 | `CLIPTextEncode` | the positive prompt |
| 5 | `CLIPTextEncode` | the negative, empty at CFG 1 |
| 6 | `LoadImage` | the uploaded source frame |
| 7 | `LoadImage` | the uploaded mask, inpaint only |
| 8 | `ImageToMask` | `channel: red`, inpaint only |
| 9 | `VAEEncode` | pixels from 6, VAE from 3 |
| 13 | `SetLatentNoiseMask` | samples from 9, mask from 8; inpaint only, and this is what limits the pass |
| 10 | `KSampler` | `denoise` is the edit strength; model from 1 or the LoRA chain; latent from 9, or from 13 when inpaint |
| 11 | `VAEDecode` | samples from 10 |
| 12 | `SaveImage` | prefix and the decoded image |

The source image is uploaded with `POST /upload/image` and passed to `LoadImage` by the name the server returns. The mask takes the same route.

## Inpaint or img2img

The two modes fail differently, and the choice is not a matter of taste. A masked band fits a small stylized change on a frame that must not move; an expression that moves several features at once wants a whole-frame pass. The measured table, with the denoise for each case, is [the technique table](frame-sets.md#a-derive-is-the-same-frame-with-one-band-repainted) in the frame-set reference; read it before editing a face.

Three things that went wrong, measured on a set of 93 expression frames:

1. **A band narrower than the feature always smears.** A mouth mask that ends on the lower lip blends the new mouth into the old one. A wide open mouth with a tongue needs a band from the nose to the chin and nearly the full face width, and it still came back as a black blob at denoise 1.0.
2. **Denoise 1.0 inside a band invents the band from noise.** At 1.0 the mouth grew past the face and the chin lost its line. 0.7 keeps the source and still moves the shape. The mask does not make 1.0 safe, it only decides where the invention happens.
3. **Re-framing a patch that never moved is what destroyed the faces.** A face detector run again on the changed frame returns a box up to 6% different, and a masked inpaint is already in place, so scaling the patch onto that box smears the lips and the jaw. A patch belongs to its frame when every pixel outside the mask is identical, and that is the test to run before aligning anything.

## Wiring rules

1. **img2img keeps the layout; denoise sets the freedom.** At 0.6 the pose, dress and background held and the hair and eyes changed. At 0.35 expect a tint; at 0.8 expect a new frame. Move in 0.05 steps.
2. **Inpaint uses the mask, and the mask is an image.** White repaints, black keeps. `ImageToMask` reads the red channel, so a grayscale PNG works and an alpha channel is ignored. The mask must be the same pixel size as the frame.
3. **`grow_mask_by` 6 is the tested value.** It expands the repaint area by six pixels and hides the seam. 0 can leave a ring; 16 softens the join and eats more of the neighbourhood.
4. **Denoise 1.0 for inpaint, and the noise mask is what makes it safe.** `VAEEncodeForInpaint` only fills the hole: it does not keep the sampler inside the mask, so at denoise 1.0 the whole frame is redrawn and the result is a new picture with the mask's shape bleeding through. `SetLatentNoiseMask` between the encode and the sampler is the node that holds the untouched pixels. Measure it, do not trust the eye: an inpaint that changed 9% of a frame under a 5% mask is correct, one that changed 60% of it ignored the mask.
5. **The prompt describes the final frame, not only the change.** Keep the identity tags and name the anchors that must survive. `black hair, red eyes` beside the original `white dress` kept the dress; a prompt with only the new colours let the neckline drift.
6. **The same CFG rule holds.** At CFG 1 the negative branch is inert, so put corrections in the positive. Above CFG 1 the edit can burn the frame faster than a render because the source pixels are already detailed.
7. **The edit inherits the source size.** Both edges must be divisible by 16 and at least 256; the model card's 512 to 1536 range still applies. Resize before the upload when the frame is outside it.
8. **The seed still matters.** At denoise 0.6 the same seed and source reproduce the edit. For a character across several frames, keep the source, the prompt and the seed, and change one region at a time.

## Commands

```bash
python3 scripts/edit.py --image frame.png --prompt "masterpiece, best quality, score_7, safe, 1girl, black hair, red eyes, white dress" --denoise 0.6
python3 scripts/edit.py --image frame.png --mask mask.png --prompt "masterpiece, best quality, score_7, safe, 1girl, closed eyes, blush, smile" --grow-mask-by 6
python3 scripts/edit.py --image frame.png --prompt "1girl, black hair" --dry-run
python3 scripts/edit.py --write-assets assets
```

`--mask` switches to inpaint; `--mode img2img` refuses a mask instead of guessing. `--denoise` defaults to 0.6 for img2img and 1.0 for inpaint. `--grow-mask-by` defaults to 6. `--seed` defaults to 424242. `--prefix` and `--out-dir` work as in `render.py`. `--no-wait` queues and prints the id; `--save-graph` writes the graph before the queue.

The edit flags mirror `render.py`: `--preset`, `--steps`, `--cfg`, `--sampler`, `--scheduler`, `--unet`, `--encoder`, `--vae`, `--lora`, `--base`, `--timeout`, `--no-webp`, `--max-edge`, `--quality`. `--lora` takes `NAME:STRENGTH` and wires the model-only chain. The LoRA edit path is untested on this box.

A mask from a rectangle, exact:

```bash
python3 -c "from PIL import Image, ImageDraw; m=Image.new('L',(1024,1024),0); ImageDraw.Draw(m).rectangle((380,180,650,520),fill=255); m.save('mask.png')"
```

Draw the rectangle larger than the feature by 8 to 16 pixels, then let `grow_mask_by` do the rest. A feathered edge is untested; a hard edge at grow 6 held in the face test.

## Prompting an edit

- **Name the whole character.** The encoder sees the full prompt on every step, even inside a small mask. Identity tags, hair, dress and pose keep the frame coherent.
- **Put the change in plain nouns.** `black hair` and `closed eyes` are tags the model knows; "make the hair darker like the reference" is prose it can only approximate.
- **Name the anchors that must not move.** `same white dress`, `same pose`, `looking at viewer` reduce drift at 0.6.
- **For a local fix, describe the final state of the region.** Inpaint `closed eyes` rather than `remove the open eyes`; the positive names what should appear.
- **Expect small inventions at the mask edge.** The face test added earrings and a necklace around a mask that covered only the face. Name `no earrings, no necklace` in the positive, or include the ears in the mask when they must stay bare.
- **One change per pass.** Hair colour plus a new outfit at 0.6 can move the face; split it into two edits at 0.5.

## Failures

| Symptom | Cause | Fix |
|---|---|---|
| nothing changed | denoise below 0.35, or the prompt repeats the source | raise denoise in 0.05 steps, name the new state |
| the whole frame is new | denoise above 0.8 | lower to 0.5 to 0.65 |
| a visible ring at the mask | `grow_mask_by` 0, hard mask edge | grow 6 to 10 |
| the mask is ignored | wrong channel, alpha-only mask, size mismatch | save a grayscale or RGB PNG, red channel, same size |
| the old feature ghosts through | inpaint denoise below 1.0 | raise to 1.0 |
| new jewellery or props near the mask | the model fills context at the edge | name them absent, or widen the mask |
| upload fails with HTTP 400 | the server has no `/upload/image`, or the name is empty | check the endpoint, rename the file |
| image rejected before upload | an edge is not divisible by 16, or below 256 | resize to a legal size |
| the LoRA does nothing | it was wired to the CLIP branch, or the strength is low | `LoraLoaderModelOnly`, model branch, 0.6 to 1.0 |

## What this route does well

Recolouring hair or eyes, changing an expression, swapping a small garment, fixing a sign or a hand, and restyling a frame at 0.6 while keeping its composition. The medium part of a restyle is untested: a cold run at 0.6 on 2026-12-03 kept the layout and the identity and did not deliver the oil medium, so expect a texture shift and re-roll the medium tags rather than trusting one pass. It is weaker at large structural changes: a new pose, a second person, or a background rebuild belongs in a fresh render with the old frame as a prompt reference, because denoise high enough to move the body also moves the face.
