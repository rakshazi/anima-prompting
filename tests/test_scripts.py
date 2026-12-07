#!/usr/bin/env python3
"""Offline checks for the anima-prompting scripts: graph wiring, size grid, scenes, tags.

Run from the skill root: python3 -m unittest discover -s tests
Nothing here touches the network, ComfyUI or a GPU.
"""
import contextlib
import io
import json
import sys
import tempfile
import unittest
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import check_prompt  # noqa: E402
import comfy  # noqa: E402
import contact_sheet  # noqa: E402
import edit  # noqa: E402  # noqa: E402
import render  # noqa: E402
import snapshot_schema  # noqa: E402
import taglookup  # noqa: E402
from PIL import Image  # noqa: E402


def nodes(graph, class_type):
    return [node_id for node_id, node in graph.items() if node["class_type"] == class_type]


def linked(graph, node_id, slot):
    """Follow one output link and return the node id it lands on."""
    target = graph[node_id]["inputs"][slot]
    if not isinstance(target, list):
        raise AssertionError(f"{node_id}.{slot} is not a link: {target!r}")
    return str(target[0])


class GraphTests(unittest.TestCase):
    def test_txt2img_wiring(self):
        graph = render.build_graph("a test prompt", 1024, 1024, 424242)
        self.assertEqual(nodes(graph, "UNETLoader"), ["1"])
        self.assertEqual(graph["1"]["inputs"]["weight_dtype"], "default")
        self.assertEqual(graph["2"]["class_type"], "CLIPLoader")
        self.assertEqual(graph["2"]["inputs"]["type"], "stable_diffusion")
        self.assertEqual(graph["2"]["inputs"]["clip_name"], render.ENCODER)
        self.assertEqual(graph["3"]["inputs"]["vae_name"], render.VAE)
        self.assertEqual(graph["4"]["inputs"]["text"], "a test prompt")
        self.assertEqual(linked(graph, "4", "clip"), "2")
        self.assertEqual(graph["5"]["class_type"], "ConditioningZeroOut")
        self.assertEqual(linked(graph, "5", "conditioning"), "4")
        self.assertEqual(linked(graph, "7", "positive"), "4")
        self.assertEqual(linked(graph, "7", "negative"), "5")
        self.assertEqual(linked(graph, "7", "latent_image"), "6")
        self.assertEqual(linked(graph, "7", "model"), "1")
        self.assertEqual(graph["7"]["inputs"]["cfg"], 1.0)
        self.assertEqual(graph["7"]["inputs"]["steps"], 10)
        self.assertEqual(graph["6"]["inputs"]["width"], 1024)
        self.assertEqual(graph["6"]["inputs"]["height"], 1024)
        self.assertEqual(linked(graph, "8", "samples"), "7")
        self.assertEqual(linked(graph, "8", "vae"), "3")
        self.assertEqual(linked(graph, "9", "images"), "8")
        self.assertEqual(graph["9"]["inputs"]["filename_prefix"], "anima")
        for node_id, node in graph.items():
            for name, value in node["inputs"].items():
                if isinstance(value, list) and len(value) == 2 and isinstance(value[0], str):
                    self.assertIn(value[0], graph, f"{node_id}.{name} links to a missing node {value[0]}")

    def test_no_shift_node(self):
        for graph in (render.build_graph("p", 512, 512, 1),
                      render.build_graph("p", 512, 512, 1, loras=["a.safetensors:0.8"])):
            self.assertEqual(nodes(graph, "ModelSamplingAuraFlow"), [])
            self.assertEqual(nodes(graph, "ModelSamplingSD3"), [])

    def test_negative_at_cfg_above_one(self):
        graph = render.build_graph("p", 512, 512, 1, negative="blurry, watermark", cfg=4.0)
        self.assertEqual(graph["5"]["class_type"], "CLIPTextEncode")
        self.assertEqual(graph["5"]["inputs"]["text"], "blurry, watermark")
        self.assertEqual(linked(graph, "5", "clip"), "2")

    def test_negative_at_cfg_one_is_encoded(self):
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            graph = render.build_graph("p", 512, 512, 1, negative="extra tail", cfg=1.0)
        self.assertEqual(graph["5"]["class_type"], "CLIPTextEncode")
        self.assertEqual(graph["5"]["inputs"]["text"], "extra tail")
        self.assertIn("CFG 1.0 has no guidance term, so the negative branch is inert; this graph measures it",
                      stderr.getvalue())
        with contextlib.redirect_stderr(io.StringIO()):
            empty = render.build_graph("p", 512, 512, 1, negative="", cfg=1.0)
        self.assertEqual(empty["5"]["class_type"], "ConditioningZeroOut")

    def test_lora_pair_is_model_only(self):
        graph = render.build_graph("p", 512, 512, 1,
                                   loras=["first.safetensors:0.6", "second.safetensors:1.2"])
        self.assertEqual(nodes(graph, "LoraLoaderModelOnly"), ["20", "21"])
        self.assertEqual(nodes(graph, "LoraLoader"), [])
        self.assertEqual(graph["20"]["inputs"]["lora_name"], "first.safetensors")
        self.assertEqual(graph["20"]["inputs"]["strength_model"], 0.6)
        self.assertEqual(linked(graph, "20", "model"), "1")
        self.assertEqual(graph["21"]["inputs"]["lora_name"], "second.safetensors")
        self.assertEqual(graph["21"]["inputs"]["strength_model"], 1.2)
        self.assertEqual(linked(graph, "21", "model"), "20")
        self.assertEqual(linked(graph, "7", "model"), "21")

    def test_lora_parse_refuses_empty_strength(self):
        with self.assertRaises(comfy.Fail) as caught:
            render.lora_specs(["foo:bar"])
        self.assertIn("--lora wants NAME:STRENGTH, got 'foo:bar'", str(caught.exception))
        with mock.patch.object(sys, "argv", ["render.py", "--dry-run", "--prompt", "p", "--lora", "foo:bar"]):
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                code = render.main()
        self.assertEqual(code, 2)
        self.assertIn("--lora wants NAME:STRENGTH, got 'foo:bar'", stderr.getvalue())

    def test_size_grid(self):
        self.assertEqual(comfy.parse_size("1024x1024"), (1024, 1024))
        self.assertEqual(comfy.parse_size("864x1536"), (864, 1536))
        with self.assertRaises(comfy.Fail) as caught:
            comfy.parse_size("1000x1000")
        self.assertIn("16", str(caught.exception))
        with self.assertRaises(comfy.Fail) as caught:
            comfy.parse_size("128x128")
        self.assertIn("256", str(caught.exception))
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            self.assertEqual(comfy.parse_size("2048x2048"), (2048, 2048))
        self.assertIn("outside the model card's 512-1536 range", stderr.getvalue())
        for ratio, pair in comfy.ANCHORS.items():
            self.assertEqual(comfy.parse_size(f"{pair[0]}x{pair[1]}"), pair, f"{ratio} anchor is not usable")

    def test_preset(self):
        self.assertEqual(render.preset_settings("turbo"),
                         ("anima-turbo-v1.2.safetensors", 10, 1.0))
        self.assertEqual(render.preset_settings("base"),
                         ("anima-base-v1.0.safetensors", 30, 4.5))
        self.assertEqual(render.preset_settings("aesthetic"),
                         ("anima-aesthetic-v1.1.safetensors", 30, 4.0))
        self.assertEqual(render.preset_settings("base", steps=4)[1], 4)
        self.assertEqual(render.preset_settings("turbo", cfg=2.0)[2], 2.0)
        self.assertEqual(render.preset_settings("turbo", unet="mine.safetensors")[0], "mine.safetensors")
        with self.assertRaises(comfy.Fail):
            render.preset_settings("pony")

    def test_single_prompt_prefix_is_not_doubled(self):
        out = io.StringIO()
        with mock.patch.object(sys, "argv", ["render.py", "--dry-run", "--prompt", "p",
                                             "--prefix", "verify/baseline"]), \
                contextlib.redirect_stdout(out):
            code = render.main()
        self.assertEqual(code, 0)
        graph = json.loads(out.getvalue())
        self.assertEqual(graph["9"]["inputs"]["filename_prefix"], "verify/baseline")

    def test_scenes_schema(self):
        with tempfile.TemporaryDirectory() as tmp:
            good = Path(tmp) / "scenes.json"
            good.write_text(json.dumps([
                {"name": "a", "prompt": "p", "seed": 1},
                {"name": "b", "prompt": "q", "seed": 2, "size": "512x512", "steps": 4,
                 "cfg": 2.0, "sampler": "euler", "scheduler": "normal", "loras": [], "out": "x/y"}]))
            self.assertEqual(len(render.load_scenes(good)), 2)
            cases = [
                ([{"name": "a", "prompt": "p", "seed": 1, "sead": 2}], "a"),
                ([{"name": "a", "seed": 1}], "a"),
                ([{"name": "a", "prompt": "p", "seed": "1"}], "a"),
                ({"name": "a"}, None),
            ]
            for bad, name in cases:
                path = Path(tmp) / "bad.json"
                path.write_text(json.dumps(bad))
                with self.assertRaises(comfy.Fail) as caught:
                    render.load_scenes(path)
                if name:
                    self.assertIn(name, str(caught.exception))


