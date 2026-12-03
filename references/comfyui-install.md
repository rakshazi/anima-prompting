# Installing ComfyUI and the Anima files

Anima is natively supported by ComfyUI. The graph uses stock nodes, so a clean install is enough; no custom node pack is required.

## ComfyUI

Two routes work:

- **ComfyUI Desktop:** install from the official release for the platform, launch it once, and let it create its model folders. The folder map below is inside the app's data directory.
- **Manual install:** clone `https://github.com/comfyanonymous/ComfyUI`, create a virtual environment, install `requirements.txt`, and run `main.py`. On a machine with an AMD GPU, follow the ROCm notes in the ComfyUI README; on NVIDIA, the CUDA wheels are the default.

The server listens on `http://127.0.0.1:8188` by default. The scripts here read `$COMFY_URL` and otherwise use that address; `--base` overrides it for one command.

## Folder map

| Folder | Content |
|---|---|
| `ComfyUI/models/diffusion_models/` | the Anima diffusion file |
| `ComfyUI/models/text_encoders/` | `qwen_3_06b_base.safetensors` |
| `ComfyUI/models/vae/` | `qwen_image_vae.safetensors` |
| `ComfyUI/models/loras/` | Anima LoRAs |
| `ComfyUI/input/` | uploads (this skill uploads nothing) |
| `ComfyUI/output/` | rendered frames, and the folders a SaveImage prefix makes |

The text encoder and the VAE are shared with Qwen-Image work, so a machine that already renders Qwen-Image may already have the VAE.

## The three files

From `https://huggingface.co/circlestone-labs/Anima`, under `split_files/`:

| File | Size | Destination |
|---|---|---|
| `split_files/diffusion_models/anima-turbo-v1.2.safetensors` | 4.18 GB | `models/diffusion_models/` |
| `split_files/text_encoders/qwen_3_06b_base.safetensors` | 1.19 GB | `models/text_encoders/` |
| `split_files/vae/qwen_image_vae.safetensors` | 0.25 GB | `models/vae/` |

```bash
BASE=https://huggingface.co/circlestone-labs/Anima/resolve/main/split_files
curl -L --fail --max-time 1800 -o models/diffusion_models/anima-turbo-v1.2.safetensors \
  "$BASE/diffusion_models/anima-turbo-v1.2.safetensors"
curl -L --fail --max-time 1800 -o models/text_encoders/qwen_3_06b_base.safetensors \
  "$BASE/text_encoders/qwen_3_06b_base.safetensors"
curl -L --fail --max-time 1800 -o models/vae/qwen_image_vae.safetensors \
  "$BASE/vae/qwen_image_vae.safetensors"
```

The other presets are separate diffusion files, same folder, same wiring:

| File | Size | Preset |
|---|---|---|
| `anima-base-v1.0.safetensors` | 4.18 GB | base, 30 steps, CFG 4.5 |
| `anima-aesthetic-v1.1.safetensors` | 4.18 GB | aesthetic, 30 steps, CFG 4.0 |
| `anima-turbo-v1.2b.safetensors` | 4.18 GB | no preset, 8 steps, CFG 1.0, `euler` |

Download one of them only when you want that version. The encoder and VAE stay the same. The card also lists `anima-aesthetic-v1.0b`, a pure aesthetics finetune, and older turbo and preview builds; the file names in [Settings](references/rendering.md#settings) are the ones the presets expect.

## A LoRA from CivitAI

Set `CIVITAI_API_KEY` in the environment, then download with the Bearer token:

```bash
curl -L --fail --max-time 600 \
  -H "Authorization: Bearer $CIVITAI_API_KEY" \
  'https://civitai.com/api/download/models/3426917?fileId=3323437' \
  -o models/loras/sakuraPastel_anima_v1.safetensors
```

The version id and file id belong to the Sakura Pastel v1 file. To install a different LoRA, read the model's API record (`https://civitai.com/api/v1/models/<id>`) and take the first file of the newest version; the `downloadUrl` field carries the same route. Keep the `.safetensors` name the file ships with, since the loader shows that name.

CircleStone's official LoRAs are public CivitAI models. The strengths and uses are in [Official LoRAs](references/loras.md#official-loras).

| LoRA | CivitAI model | File | Size |
|---|---|---|---|
| Turbo v0.2 | 2560840 | `anima-turbo-lora-v0.2.safetensors` | 142 MB |
| Highres/Aesthetic Boost v1.0 | 2540444 | `anima-highres-aesthetic-boost.safetensors` | 132 MB |
| RL v0.1 | 2583128 | `anima-rl-v0.1.safetensors` | 142 MB |
| Greg Rutkowski Style v1.0 | 2536147 | `anima-greg-rutkowski-style.safetensors` | 132 MB |

A LoRA download needs an Anima-trained file. A CivitAI page that lists SDXL, Illustrious, Pony or Flux as the base model is the wrong file for this graph.

## Verify

1. Start ComfyUI and run the health check in [references/rendering.md](references/rendering.md).
2. `python3 scripts/render.py --list-models` prints every diffusion name containing `anima`. The turbo file must appear.
3. `GET /object_info/LoraLoaderModelOnly` lists the LoRA names; the new file must appear there. A new file usually appears without a restart, because the loader refreshes its list. If it does not, restart the server and check again.
4. Run the dry run, then one 512x512 frame. A correct first render is a single subject on a plain ground in a few seconds.

## Hardware

The weights total about 5.6 GB. An 8 GB GPU renders 1024x1024 comfortably; 1536 and 2048 frames want more headroom, and 2048x2048 is the heaviest case measured here at about 79 s for one frame. The model is small beside a 12B image model, so the encoder load is quick and swapping presets mid-session costs a few seconds.

Measured on an AMD GPU with ROCm, 10 steps: 2.9 s at 512x512, 12.7 s at 1024x1024, 27.3 s at 1152x1728, 33.9 s at 2048x1152. An NVIDIA card of similar class lands in the same range. The first frame after a start includes the model load, which adds a few seconds.

No custom node is required for text-to-image. The model card mentions a `beta57` scheduler from the RES4LYF pack for painterly texture; that pack is optional, and this skill does not depend on it.

## Licence

The Anima weights are under the CircleStone Labs Non-Commercial License, and the model is a derivative of NVIDIA Cosmos-Predict2-2B-Text2Image, so the NVIDIA Open Model License applies to that part. The weights and their derivatives are for non-commercial use. The restriction covers the model, and the generated images are usable commercially: selling images, paid commissions, and using renders as concept art or assets in a paid product are all allowed. Hosting the model behind a paid API, or embedding the weights in a monetized product, needs a separate licence. Read the model card's Licence section before a commercial deployment.
