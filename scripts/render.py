#!/usr/bin/env python3
"""Build an Anima graph, queue it, wait, download the frame, and write a readable webp."""
import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comfy

UNET = "anima-turbo-v1.2.safetensors"
ENCODER = "qwen_3_06b_base.safetensors"
VAE = "qwen_image_vae.safetensors"
CLIP_TYPE = "stable_diffusion"
STEPS, CFG, SAMPLER, SCHEDULER = 10, 1.0, "er_sde", "simple"
DEFAULT_SIZE = "1024x1024"
PRESETS = {"turbo": ("anima-turbo-v1.2.safetensors", 10, 1.0),
           "base": ("anima-base-v1.0.safetensors", 30, 4.5),
           "aesthetic": ("anima-aesthetic-v1.1.safetensors", 30, 4.0)}
SCENE_KEYS = {"name", "prompt", "negative", "seed", "size", "steps", "cfg", "sampler",
              "scheduler", "loras", "out"}
SMOKE = ("masterpiece, best quality, score_7, safe, 1girl, solo, silver hair, blue eyes, "
         "white dress, standing, looking at viewer, simple background")


def lora_specs(values):
    """`NAME:STRENGTH` strings to (name, strength), refusing a non-numeric strength."""
    specs = []
    for value in values or []:
        name, _, strength = str(value).rpartition(":")
        if not name:
            name, strength = strength, "1.0"
        try:
            specs.append((name, float(strength)))
        except ValueError:
            comfy.fail(f"--lora wants NAME:STRENGTH, got {value!r}. Fix: --lora my-lora.safetensors:0.8")
    return specs


def preset_settings(preset, steps=None, cfg=None, unet=None):
    """The preset's model file and its steps/CFG; an explicit flag wins over both."""
    if preset not in PRESETS:
        comfy.fail(f"--preset {preset!r}. Fix: turbo, base or aesthetic")
    default_unet, default_steps, default_cfg = PRESETS[preset]
    return unet or default_unet, default_steps if steps is None else steps, default_cfg if cfg is None else cfg


def build_graph(prompt, width, height, seed, negative=None, steps=STEPS, cfg=CFG, sampler=SAMPLER,
                scheduler=SCHEDULER, unet=UNET, encoder=ENCODER, vae=VAE, loras=(), prefix="anima"):
    """The whole txt2img graph as an API-format dict, ready for POST /prompt."""
    graph = {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": unet, "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": encoder, "type": CLIP_TYPE}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": vae}},
        "4": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["2", 0]}},
    }
    model = ["1", 0]
    for index, (name, strength) in enumerate(lora_specs(loras)):
        node_id = str(20 + index)
        graph[node_id] = {"class_type": "LoraLoaderModelOnly",
                          "inputs": {"lora_name": name, "strength_model": strength, "model": model}}
        model = [node_id, 0]
    if negative:
        graph["5"] = {"class_type": "CLIPTextEncode", "inputs": {"text": negative, "clip": ["2", 0]}}
        if cfg <= 1.0:
            print("note: CFG 1.0 has no guidance term, so the negative branch is inert; this graph measures it",
                  file=sys.stderr)
    else:
        graph["5"] = {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["4", 0]}}
    graph["6"] = {"class_type": "EmptyLatentImage",
                  "inputs": {"width": width, "height": height, "batch_size": 1}}
    graph["7"] = {"class_type": "KSampler", "inputs": {
        "seed": seed, "steps": steps, "cfg": cfg, "sampler_name": sampler, "scheduler": scheduler,
        "denoise": 1.0, "model": model, "positive": ["4", 0], "negative": ["5", 0],
        "latent_image": ["6", 0]}}
    graph["8"] = {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["3", 0]}}
    graph["9"] = {"class_type": "SaveImage", "inputs": {"filename_prefix": prefix, "images": ["8", 0]}}
    return graph


def assets():
    """The graphs shipped in assets/, built from the same code so they cannot drift."""
    common = {"prompt": SMOKE, "width": 1024, "height": 1024, "seed": 424242,
              "steps": 10, "cfg": 1.0}
    return {
        "anima-turbo.txt2img.json": build_graph(**common, prefix="anima"),
        "anima-turbo-lora.txt2img.json": build_graph(
            **common, loras=["sakuraPastel_anima_v1.safetensors:0.8"], prefix="anima-lora"),
    }