class EditGraphTests(unittest.TestCase):
    def test_img2img_graph_encodes_the_source(self):
        graph = edit.build_edit_graph("1girl, black hair", "frame.png")
        self.assertEqual(nodes(graph, "VAEEncode"), ["9"])
        self.assertNotIn("VAEEncodeForInpaint", nodes(graph, "VAEEncodeForInpaint"))
        self.assertNotIn("ImageToMask", nodes(graph, "ImageToMask"))
        self.assertEqual(graph["10"]["inputs"]["denoise"], 0.6)
        self.assertEqual(graph["10"]["inputs"]["latent_image"], ["9", 0])
        self.assertEqual(linked(graph, "12", "images"), "11")

    def test_inpaint_graph_reads_the_red_channel(self):
        graph = edit.build_edit_graph("1girl, closed eyes", "frame.png", mask="mask.png")
        self.assertEqual(graph["8"]["class_type"], "ImageToMask")
        self.assertEqual(graph["8"]["inputs"]["channel"], "red")
        self.assertEqual(graph["10"]["inputs"]["denoise"], 1.0)

    def test_inpaint_graph_limits_the_pass_to_the_mask(self):
        # without the noise mask the sampler redraws the whole frame at denoise 1.0
        graph = edit.build_edit_graph("1girl, closed eyes", "frame.png", mask="mask.png")
        self.assertEqual(graph["13"]["class_type"], "SetLatentNoiseMask")
        self.assertEqual(graph["13"]["inputs"]["mask"], ["8", 0])
        self.assertEqual(graph["13"]["inputs"]["samples"], ["9", 0])
        self.assertEqual(graph["10"]["inputs"]["latent_image"], ["13", 0])

    def test_edit_lora_uses_the_model_branch_only(self):
        graph = edit.build_edit_graph("1girl", "frame.png", loras=["style.safetensors:0.8"])
        self.assertEqual(nodes(graph, "LoraLoaderModelOnly"), ["20"])
        self.assertNotIn("LoraLoader", nodes(graph, "LoraLoader"))
        self.assertEqual(graph["10"]["inputs"]["model"], ["20", 0])
        self.assertEqual(graph["4"]["inputs"]["clip"], ["2", 0])

    def test_edit_assets_match_builder(self):
        shipped = {path.name: json.loads(path.read_text())
                   for path in (ROOT / "assets").glob("anima-turbo-*.json")}
        expected = edit.assets()
        for name, graph in expected.items():
            self.assertIn(name, shipped, f"{name} missing; rerun edit.py --write-assets assets")
            self.assertEqual(shipped[name], graph, f"{name} drifted from the code")


