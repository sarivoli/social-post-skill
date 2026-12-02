"""Tests for the social-post skill scripts.

Run from the repo root:  python3 -m unittest discover -s tests -v

They never touch your real config or library: every test points
SOCIAL_POST_CONFIG at a temporary brand.json with a temporary library.
Rendering tests are skipped when Chrome/Chromium is not installed.
"""
import json
import re
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / "skill"
SCRIPTS = SKILL / "scripts"
EXAMPLES = REPO / "examples"
HAS_CHROME = any(shutil.which(n) for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome"))


def run(script, *args, env=None):
    return subprocess.run([sys.executable, str(SCRIPTS / script), *map(str, args)],
                          capture_output=True, text=True, env=env, timeout=240)


class TempHome(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="sp-test-"))
        cfg = json.loads((SKILL / "assets" / "brand.example.json").read_text())
        cfg["library"] = str(self.tmp / "library")
        self.cfg = self.tmp / "brand.json"
        self.cfg.write_text(json.dumps(cfg))
        self.env = dict(os.environ, SOCIAL_POST_CONFIG=str(self.cfg))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)


class CheckPost(TempHome):
    def test_good_post_passes(self):
        r = run("check_post.py", EXAMPLES / "posts-good.json", env=self.env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("OK", r.stdout)

    def test_bad_post_catches_every_tell(self):
        r = run("check_post.py", EXAMPLES / "posts-bad.json", env=self.env)
        self.assertEqual(r.returncode, 1)
        for tell in ("emoji", "dash", "seamless", "contrast reveal", "negation list",
                     "colon reveal", "engagement bait", "broetry"):
            self.assertIn(tell, r.stdout, f"checker missed: {tell}\n{r.stdout}")

    def test_x_length_limit(self):
        p = self.tmp / "long.json"
        p.write_text(json.dumps({"twitter": {"thread": ["word " * 70]}}))
        r = run("check_post.py", p, env=self.env)
        self.assertIn("max 280", r.stdout)


class CheckPostChapters(TempHome):
    def test_youtube_chapters_are_not_broetry(self):
        p = self.tmp / "yt.json"
        desc = ("A short tour of one tool, from install to the first draft.\n\nChapters\n00:00 Intro\n00:12 Posters\n"
                "00:23 Drafts\n01:05 Install\n\nhttps://example.com\n\n#a #b #c")
        p.write_text(json.dumps({"youtube": {"title": "A tour of one tool", "description": desc, "tags": ["a"], "categoryId": "28"}}))
        r = run("check_post.py", p, env=self.env)
        self.assertNotIn("broetry", r.stdout)


class Library(TempHome):
    def test_init_scan_pick_rotates(self):
        self.assertEqual(run("library.py", "init", env=self.env).returncode, 0)
        chars = self.tmp / "library" / "characters"
        for f in ("dev-male-smile-happy-friendly.png", "dev-male-thinking-curious-question.png"):
            shutil.copy(SKILL / "assets" / "characters" / f, chars / f)
        run("library.py", "scan", env=self.env)
        r = run("library.py", "pick", "--kind", "character", env=self.env)
        self.assertNotEqual(r.returncode, 0, "unlicensed characters must never be picked")
        for f in chars.glob("*.png"):
            run("library.py", "meta", f"characters/{f.name}", "license=test", env=self.env)
        first = run("library.py", "pick", "--kind", "character", "--tags", "thinking", env=self.env).stdout.strip()
        self.assertTrue(first.endswith("thinking-curious-question.png"), first)
        run("library.py", "use", f"characters/{Path(first).name}", "--post", "t", env=self.env)
        second = run("library.py", "pick", "--kind", "character", env=self.env).stdout.strip()
        self.assertNotEqual(first, second, "pick should rotate to the least recently used asset")

    def test_starter_characters_are_cutouts(self):
        from PIL import Image
        poses = sorted((SKILL / "assets" / "characters").glob("*.png"))
        self.assertEqual(len(poses), 18)
        for p in poses:
            with Image.open(p) as im:
                self.assertEqual(im.mode, "RGBA", p.name)
                self.assertGreater(im.height, 800, p.name)
                self.assertLess(im.getpixel((0, 0))[3], 10, f"{p.name}: top-left corner should be transparent")


@unittest.skipUnless(HAS_CHROME, "Chrome/Chromium not installed")
class Render(TempHome):
    def test_all_formats_for_every_example(self):
        from PIL import Image
        for name in ("side", "behind", "window"):
            out = self.tmp / name
            out.mkdir()
            r = run("render_card.py", EXAMPLES / f"{name}.json", "--all", "--outdir", out, env=self.env)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            for f, size in (("thumbnail.png", (1280, 720)), ("social.png", (1080, 1080)), ("status.png", (1080, 1920))):
                with Image.open(out / f) as im:
                    self.assertEqual(im.size, size, f"{name}/{f}")
            self.assertTrue((out / "thumbnail.jpg").exists())
            self.assertLess((out / "thumbnail.jpg").stat().st_size, 2_000_000, "YouTube thumbnails must be under 2 MB")

    def test_carousel_pdf(self):
        r = run("render_card.py", EXAMPLES / "carousel.json", "--carousel", "--outdir", self.tmp, env=self.env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        pdf = (self.tmp / "carousel.pdf").read_bytes()
        self.assertEqual(len(re.findall(rb"/Type\s*/Page(?!s)", pdf)), 3)
        slides = sorted(self.tmp.glob("slide-*.png"))
        self.assertEqual(len(slides), 3)
        from PIL import Image
        with Image.open(slides[0]) as im:
            self.assertEqual(im.size, (1080, 1080), "LinkedIn carousel slides are 1:1")

    def test_thumbnail_has_rounded_frame(self):
        from PIL import Image
        r = run("render_card.py", EXAMPLES / "side.json", "--format", "thumbnail", "--outdir", self.tmp, env=self.env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        with Image.open(self.tmp / "thumbnail.png") as im:
            im = im.convert("RGB")
            self.assertEqual(im.size, (1280, 720))
            frame = (0x11, 0x11, 0x11)
            for xy in ((0, 0), (1279, 719), (640, 5), (5, 360), (30, 30), (1249, 689)):
                self.assertTrue(all(abs(a - b) < 12 for a, b in zip(im.getpixel(xy), frame)), f"{xy} should be frame, not artwork")
            self.assertFalse(all(abs(a - b) < 12 for a, b in zip(im.getpixel((640, 40)), frame)), "artwork starts inside the border")

    def test_thumbnail_frame_can_be_turned_off(self):
        from PIL import Image
        spec = json.loads((EXAMPLES / "side.json").read_text())
        spec["frame"] = False
        p = self.tmp / "card.json"
        p.write_text(json.dumps(spec).replace("../skill", str(SKILL)))
        r = run("render_card.py", p, "--format", "thumbnail", "--outdir", self.tmp, env=self.env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        with Image.open(self.tmp / "thumbnail.png") as im:
            self.assertNotEqual(im.convert("RGB").getpixel((0, 0)), (0x11, 0x11, 0x11))

    def test_thumbnail_style_options_for_the_picker(self):
        r = run("render_card.py", EXAMPLES / "side.json", "--thumbnail-options", "--outdir", self.tmp, env=self.env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        made = {p.stem for p in (self.tmp / "thumbnail-options").glob("*.jpg")}
        self.assertEqual(made, {"side", "left", "behind", "center", "window"}, "number needs a number key; side.json has none")
        self.assertTrue((self.tmp / "thumbnail-options.png").exists())
        self.assertIn("skipped number", r.stderr)

    def test_thumbnail_style_is_applied_and_validated(self):
        out = self.tmp / "behind"
        r = run("render_card.py", EXAMPLES / "side.json", "--format", "thumbnail", "--thumbnail-style", "behind",
                "--outdir", out, env=self.env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn('class="bigword"', (out / "thumbnail.html").read_text())
        r = run("render_card.py", EXAMPLES / "side.json", "--all", "--thumbnail-style", "nope", "--outdir", self.tmp, env=self.env)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("unknown thumbnail style", r.stdout + r.stderr)


class ThumbnailStyles(unittest.TestCase):
    def test_every_style_is_documented(self):
        r = run("render_card.py", "--list-thumbnail-styles")
        styles = json.loads(r.stdout)
        self.assertEqual(set(styles), {"side", "left", "behind", "center", "window", "number"})
        doc = (SKILL / "references" / "card-design.md").read_text()
        for name, info in styles.items():
            self.assertIn(f"| `{name}` |", doc, f"{name} missing from the card-design.md thumbnail table")
            self.assertTrue(info["label"] and info["about"])

    def test_skill_asks_for_the_thumbnail_style(self):
        text = (SKILL / "SKILL.md").read_text()
        self.assertIn("--thumbnail-options", text)
        self.assertIn("AskUserQuestion", text)
        self.assertIn("1:1", text)


def has_module(name):
    import importlib.util
    return importlib.util.find_spec(name) is not None


@unittest.skipUnless(HAS_CHROME and has_module("playwright"), "Chrome or Python Playwright not installed")
class Animate(TempHome):
    def test_still_frames_both_sizes(self):
        from PIL import Image
        for size, dims in (("16:9", (1920, 1080)), ("9:16", (1080, 1920))):
            out = self.tmp / f"still-{size.replace(':', 'x')}.png"
            r = run("animate.py", EXAMPLES / "animation.json", "--still", "4", "--size", size, "--out", out, env=self.env)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            with Image.open(out) as im:
                self.assertEqual(im.size, dims)
                colours = im.convert("RGB").resize((64, 64)).getcolors(4096) or []
                self.assertGreater(len(colours), 50, "frame looks blank")

    @unittest.skipUnless(shutil.which("ffmpeg") and has_module("numpy"), "ffmpeg or numpy missing")
    def test_video_has_audio_and_length(self):
        out = self.tmp / "clip.mp4"
        r = run("animate.py", EXAMPLES / "animation.json", "--fps", "8", "--out", out, env=self.env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type:format=duration",
                                "-of", "default=nw=1", str(out)], capture_output=True, text=True).stdout
        self.assertIn("codec_type=video", probe)
        self.assertIn("codec_type=audio", probe)
        dur = float(re.search(r"duration=([\d.]+)", probe).group(1))
        self.assertAlmostEqual(dur, 5.5, delta=0.4)

    @unittest.skipUnless(shutil.which("ffmpeg") and has_module("numpy"), "ffmpeg or numpy missing")
    def test_voiceover_music_watermark_and_icons(self):
        for name, src in (("vo.mp3", "sine=f=300:d=3.4"), ("music.mp3", "sine=f=220:d=2")):
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", src, str(self.tmp / name)], check=True)
        spec = json.loads((EXAMPLES / "animation.json").read_text())
        spec["scenes"][0]["vo"] = "vo.mp3"
        spec["scenes"][0]["chips"] = ["{x} threads", "{linkedin} posts"]
        spec["scenes"][1]["icons"] = ["youtube"]
        spec["music_file"] = "music.mp3"
        spec["watermark"] = {"src": str(SKILL / "assets" / "icons" / "x.svg"), "opacity": 0.25}
        sp = self.tmp / "vo.json"
        sp.write_text(json.dumps(spec))
        out = self.tmp / "vo.mp4"
        r = run("animate.py", sp, "--fps", "6", "--out", out, env=self.env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(out)],
                               capture_output=True, text=True).stdout
        self.assertGreater(float(probe), 6.5, "scene 1 should stretch to fit the 3.4 s voice-over")
        r = run("animate.py", sp, "--still", "1.5", "--out", self.tmp / "f.png", "--html", env=self.env)
        page = (self.tmp / "f.html").read_text()
        self.assertIn('class="wm"', page)
        self.assertIn("opacity:0.25", page)
        self.assertEqual(page.count('class="ico"'), 2)
        self.assertIn('class="bigico"', page)

    def test_unknown_character_fails_clearly(self):
        bad = self.tmp / "bad.json"
        bad.write_text(json.dumps({"scenes": [{"chars": [{"who": "nobody", "pose": "smile"}]}]}))
        r = run("animate.py", bad, "--still", "1", "--out", self.tmp / "x.png", env=self.env)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("character not found", r.stdout + r.stderr)


class SkillReferences(unittest.TestCase):
    def test_every_reference_named_in_skill_md_exists(self):
        text = (SKILL / "SKILL.md").read_text()
        for name in set(re.findall(r"references/([\w-]+\.md)", text)):
            self.assertTrue((SKILL / "references" / name).exists(), name)


class Doctor(TempHome):
    def test_doctor_reports_every_prerequisite(self):
        r = run("doctor.py", env=self.env)
        for item in ("pillow", "numpy", "playwright", "Chrome", "ffmpeg", "character library"):
            self.assertIn(item, r.stdout)


class NoPersonalData(unittest.TestCase):
    def test_repo_has_no_personal_config(self):
        self.assertFalse((SKILL / "assets" / "brand.json").exists(), "personal brand.json must not be in the repo")
        example = json.loads((SKILL / "assets" / "brand.example.json").read_text())
        self.assertIsNone(example["wix"]["site_id"])
        self.assertIsNone(example["logo"])


if __name__ == "__main__":
    unittest.main()