def load_scenes(path):
    """A JSON list of scenes, refusing the schema mistakes that cost a batch."""
    try:
        raw = Path(path).read_text()
    except OSError as error:
        comfy.fail(f"cannot read {path} ({error}). Fix: pass a scenes file that exists")
    try:
        scenes = json.loads(raw)
    except ValueError as error:
        comfy.fail(f"{path} is not JSON ({error}). Fix: one JSON list of scene objects")
    if not isinstance(scenes, list) or not scenes:
        comfy.fail(f"{path} is not a non-empty JSON list of scenes. Fix: one object per render, see references/rendering.md, \"The scenes schema\"")
    for scene in scenes:
        if not isinstance(scene, dict):
            comfy.fail(f"{path}: every scene must be an object. Fix: wrap it in {{...}}")
        name = scene.get("name") or "<unnamed>"
        unknown = set(scene) - SCENE_KEYS
        if unknown:
            comfy.fail(f"{name}: unknown scene keys {sorted(unknown)}. Fix: check the schema in references/rendering.md")
        if not scene.get("name") or not scene.get("prompt"):
            comfy.fail(f"{name}: every scene needs a name and a prompt. Fix: add the missing key")
        if not isinstance(scene.get("seed"), int):
            comfy.fail(f"{name}: seed must be an integer. Fix: \"seed\": 424242")
    return scenes


def node_times(entry):
    """Execution seconds from the history status messages, when the server sent them."""
    stamps = {}
    for kind, data in (entry.get("status") or {}).get("messages") or []:
        if isinstance(data, dict) and "timestamp" in data:
            stamps.setdefault(kind, []).append(data["timestamp"])
    if stamps.get("execution_start") and stamps.get("execution_success"):
        return (stamps["execution_success"][-1] - stamps["execution_start"][0]) / 1000.0
    return None


def parse_render_args(parser):
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--prompt", help="the positive prompt")
    source.add_argument("--prompt-file", help="read the prompt from a file")
    parser.add_argument("--scenes", help="JSON list of scenes to render in one queue pass")
    parser.add_argument("--only", action="append", help="render just this scene name, repeatable")
    parser.add_argument("--seeds", help="comma-separated seeds with one --prompt, one scene per seed")
    parser.add_argument("--size", default=DEFAULT_SIZE)
    parser.add_argument("--seed", type=int, default=424242)
    parser.add_argument("--steps", type=int, help=f"default from --preset ({STEPS} for turbo)")
    parser.add_argument("--cfg", type=float, help=f"default from --preset ({CFG} for turbo)")
    parser.add_argument("--sampler", default=SAMPLER)
    parser.add_argument("--scheduler", default=SCHEDULER)
    parser.add_argument("--preset", default="turbo", choices=sorted(PRESETS),
                        help="model file plus its steps and CFG; turbo, base or aesthetic")
    parser.add_argument("--negative", help="Anima ignores this at CFG 1.0; it is live above 1.0")
    parser.add_argument("--lora", action="append", help="NAME:STRENGTH, repeatable, chained in order")
    parser.add_argument("--unet", help=f"default {UNET}, or the preset's file")
    parser.add_argument("--encoder", default=ENCODER)
    parser.add_argument("--vae", default=VAE)
    parser.add_argument("--prefix", default="anima")
    parser.add_argument("--out-dir", default="renders")
    parser.add_argument("--base", help=f"ComfyUI URL, default {comfy.DEFAULT_BASE} or $COMFY_URL")
    parser.add_argument("--timeout", type=int, default=1800)
    parser.add_argument("--no-webp", action="store_true",
                        help="keep png only, which costs 2-4 MB per read; --max-edge then does nothing")
    parser.add_argument("--max-edge", type=int, default=0, help="downscale the webp if the long edge exceeds this")
    parser.add_argument("--quality", type=int, default=80, help="webp quality")
    parser.add_argument("--dry-run", action="store_true", help="print the graph and stop, no server needed")
    parser.add_argument("--write-assets", metavar="DIR", help="regenerate the shipped graphs into DIR")
    parser.add_argument("--list-models", action="store_true", help="print installed UNETLoader names containing anima")
    return parser


def write_assets(directory):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    for name, graph in assets().items():
        (directory / name).write_text(json.dumps(graph, indent=1) + "\n")
        print(f"{directory / name}")


def scene_size(scene, default):
    """A scene's own size wins over `--size`."""
    return comfy.parse_size(scene["size"] if scene.get("size") else default)