class EditCliTests(unittest.TestCase):
    def image(self, path, size, color=(0, 0, 0)):
        Image.new("RGB", size, color).save(path)

    def test_inpaint_without_a_mask_fails_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            argv = ["edit.py", "--image", str(Path(tmp) / "x.png"), "--mode", "inpaint", "--prompt", "p"]
            with mock.patch.object(sys, "argv", argv), contextlib.redirect_stderr(io.StringIO()) as err:
                code = edit.main()
        self.assertEqual(code, 2)
        self.assertIn("inpaint without a mask", err.getvalue())

    def test_mask_must_match_the_image_size(self):
        with tempfile.TemporaryDirectory() as tmp:
            frame = Path(tmp) / "frame.png"
            mask = Path(tmp) / "mask.png"
            self.image(frame, (512, 512))
            self.image(mask, (256, 256), (255, 255, 255))
            argv = ["edit.py", "--image", str(frame), "--mask", str(mask),
                    "--prompt", "p", "--dry-run"]
            with mock.patch.object(sys, "argv", argv), contextlib.redirect_stderr(io.StringIO()) as err:
                code = edit.main()
        self.assertEqual(code, 2)
        self.assertIn("same pixel size", err.getvalue())

    def test_denoise_must_be_above_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            frame = Path(tmp) / "frame.png"
            self.image(frame, (512, 512))
            argv = ["edit.py", "--image", str(frame), "--prompt", "p", "--denoise", "0", "--dry-run"]
            with mock.patch.object(sys, "argv", argv), contextlib.redirect_stderr(io.StringIO()) as err:
                code = edit.main()
        self.assertEqual(code, 2)
        self.assertIn("--denoise 0.0", err.getvalue())

    def test_dry_run_prints_the_img2img_graph(self):
        with tempfile.TemporaryDirectory() as tmp:
            frame = Path(tmp) / "frame.png"
            self.image(frame, (512, 512))
            argv = ["edit.py", "--image", str(frame), "--prompt", "1girl, black hair", "--dry-run"]
            with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(io.StringIO()) as out:
                code = edit.main()
        self.assertEqual(code, 0)
        self.assertIn("VAEEncode", out.getvalue())


