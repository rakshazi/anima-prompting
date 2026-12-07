#!/usr/bin/env python3
"""Edit an existing frame with Anima: img2img, or masked inpaint when --mask is given."""
import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comfy
import render

DEFAULT_DENOISE = {"img2img": 0.6, "inpaint": 1.0}
SOURCE = "anima-edit-source.png"
MASK = "anima-edit-mask.png"


def build_edit_graph(prompt, image, mask=None, denoise=None, negative=None, steps=render.STEPS,
                     cfg=render.CFG, sampler=render.SAMPLER, scheduler=render.SCHEDULER,
                     unet=render.UNET, encoder=render.ENCODER, vae=render.VAE, loras=(),
                     prefix="anima-edit", grow_mask_by=6, seed=424242):
    """The img2img or inpaint graph as an API-format dict, ready for POST /prompt."""
    if denoise is None:
        denoise = 1.0 if mask else 0.6
    graph = {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": unet, "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": encoder, "type": render.CLIP_TYPE}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": vae}},
        "4": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["2", 0]}},
        "5": {"class_type": "CLIPTextEncode", "inputs": {"text": negative or "", "clip": ["2", 0]}},
        "6": {"class_type": "LoadImage", "inputs": {"image": image}},
    }
    model = ["1", 0]
    for index, (name, strength) in enumerate(render.lora_specs(loras)):
        node_id = str(20 + index)
        graph[node_id] = {"class_type": "LoraLoaderModelOnly",
                          "inputs": {"model": model, "lora_name": name, "strength_model": strength}}
        model = [node_id, 0]
    latent = ["9", 0]
    if mask:
        graph["7"] = {"class_type": "LoadImage", "inputs": {"image": mask}}
        graph["8"] = {"class_type": "ImageToMask", "inputs": {"image": ["7", 0], "channel": "red"}}
        graph["9"] = {"class_type": "VAEEncode",
                      "inputs": {"pixels": ["6", 0], "vae": ["3", 0]}}
        # VAEEncodeForInpaint fills the hole but does not keep the sampler inside it, so at
        # denoise 1.0 the whole frame gets redrawn. The noise mask is what limits the pass.
        graph["13"] = {"class_type": "SetLatentNoiseMask",
                       "inputs": {"samples": latent, "mask": ["8", 0]}}
        latent = ["13", 0]
    else:
        graph["9"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["6", 0], "vae": ["3", 0]}}
    graph["10"] = {"class_type": "KSampler",
                   "inputs": {"seed": seed, "steps": steps, "cfg": cfg, "sampler_name": sampler,
                              "scheduler": scheduler, "denoise": denoise, "model": model,
                              "positive": ["4", 0], "negative": ["5", 0], "latent_image": latent}}
    graph["11"] = {"class_type": "VAEDecode", "inputs": {"samples": ["10", 0], "vae": ["3", 0]}}
    graph["12"] = {"class_type": "SaveImage",
                   "inputs": {"filename_prefix": prefix, "images": ["11", 0]}}
    return graph


def assets():
    """The two shipped edit graphs, built from the same function the CLI uses."""
    common = {"prompt": render.SMOKE, "image": SOURCE, "steps": render.STEPS, "cfg": render.CFG}
    return {
        "anima-turbo-img2img.json": build_edit_graph(denoise=0.6, **common),
        "anima-turbo-inpaint.json": build_edit_graph(mask=MASK, denoise=1.0, **common),
    }


def image_size(path):
    try:
        from PIL import Image
        with Image.open(path) as image:
            return image.size
    except Exception as error:  # Pillow raises different types per format
        comfy.fail(f"cannot read {path} as an image ({error}). Fix: pass a png, webp or jpg")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Edit an existing frame with Anima: img2img, or masked inpaint with --mask.",
        epilog=__doc__)
    parser.add_argument("--image", help="the source frame")
    parser.add_argument("--mask", help="white area to repaint, black to keep; switches to inpaint")
    parser.add_argument("--mode", choices=("img2img", "inpaint"), help="default: inpaint when --mask is given")
    parser.add_argument("--prompt", help="what the frame should become")
    parser.add_argument("--prompt-file", help="a file holding the prompt")
    parser.add_argument("--negative", help="the card negative; inert at CFG 1")
    parser.add_argument("--denoise", type=float, help="0.6 img2img, 1.0 inpaint; higher changes more")
    parser.add_argument("--grow-mask-by", type=int, default=6, help="expand the mask, in pixels")
    parser.add_argument("--seed", type=int, default=424242)
    parser.add_argument("--preset", default="turbo", help="turbo, base or aesthetic")
    parser.add_argument("--steps", type=int, help="default from the preset")
    parser.add_argument("--cfg", type=float, help="default from the preset")
    parser.add_argument("--sampler", default=render.SAMPLER)
    parser.add_argument("--scheduler", default=render.SCHEDULER)
    parser.add_argument("--unet", help="override the preset's diffusion file")
    parser.add_argument("--encoder", default=render.ENCODER)
    parser.add_argument("--vae", default=render.VAE)
    parser.add_argument("--lora", action="append", default=[], help="NAME:STRENGTH, repeatable")
    parser.add_argument("--prefix", default="anima-edit")
    parser.add_argument("--out-dir", default="renders")
    parser.add_argument("--base", help=f"ComfyUI URL, default {comfy.DEFAULT_BASE} or $COMFY_URL")
    parser.add_argument("--timeout", type=int, default=1800)
    parser.add_argument("--no-webp", action="store_true", help="keep the png only")
    parser.add_argument("--max-edge", type=int, default=0, help="downscale the webp if the long edge exceeds this")
    parser.add_argument("--quality", type=int, default=80)
    parser.add_argument("--dry-run", action="store_true", help="print the graph and stop, no server needed")
    parser.add_argument("--save-graph", metavar="PATH", help="write the graph JSON before queueing")
    parser.add_argument("--no-wait", action="store_true", help="queue and print the prompt id, then stop")
    parser.add_argument("--write-assets", metavar="DIR", help="regenerate the shipped edit graphs into DIR")
    return parser.parse_args()


