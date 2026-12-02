# Anima LoRAs

Only Anima LoRAs belong here. An SDXL, Illustrious, Pony or Flux LoRA has different weight keys and a different base model, and it will not load into this graph. Check a file's header before you install it: an Anima LoRA carries `diffusion_model.*` keys with `.lora_A` and `.lora_B` pairs, and the Sakura Pastel probe file had 897 of them and no text-encoder tensors at all.

Put the file in `ComfyUI/models/loras/`, then confirm the loader lists it. The download recipe is in `references/comfyui-install.md`.

## Wiring

One `LoraLoaderModelOnly` per file, chained model to model, with the last node feeding the `KSampler`:

```
UNETLoader -> LoraLoaderModelOnly (20) -> LoraLoaderModelOnly (21) -> KSampler.model
```

Each node takes `lora_name`, `strength_model` and `model`. There is no CLIP node in the chain. A `LoraLoader` clip node would fail on a file with no CLIP tensors, and an Anima LoRA's trigger word belongs in the prompt text anyway.

The prompt carries the trigger. Put it at the front of the prompt, before the quality block, when the LoRA's card names one. Pass the file with `--lora NAME:STRENGTH`, repeatable and chained in CLI order; the flag and a render command are in `references/rendering.md`.

## The measured band: Sakura Pastel v1

Style LoRA, `sakuraPastel_anima_v1.safetensors`, trigger `skrpastel`, same subject and seed 424242, 1024x1024, 10 steps, CFG 1.0.

| Frame | Strength | Trigger | Result |
|---|---|---|---|
| l1 | none | none | the baseline silver-haired girl in a white sundress |
| l2 | 0.6 | yes | pastel palette, lavender-tinted hair, pale blue dress, thin linework |
| l3 | 0.8 | yes | the same family, lavender hair, blue-violet eyes, loose dress, longer lashes |
| l4 | 1.0 | yes | stronger pink-lavender wash, dreamy light, very long hair; anatomy holds |
| l5 | 0.8 | no | the pastel palette still arrives; hair reads pink-lavender, the dress becomes a buttoned blouse |

The working band is 0.6 to 1.0, with 0.8 as the default. Anatomy and composition held at every strength. The style bleeds into the stated hair colour: `silver hair` came back lavender at 0.6 and pink-lavender at 0.8, so name the colour you want and expect a tint.

The trigger is a dial in this file. The style arrived without `skrpastel`; the word sharpened the lavender cast and loosened the dress. Test a new LoRA with the trigger on and off at the same seed before you decide it needs one.

## Style LoRAs and character LoRAs

A style LoRA changes palette, linework and finish, and it applies to every subject. A character LoRA injects one identity, and its trigger is usually the character name. The wiring is identical.

The style route is tested here. The character route is untested: no Anima character LoRA was installed on this box. The rules that follow from the architecture: use the character LoRA's own trigger, keep the prompt's identity packet short so the LoRA and the text do not fight, and A/B one strength step at a time.

## Stacking

Two LoRAs are the working ceiling. Chain them model-only, give each a strength that works alone, then reduce both by about 0.1 when they overlap in style. Three or more usually means the last one loses, and the frame carries the average of the palettes. Stacking is untested in this repo; the graph supports any count, and the judgment is a render-by-render call.

## The same-seed A/B rule

Every strength claim needs one prompt, one seed and one variable. Render the base, then the LoRA at 0.6, 0.8 and 1.0 on the same seed. A different seed hides the LoRA's effect inside the seed's variation, which is large on this model. The l1 to l5 set above is one such A/B.

## Failure table

| Symptom | Cause | Fix |
|---|---|---|
| No effect | file outside `models/loras`, strength too low, or a LoRA for another base | check the loader list, raise to 0.8, check the file's keys |
| File not listed | wrong folder or a stale loader list | move it into `models/loras`, refresh or restart, then check `/object_info/LoraLoaderModelOnly` |
| CLIP node error | a `LoraLoader` node on a model-only file | use `LoraLoaderModelOnly` and put the trigger in the prompt |
| Style bleed into anatomy | strength above 1.2, or a style LoRA fighting a character LoRA | lower the strength, drop the second LoRA |
| Colours override the prompt | the LoRA's palette is stronger than the colour tags | lower the strength, repeat the colour, or weight it |
| Trigger does nothing | the file has no real trigger, or the style is prompt-independent | A/B with and without the word; keep the word only if it moves the frame |
| Character drifts between frames | the LoRA is too weak for the pose or the seed | raise the strength in small steps, or fix the seed |