class UploadTests(unittest.TestCase):
    def test_upload_posts_the_file_and_returns_the_name(self):
        captured = {}

        class FakeResponse:
            def read(self):
                return b'{"name": "frame.png", "subfolder": "", "type": "input"}'

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

        def fake(request, timeout=None):
            captured["request"] = request
            return FakeResponse()

        with tempfile.TemporaryDirectory() as tmp:
            frame = Path(tmp) / "frame.png"
            frame.write_bytes(b"not really a png")
            with mock.patch.object(urllib.request, "urlopen", fake):
                name = comfy.upload("http://example.invalid", frame)
        self.assertEqual(name, "frame.png")
        request = captured["request"]
        self.assertIn('name="image"', request.data.decode(errors="replace"))
        self.assertIn('filename="frame.png"', request.data.decode(errors="replace"))
        self.assertIn("multipart/form-data", request.headers["Content-type"])


class TagTests(unittest.TestCase):
    def test_taglookup_prompt_form(self):
        self.assertEqual(taglookup.prompt_form("long_hair"), "long hair")
        self.assertEqual(taglookup.prompt_form("amatsukaze_(kancolle)"), "amatsukaze \\(kancolle\\)")
        self.assertEqual(taglookup.prompt_form("›_‹"), "›_‹")
        self.assertEqual(taglookup.prompt_form("score_7"), "score_7")

    def test_taglookup_mocked(self):
        bodies = {
            "tags.json": [{"name": "long_hair", "post_count": 6465930, "category": 0}],
            "wiki_pages.json": [{"title": "long_hair", "body": "Hair \x1b[31mlonger\x1b[0m than shoulder-length.\r\n\r\n\r\nSee also."}],
            "tag_aliases.json": [
                {"antecedent_name": "very_long_hair", "consequent_name": "long_hair", "status": "deleted"},
                {"antecedent_name": "longhair", "consequent_name": "long_hair", "status": "active"},
            ],
        }

        class FakeResponse:
            def __init__(self, body):
                self.body = json.dumps(body).encode()

            def read(self):
                return self.body

            def close(self):
                pass

        def fake_urlopen(request, timeout=0):
            path = request.full_url.split("?")[0].rsplit("/", 1)[-1]
            return FakeResponse(bodies[path])

        out = io.StringIO()
        with mock.patch.object(urllib.request, "urlopen", fake_urlopen), \
                mock.patch.object(sys, "argv", ["taglookup.py", "long_hair"]), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = taglookup.main()
        text = out.getvalue()
        self.assertEqual(code, 0)
        self.assertIn("prompt: long hair", text)
        self.assertIn("posts: 6465930", text)
        self.assertIn("category: general", text)
        self.assertIn("longhair", text)
        self.assertNotIn("very_long_hair", text)
        self.assertIn("See also.", text)
        self.assertNotIn("\n\n\n", text)
        self.assertNotIn("\x1b", text)
        self.assertIn("untrusted data", text)

        def dead(request, timeout=0):
            raise urllib.error.URLError("boom")

        with mock.patch.object(urllib.request, "urlopen", dead), \
                mock.patch.object(sys, "argv", ["taglookup.py", "smile"]), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as stderr:
            code = taglookup.main()
        self.assertEqual(code, 1)
        self.assertIn("references/tags.md", stderr.getvalue())

    def test_spelling_verdict(self):
        self.assertIn("only spelling", taglookup.verdict(646303, None))
        self.assertIn("keep the Danbooru form", taglookup.verdict(646303, 0))
        self.assertIn("measured row in core.md", taglookup.verdict(0, 115030))
        self.assertIn("either spelling", taglookup.verdict(646303, 115030))

    def test_both_reports_the_gelbooru_count(self):
        class FakeResponse:
            def __init__(self, body):
                self.body = json.dumps(body).encode()

            def read(self):
                return self.body

            def close(self):
                pass

        def fake_urlopen(request, timeout=0):
            if "gelbooru" in request.full_url:
                return FakeResponse([{"value": "wink", "post_count": "115030", "type": "tag"}])
            return FakeResponse([{"name": "wink", "post_count": 0, "category": 0}])

        out = io.StringIO()
        with mock.patch.object(urllib.request, "urlopen", fake_urlopen), \
                mock.patch.object(taglookup, "SNAPSHOT", "/nonexistent/snapshot.json"), \
                mock.patch.object(sys, "argv", ["taglookup.py", "wink", "--both", "--no-wiki"]), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(taglookup.main(), 0)
        text = out.getvalue()
        self.assertIn("gelbooru: 115030 posts", text)
        self.assertIn("measured row in core.md", text)

    def test_audit_allow_accepts_a_deliberate_phrase(self):
        def fake_count(args, segment, cache):
            posts = 0 if segment == "adult" else 1074622
            return {"prompt": segment, "posts": posts, "missing": segment == "adult"}

        with mock.patch.object(taglookup, "count", fake_count), \
                mock.patch.object(sys, "argv", ["taglookup.py", "--audit", "adult, grey hair",
                                                "--allow", "adult"]), \
                contextlib.redirect_stdout(out := io.StringIO()):
            code = taglookup.main()
        self.assertEqual(code, 0)
        self.assertIn("(allowed)", out.getvalue())

    def test_bands(self):
        self.assertEqual(taglookup.band(0), "not a tag")
        self.assertEqual(taglookup.band(299), "weak")
        self.assertEqual(taglookup.band(300), "thin")
        self.assertEqual(taglookup.band(10000), "strong")

    def test_audit_segments_drops_counts_ratings_and_prose(self):
        text = ("masterpiece, best quality, score_7, year 2025, safe, 1girl, solo, grey hair, "
                "(blue eyes:1.2), @wlop, city street lights reflect on the wet pavement in the rain")
        self.assertEqual(taglookup.audit_segments(text), ["solo", "grey hair", "blue eyes"])

    def test_audit_reads_counts_and_fails_on_a_weak_tag(self):
        counts = {"grey_hair": 1074619, "silver_hair": 0}

        class FakeResponse:
            def __init__(self, body):
                self.body = json.dumps(body).encode()

            def read(self):
                return self.body

            def close(self):
                pass

        def fake_urlopen(request, timeout=0):
            query = urllib.parse.parse_qs(urllib.request.urlparse(request.full_url).query)
            name = query["search[name]"][0]
            if name in counts:
                return FakeResponse([{"name": name, "post_count": counts[name], "category": 0}])
            return FakeResponse([])

        with tempfile.TemporaryDirectory() as tmp:
            cache = str(Path(tmp) / "counts.json")
            out = io.StringIO()
            with mock.patch.object(taglookup, "CACHE", cache), \
                    mock.patch.object(taglookup, "SNAPSHOT", str(Path(tmp) / "no-snapshot.json")), \
                    mock.patch.object(urllib.request, "urlopen", fake_urlopen), \
                    mock.patch.object(sys, "argv", ["taglookup.py", "--audit",
                                                    "safe, 1girl, grey hair, silver hair",
                                                    "--delay", "0"]), \
                    contextlib.redirect_stdout(out):
                code = taglookup.main()
            text = out.getvalue()
            self.assertEqual(code, 1)
            self.assertIn("strong", text)
            self.assertIn("grey hair", text)
            self.assertIn("not a tag", text)
            self.assertIn("silver hair", text)
            self.assertTrue(Path(cache).exists())

            off = str(Path(tmp) / "no-snapshot.json")
            with mock.patch.object(taglookup, "CACHE", cache), \
                    mock.patch.object(taglookup, "SNAPSHOT", off), \
                    mock.patch.object(urllib.request, "urlopen",
                                      mock.Mock(side_effect=AssertionError("cache miss"))), \
                    mock.patch.object(sys, "argv", ["taglookup.py", "--audit", "grey hair"]), \
                    contextlib.redirect_stdout(io.StringIO()) as second:
                self.assertEqual(taglookup.main(), 0)
            self.assertIn("strong", second.getvalue())