def main():
    args = parse_args()
    try:
        if args.write_assets:
            directory = Path(args.write_assets)
            directory.mkdir(parents=True, exist_ok=True)
            for name, graph in assets().items():
                (directory / name).write_text(json.dumps(graph, indent=1) + "\n")
                print(f"{directory / name}")
            return 0
        if not args.image:
            comfy.fail("no image. Fix: pass --image frame.png")
        if args.prompt_file:
            try:
                prompt = Path(args.prompt_file).read_text().strip()
            except OSError as error:
                comfy.fail(f"cannot read {args.prompt_file} ({error}). Fix: check the path")
        else:
            prompt = args.prompt or ""
        if not prompt:
            comfy.fail("no prompt. Fix: pass --prompt or --prompt-file")
        mode = args.mode or ("inpaint" if args.mask else "img2img")
        if mode == "inpaint" and not args.mask:
            comfy.fail("inpaint without a mask. Fix: pass --mask mask.png, or --mode img2img")
        if mode == "img2img" and args.mask:
            comfy.fail("--mask with --mode img2img. Fix: drop --mode, or pass --mode inpaint")
        denoise = DEFAULT_DENOISE[mode] if args.denoise is None else args.denoise
        if not 0.0 < denoise <= 1.0:
            comfy.fail(f"--denoise {denoise}. Fix: a value above 0 and at most 1")
        width, height = image_size(args.image)
        comfy.parse_size(f"{width}x{height}")
        if args.mask:
            mask_width, mask_height = image_size(args.mask)
            if (mask_width, mask_height) != (width, height):
                comfy.fail(f"mask is {mask_width}x{mask_height}, image is {width}x{height}. "
                           "Fix: a mask the same pixel size as the frame")
        unet, steps, cfg = render.preset_settings(args.preset, args.steps, args.cfg, args.unet)
        base = comfy.base_url(args.base)
        image_name = Path(args.image).name
        mask_name = Path(args.mask).name if args.mask else None
        if not args.dry_run:
            image_name = comfy.upload(base, args.image)
            if args.mask:
                mask_name = comfy.upload(base, args.mask)
        graph = build_edit_graph(
            prompt=prompt, image=image_name, mask=mask_name, denoise=denoise, negative=args.negative,
            steps=steps, cfg=cfg, sampler=args.sampler, scheduler=args.scheduler, unet=unet,
            encoder=args.encoder, vae=args.vae, loras=args.lora, prefix=args.prefix,
            grow_mask_by=args.grow_mask_by, seed=args.seed)
        if args.save_graph:
            Path(args.save_graph).write_text(json.dumps(graph, indent=2) + "\n")
            print(args.save_graph)
        if args.dry_run:
            print(json.dumps(graph, indent=1))
            return 0
        print(f"ok {base}: {comfy.describe(comfy.check(base))}")
        queued_at = time.time()
        prompt_id = comfy.queue(base, graph)
        if args.no_wait:
            print(json.dumps({"prompt_id": prompt_id, "mode": mode, "denoise": denoise}))
            return 0
        outputs = comfy.wait(base, prompt_id, timeout=args.timeout)
        wall = time.time() - queued_at
        entry = comfy.http("GET", f"{base}/history/{prompt_id}", timeout=30).get(prompt_id) or {}
        gen = render.node_times(entry)
        files = comfy.download(base, outputs, args.out_dir)
        written = [str(path if args.no_webp else comfy.shrink(path, args.quality, args.max_edge))
                   for path in files]
        record = {"name": args.prefix, "prompt_id": prompt_id, "files": written,
                  "size": f"{width}x{height}", "seed": args.seed, "steps": steps, "cfg": cfg,
                  "sampler": args.sampler, "scheduler": args.scheduler, "loras": args.lora,
                  "mode": mode, "denoise": denoise, "grow_mask_by": args.grow_mask_by if args.mask else 0,
                  "wall_s": round(wall, 2), "gen_s": round(gen if gen is not None else wall, 2)}
        print(json.dumps(record), flush=True)
        print(f"done 1 {mode} frame(s)")
        return 0
    except comfy.Fail as error:
        print(f"fail: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