def main():
    parser = parse_render_args(argparse.ArgumentParser(
        description="Render Anima on ComfyUI: one prompt, a seed sweep, or a whole scenes file.",
        epilog=__doc__))
    args = parser.parse_args()
    try:
        base = comfy.base_url(args.base)
        if args.list_models:
            info = comfy.http("GET", f"{base}/object_info/UNETLoader", timeout=60)
            names = info.get("UNETLoader", {}).get("input", {}).get("required", {}).get("unet_name", [[]])[0]
            for name in names:
                if "anima" in name.lower():
                    print(name)
            return 0
        if args.write_assets:
            write_assets(args.write_assets)
            return 0
        unet, steps, cfg = preset_settings(args.preset, args.steps, args.cfg, args.unet)
        if args.scenes and args.seeds:
            comfy.fail("--scenes and --seeds both make the list. Fix: keep one of them")
        if args.scenes:
            targets = load_scenes(args.scenes)
            if args.only:
                wanted = set(args.only)
                missing = sorted(wanted - {scene["name"] for scene in targets})
                if missing:
                    available = [scene["name"] for scene in load_scenes(args.scenes)]
                    comfy.fail(f"no scene named {missing}. Fix: available names are {available}")
                targets = [scene for scene in targets if scene["name"] in wanted]
        else:
            prompt = args.prompt
            if args.prompt_file:
                try:
                    prompt = Path(args.prompt_file).read_text().strip()
                except OSError as error:
                    comfy.fail(f"cannot read {args.prompt_file} ({error}). Fix: check the path")
            if not prompt:
                comfy.fail("no prompt. Fix: pass --prompt, --prompt-file or --scenes")
            targets = [{"name": args.prefix, "prompt": prompt, "seed": args.seed,
                        "out": args.prefix}]
            if args.seeds:
                try:
                    seeds = [int(value) for value in str(args.seeds).replace(" ", "").split(",") if value]
                except ValueError:
                    comfy.fail(f"--seeds wants comma-separated integers, got {args.seeds!r}. Fix: --seeds 424242,771,9001")
                if not seeds:
                    comfy.fail("--seeds is empty. Fix: --seeds 424242,771,9001")
                targets = [{"name": f"{args.prefix}-{seed}", "prompt": prompt, "seed": seed,
                            "out": f"{args.prefix}/seed{seed}"} for seed in seeds]
        for scene in targets:
            width, height = scene_size(scene, args.size)
            scene["width"], scene["height"] = width, height
            scene["_steps"] = scene.get("steps", steps)
            scene["_cfg"] = scene.get("cfg", cfg)
            scene["_sampler"] = scene.get("sampler", args.sampler)
            scene["_scheduler"] = scene.get("scheduler", args.scheduler)
            scene["_loras"] = scene.get("loras") or args.lora or []
            scene["_negative"] = scene.get("negative") or args.negative
            scene["_prefix"] = scene.get("out") or f"{args.prefix}/{scene['name']}"
        if not args.dry_run:
            print(f"ok {base}: {comfy.describe(comfy.check(base))}")
        queued, failure = [], None
        for scene in targets:
            graph = build_graph(
                prompt=scene["prompt"], width=scene["width"], height=scene["height"], seed=scene["seed"],
                negative=scene["_negative"], steps=scene["_steps"], cfg=scene["_cfg"],
                sampler=scene["_sampler"], scheduler=scene["_scheduler"], unet=unet,
                encoder=args.encoder, vae=args.vae, loras=scene["_loras"], prefix=scene["_prefix"])
            if args.dry_run:
                print(json.dumps(graph, indent=1))
                continue
            queued_at = time.time()
            try:
                prompt_id = comfy.queue(base, graph)
            except comfy.Fail as error:
                failure = f"{scene['name']}: {error}"
                break
            queued.append({"scene": scene, "prompt_id": prompt_id, "queued_at": queued_at})
            print(f"queued {scene['name']} {prompt_id}")
        if args.dry_run:
            return 0
        records = []
        for item in queued:
            scene = item["scene"]
            outputs = comfy.wait(base, item["prompt_id"], timeout=args.timeout)
            wall = time.time() - item["queued_at"]
            entry = comfy.http("GET", f"{base}/history/{item['prompt_id']}", timeout=30).get(item["prompt_id"]) or {}
            gen = node_times(entry)
            files = comfy.download(base, outputs, args.out_dir)
            written = []
            for path in files:
                shown = path if args.no_webp else comfy.shrink(path, args.quality, args.max_edge)
                written.append(str(shown))
            record = {"name": scene["name"], "prompt_id": item["prompt_id"], "files": written,
                      "size": f"{scene['width']}x{scene['height']}", "seed": scene["seed"],
                      "steps": scene["_steps"], "cfg": scene["_cfg"], "sampler": scene["_sampler"],
                      "scheduler": scene["_scheduler"], "loras": scene["_loras"]}
            records.append(record)
            print(json.dumps({**record, "wall_s": round(wall, 2),
                              "gen_s": round(gen if gen is not None else wall, 2)}), flush=True)
        if args.scenes and records:
            directory = Path(args.out_dir)
            directory.mkdir(parents=True, exist_ok=True)
            (directory / "manifest.json").write_text(json.dumps(records, indent=2) + "\n")
            print(f"{directory / 'manifest.json'}")
        if failure:
            print(f"fail: {failure}", file=sys.stderr)
            return 1
        print(f"done {len(records)} frame(s)")
        return 0
    except comfy.Fail as error:
        print(f"fail: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