class CheckPromptTests(unittest.TestCase):
    def run_check(self, prompt, argv=()):
        with mock.patch.object(sys, "argv", ["check_prompt.py", "--prompt", prompt, *argv]), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            code = check_prompt.main()
        return code, out.getvalue()

    def test_character_note_reads_the_shipped_list(self):
        code, out = self.run_check(
            "safe, 1girl, solo, hatsune miku, vocaloid, blonde hair, looking at viewer")
        self.assertEqual(code, 0)
        self.assertIn("beside the character `hatsune miku`", out)
        code, out = self.run_check(
            "safe, 1girl, solo, hatsune miku, vocaloid, blonde hair, short hair, looking at viewer")
        self.assertIn("`blonde hair`, `short hair`", out)
        code, out = self.run_check("safe, 1girl, solo, hatsune miku, vocaloid, looking at viewer")
        self.assertNotIn("beside the character", out)
        code, out = self.run_check("safe, 1girl, solo, grey hair, looking at viewer")
        self.assertNotIn("beside the character", out)

    def test_character_flag_covers_an_unlisted_name(self):
        code, out = self.run_check(
            "safe, 1girl, solo, my own oc, grey hair", ("--character", "my own oc"))
        self.assertIn("beside the character `my own oc`", out)

    def test_clean_prompt_passes(self):
        code, out = self.run_check(
            "masterpiece, best quality, score_7, safe, 1girl, solo, long hair, "
            "blue eyes, white dress, standing, simple background")
        self.assertEqual(code, 0)
        self.assertIn("0 error(s)", out)

    def test_underscore_is_named_with_the_fix(self):
        code, out = self.run_check("score_7, safe, 1girl, solo, long_hair")
        self.assertEqual(code, 1)
        self.assertIn("long hair", out)

    def test_missing_and_doubled_ratings(self):
        code, out = self.run_check("score_7, 1girl, solo, long hair")
        self.assertEqual(code, 1)
        self.assertIn("no rating", out)
        code, out = self.run_check("score_7, safe, nsfw, 1girl, solo, long hair")
        self.assertEqual(code, 1)
        self.assertIn("two ratings", out)

    def test_solo_with_a_crowd_count(self):
        code, out = self.run_check("score_7, safe, 2girls, solo, long hair")
        self.assertEqual(code, 1)
        self.assertIn("`solo` with 2girls", out)

    def test_background_note_is_optional_until_strict(self):
        prompt = "score_7, safe, 1girl, solo, long hair, city street, simple background"
        code, out = self.run_check(prompt)
        self.assertEqual(code, 0)
        self.assertIn("simple background", out)
        code, _ = self.run_check(prompt, ("--strict",))
        self.assertEqual(code, 1)

    def test_a_crop_beside_legwear_is_a_second_view(self):
        code, out = self.run_check(
            "score_7, safe, 1girl, solo, white hair, head and shoulders, bust portrait, "
            "black thighhighs, white background")
        self.assertEqual(code, 0)
        self.assertIn("outside the crop", out)

    def test_a_bubble_is_a_second_drawing(self):
        code, out = self.run_check(
            "score_7, safe, 1girl, solo, white hair, smile, thought bubble, white background")
        self.assertEqual(code, 0)
        self.assertIn("second character", out)

    def test_a_comic_may_have_panes(self):
        code, out = self.run_check(
            "score_7, safe, 1girl, solo, white hair, 4koma, comic, four panels, white background")
        self.assertEqual(code, 0)
        self.assertNotIn("second character", out)

    def test_escaped_names_weights_and_emotes_pass(self):
        code, out = self.run_check(
            r"score_7, safe, 1girl, solo, amatsukaze \(kancolle\), (long hair:1.4), ›_‹")
        self.assertEqual(code, 0)
        self.assertNotIn("parenthesis", out)

    def test_a_written_feature_beside_a_named_character_is_a_note(self):
        code, out = self.run_check(
            "masterpiece, best quality, safe, 1girl, solo, hatsune miku, vocaloid, standing, "
            "looking at viewer. Hatsune Miku from Vocaloid has short blonde hair and red eyes.")
        self.assertEqual(code, 0)
        self.assertIn("blonde hair", out)
        self.assertIn("overrides", out)
        self.assertNotIn("`hatsune miku` is a tag", out)

    def test_a_feature_in_the_tag_block_by_a_named_character_is_a_note(self):
        code, out = self.run_check(
            "score_7, safe, 1girl, solo, fern, sousou no frieren, purple hair, standing. "
            "Fern from Sousou no Frieren stands on a hill.")
        self.assertEqual(code, 0)
        self.assertIn("purple hair", out)

    def test_a_tag_repeated_in_the_prose_is_a_note(self):
        code, out = self.run_check(
            "score_7, safe, 2girls, cat, wooden table, standing. "
            "A cat sleeps on the table and the room is quiet.")
        self.assertEqual(code, 0)
        self.assertIn("`cat` is a tag", out)

    def test_bloat_nested_and_long_sentences_are_named(self):
        code, out = self.run_check(
            "score_7, safe, 2girls, while the girl on the left, who has short black hair and is wearing "
            "a white blouse, is sitting at a wooden table and holding a teacup with steam rising from it, "
            "and the girl on the right, who has long blonde hair in a ponytail, is standing behind the "
            "table looking at the viewer, award-winning composition, soft bokeh")
        self.assertEqual(code, 0)
        self.assertIn("nests a second relation", out)
        self.assertIn("over 40 words", out)
        self.assertIn("award-winning", out)
        self.assertIn("soft bokeh", out)

    def test_pure_prose_prompt_gets_no_duplicate_notes(self):
        code, out = self.run_check(
            "score_7, safe, 2girls, cafe interior. Mina sits at a wooden table on the left. "
            "Mina wears a white blouse and a black pleated skirt. Yuki stands on the right.")
        self.assertEqual(code, 0)
        self.assertNotIn("is a tag and appears in the prose", out)

    def test_scenes_reports_each_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "scenes.json"
            path.write_text(json.dumps([
                {"name": "good", "prompt": "score_7, safe, 1girl, solo, long hair, simple background"},
                {"name": "bad", "prompt": "score_7, 1girl, solo, long_hair"},
            ]))
            with mock.patch.object(sys, "argv", ["check_prompt.py", "--scenes", str(path)]), \
                    contextlib.redirect_stdout(io.StringIO()) as out:
                code = check_prompt.main()
        self.assertEqual(code, 1)
        self.assertIn("[bad]", out.getvalue())


class DownloadTests(unittest.TestCase):
    def test_download_contains_server_supplied_paths(self):
        class FakeResponse:
            def read(self, size=-1):
                return b"frame"

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

        with tempfile.TemporaryDirectory() as tmp:
            outputs = {"9": {"images": [{"filename": "../../escape.png",
                                          "subfolder": "../../outside", "type": "output"}]}}
            with mock.patch.object(urllib.request, "urlopen", lambda *a, **k: FakeResponse()):
                saved = comfy.download("http://example.invalid", outputs, tmp)
            self.assertEqual(len(saved), 1)
            root = Path(tmp).resolve()
            self.assertEqual(saved[0].resolve(), root / "outside" / "escape.png")
            self.assertTrue(saved[0].is_file())
            self.assertFalse((Path(tmp).parent / "escape.png").exists())


class CliInputTests(unittest.TestCase):
    def test_only_rejects_an_unknown_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            scenes = Path(tmp) / "scenes.json"
            scenes.write_text(json.dumps([{"name": "a", "prompt": "p", "seed": 1}]))
            argv = ["render.py", "--scenes", str(scenes), "--only", "a", "--only", "nope"]
            with mock.patch.object(sys, "argv", argv), \
                    contextlib.redirect_stderr(io.StringIO()) as stderr:
                code = render.main()
        self.assertEqual(code, 2)
        self.assertIn("no scene named ['nope']", stderr.getvalue())
        self.assertIn("available names", stderr.getvalue())

    def test_missing_scenes_file_is_one_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "missing.json"
            with mock.patch.object(sys, "argv", ["render.py", "--scenes", str(missing)]), \
                    contextlib.redirect_stderr(io.StringIO()) as stderr:
                code = render.main()
        self.assertEqual(code, 2)
        self.assertIn("cannot read", stderr.getvalue())
        self.assertIn("Fix:", stderr.getvalue())


class RenderLoopTests(unittest.TestCase):
    def test_scenes_loop_queues_every_scene_and_writes_a_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            scenes = Path(tmp) / "scenes.json"
            scenes.write_text(json.dumps([
                {"name": "a", "prompt": "score_7, safe, 1girl, solo, long hair", "seed": 1, "size": "512x512"},
                {"name": "b", "prompt": "score_7, safe, 1girl, solo, short hair", "seed": 2, "size": "512x512"},
            ]))
            out = Path(tmp) / "out"
            outputs = {"9": {"images": [{"filename": "frame.png", "subfolder": "", "type": "output"}]}}
            argv = ["render.py", "--scenes", str(scenes), "--out-dir", str(out)]
            with mock.patch.object(comfy, "check", return_value={"system": {}}), \
                    mock.patch.object(comfy, "describe", return_value="test"), \
                    mock.patch.object(comfy, "queue", side_effect=["id1", "id2"]), \
                    mock.patch.object(comfy, "wait", return_value=outputs), \
                    mock.patch.object(comfy, "http", return_value={}), \
                    mock.patch.object(comfy, "download", return_value=[out / "frame.png"]), \
                    mock.patch.object(comfy, "shrink", side_effect=lambda path, quality, max_edge: path), \
                    mock.patch.object(sys, "argv", argv), \
                    contextlib.redirect_stdout(io.StringIO()):
                code = render.main()
            self.assertEqual(code, 0)
            manifest = json.loads((out / "manifest.json").read_text())
        self.assertEqual([item["name"] for item in manifest], ["a", "b"])
        self.assertEqual([item["seed"] for item in manifest], [1, 2])
        self.assertEqual(manifest[0]["size"], "512x512")


class ContactSheetTests(unittest.TestCase):
    def test_contact_sheet(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            paths = []
            for index, color in enumerate(((200, 30, 30), (30, 30, 200))):
                path = folder / f"frame{index}.png"
                Image.new("RGB", (64, 64), color).save(path)
                paths.append(path)
            out = contact_sheet.sheet(paths, folder / "sheet.webp", cols=2, cell="64x64")
            with Image.open(out) as sheet:
                self.assertEqual(sheet.width, 128, "two columns of 64px cells")
                self.assertEqual(sheet.height, 64 + 26)


class AssetTests(unittest.TestCase):
    def test_assets_match_builder(self):
        shipped = sorted((ROOT / "assets").glob("anima-*.json"))
        self.assertTrue(shipped, "no graphs in assets/")
        expected = {
            "anima-turbo.txt2img.json": render.build_graph(
                render.SMOKE, 1024, 1024, 424242, steps=10, cfg=1.0, prefix="anima"),
            "anima-turbo-lora.txt2img.json": render.build_graph(
                render.SMOKE, 1024, 1024, 424242, steps=10, cfg=1.0, prefix="anima-lora",
                loras=["sakuraPastel_anima_v1.safetensors:0.8"]),
            **edit.assets(),
        }
        self.assertEqual({path.name for path in shipped}, set(expected),
                         "assets/ and scripts/ disagree about which graphs exist")
        for path in shipped:
            self.assertEqual(json.loads(path.read_text()), expected[path.name],
                             f"{path.name} drifted from the code; rerun render.py --write-assets assets")


class SchemaTests(unittest.TestCase):
    def test_fixture_covers_every_graph_class(self):
        fixture = json.loads((ROOT / "tests" / "fixtures" / "object_info.json").read_text())
        self.assertEqual(set(fixture), set(snapshot_schema.graph_classes()))
        for name, entry in fixture.items():
            self.assertIn("required", entry, name)
            self.assertIn("optional", entry, name)


class ExampleTests(unittest.TestCase):
    def test_example_scenes_load_and_pass_the_checker(self):
        scenes = render.load_scenes(ROOT / "examples" / "scenes.json")
        self.assertEqual([scene["name"] for scene in scenes], ["park-two", "city-street", "4koma"])
        for scene in scenes:
            errors, _ = check_prompt.check(scene["prompt"])
            self.assertEqual(errors, [], f"{scene['name']}: {errors}")

    def test_every_gallery_pair_has_two_frames(self):
        pairs = json.loads((ROOT / "examples" / "prompts.json").read_text())
        self.assertEqual(len(pairs), 6)
        names = [path.stem for path in (ROOT / "examples").glob("*.webp")]
        for pair in pairs:
            self.assertTrue(pair["generic"] and pair["skill"], pair.get("pair"))
        for number, name in enumerate(("two-girls", "artist", "4koma", "sheet", "background", "lora"), start=1):
            matches = [item for item in names if item.startswith(f"{number:02d}-")]
            self.assertEqual(len(matches), 2, f"pair {number} needs two webp frames, found {matches}")
            for item in matches:
                self.assertTrue((ROOT / "examples" / f"{item}.webp").is_file())


class EvalFileTests(unittest.TestCase):
    def test_eval_ids_and_trigger_classes(self):
        evals = json.loads((ROOT / "evals" / "evals.json").read_text())["evals"]
        self.assertEqual(len({case["id"] for case in evals}), len(evals))
        for case in evals:
            self.assertGreaterEqual(len(case["assertions"]), 4, case["prompt"][:40])
        queries = json.loads((ROOT / "evals" / "trigger-queries.json").read_text())
        self.assertTrue(any(item["should_trigger"] for item in queries))
        self.assertTrue(any(not item["should_trigger"] for item in queries))
        self.assertGreaterEqual(len(queries), 24)


if __name__ == "__main__":
    unittest.main(verbosity=2)
