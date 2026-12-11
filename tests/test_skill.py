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
                     "colon reveal", "engagement bait", "broetry", "you won't believe",
                     "hooks.thumbnail: 8 words", "unknown hook style 'hype'"):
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

    def test_contact_sheet_teaser_and_subtitles(self):
        sheet = self.tmp / "sheet.png"
        r = run("animate.py", EXAMPLES / "animation.json", "--contact-sheet", "--out", sheet, env=self.env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        from PIL import Image
        with Image.open(sheet) as im:
            self.assertGreater(im.width, 900)
        srt = self.tmp / "a.srt"
        r = run("animate.py", EXAMPLES / "animation.json", "--srt", srt, env=self.env)
        self.assertEqual(r.returncode, 0, r.stderr)
        text = srt.read_text()
        self.assertIn("00:00:00,450 --> ", text)
        self.assertNotIn("*", text)
        sys.path.insert(0, str(SCRIPTS))
        import animate
        spec = json.loads((EXAMPLES / "animation.json").read_text())
        self.assertEqual(len(animate.teaser_spec(spec)["scenes"]), 1)

    @unittest.skipUnless(shutil.which("ffmpeg") and has_module("numpy"), "ffmpeg or numpy missing")
    def test_every_size_in_one_run(self):
        out = self.tmp / "v.mp4"
        r = run("animate.py", EXAMPLES / "animation.json", "--fps", "6", "--sizes", "16:9,1:1", "--srt", "--teaser",
                "--out", out, env=self.env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        for tag, dims in (("16x9", "1920x1080"), ("1x1", "1080x1080")):
            f = self.tmp / f"v-{tag}.mp4"
            probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                    "-of", "json", str(f)], capture_output=True, text=True).stdout
            s = json.loads(probe)["streams"][0]
            self.assertEqual(f"{s['width']}x{s['height']}", dims)
            self.assertTrue((self.tmp / f"v-{tag}.srt").exists())

    def test_unknown_character_fails_clearly(self):
        bad = self.tmp / "bad.json"
        bad.write_text(json.dumps({"scenes": [{"chars": [{"who": "nobody", "pose": "smile"}]}]}))
        r = run("animate.py", bad, "--still", "1", "--out", self.tmp / "x.png", env=self.env)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("character not found", r.stdout + r.stderr)


class Showcase(TempHome):
    def build(self, ui, **extra):
        import animate
        spec = {"scenes": [{"dur": 3, "showcase": dict({"title": "Just ask.", "highlight": "ask.", "ui": ui}, **extra)}]}
        return animate.build_html(spec, REPO / "examples", 1920, 1080, {}), animate, spec

    def test_every_ui_type_renders_and_is_documented(self):
        import showcase
        img = str(SKILL / "assets" / "characters" / "maya-female-smile-happy-friendly.png")
        samples = {"prompt": {"text": "go"}, "terminal": {"commands": ["go"], "result": "OK"},
                   "choices": {"options": ["a", "b"]}, "table": {"rows": [["k", "v"]]}, "list": {"items": [["k", "v"]]},
                   "post": {"text": ["p"]}, "thread": {"items": ["t"]}, "image": {"src": img, "focus": [0, 0, 1, 1]},
                   "gallery": {"items": [{"src": img}]}, "phone": {"src": img, "caption": "*hi*"}}
        self.assertEqual(set(samples), set(showcase.UI_TYPES))
        doc = (SKILL / "references" / "screen-showcase.md").read_text()
        for kind, ui in samples.items():
            (page, total, events), _, _ = self.build(dict(ui, type=kind))
            self.assertIn('class="scene gs"', page, kind)
            self.assertEqual(total, 3)
            self.assertIn(f"`{kind}`", doc)
        for motion in showcase.MOTIONS:
            self.assertIn(f"`{motion}`", doc)

    def test_title_feeds_subtitles_and_text_is_escaped(self):
        (page, _, _), animate, spec = self.build({"type": "thread", "items": ["<script>x</script>"]})
        self.assertNotIn("<script>x</script>", page)
        self.assertEqual(animate.subtitles(spec)[0][2], "Just *ask.*")

    def test_comic_scenes_share_the_look_of_screen_scenes(self):
        import animate
        comic = {"dur": 2, "bg": "red", "caption": {"text": "Shipped it?", "hl": "it?"}, "chars": [{"who": "maya", "pose": "smile"}]}
        screen = {"dur": 2, "showcase": {"title": "Just ask.", "ui": {"type": "prompt", "text": "go"}}}
        page = animate.build_html({"scenes": [comic, screen]}, REPO / "examples", 1920, 1080, {})[0]
        body = page.split("<body", 1)[1].split("<script>", 1)[0]
        self.assertEqual(body.count('class="gbg"'), 2)      # the same backdrop on both
        self.assertEqual(body.count('class="ghead"'), 2)    # the same headline style on both
        self.assertNotIn('class="rays"', body)
        self.assertNotIn('class="cap"', body)
        for spec in ({"scenes": [comic]}, {"scenes": [comic, screen], "look": "comic"}):
            page = animate.build_html(spec, REPO / "examples", 1920, 1080, {})[0]
            self.assertIn('class="rays"', page)
        with self.assertRaises(SystemExit):
            animate.build_html({"scenes": [comic], "look": "neon"}, REPO / "examples", 1920, 1080, {})

    def test_bad_values_are_rejected(self):
        for ui, extra in (({"type": "nope"}, {}), ({"type": "prompt"}, {"theme": "neon"}), ({"type": "prompt"}, {"motion": "spin"})):
            with self.assertRaises(SystemExit):
                self.build(ui, **extra)


class Triggering(unittest.TestCase):
    def description(self):
        text = (SKILL / "SKILL.md").read_text()
        m = re.search(r"^description: (.+)$", text, re.M)
        return m.group(1)

    def test_description_lists_triggers_and_fits(self):
        d = self.description()
        self.assertLessEqual(len(d), 1024)
        for phrase in ("LinkedIn", "X/Twitter", "Instagram", "YouTube", "TikTok", "carousel", "thumbnail",
                       "Reel", "Short", "trailer", "explainer", "announce", "social image", "even when it is not named"):
            self.assertIn(phrase.lower(), d.lower(), phrase)

    def test_plugin_manifests_point_at_the_skill_and_hook(self):
        plugin = json.loads((REPO / ".claude-plugin" / "plugin.json").read_text())
        self.assertEqual(plugin["name"], "social-post")
        self.assertEqual(plugin["version"], (REPO / "VERSION").read_text().strip())
        for path in plugin["skills"]:
            self.assertTrue((REPO / path / "SKILL.md").exists(), path)
        market = json.loads((REPO / ".claude-plugin" / "marketplace.json").read_text())
        self.assertEqual(market["plugins"][0]["source"], "./")
        hooks = json.loads((REPO / "hooks" / "hooks.json").read_text())
        cmd = hooks["hooks"]["UserPromptSubmit"][0]["hooks"][0]["command"]
        script = cmd.split('"')[1].replace("${CLAUDE_PLUGIN_ROOT}", str(REPO))
        self.assertTrue(Path(script).exists(), script)


class PromptHook(unittest.TestCase):
    HOOK = SKILL / "hooks" / "social_post_hint.py"

    def ask(self, prompt):
        r = subprocess.run([sys.executable, str(self.HOOK)], input=json.dumps({"prompt": prompt}),
                           capture_output=True, text=True, timeout=20)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def test_social_requests_get_the_hint(self):
        for p in ("make a LinkedIn post about v2", "write a tweet about the release", "generate a reel for instagram",
                  "I need a YouTube thumbnail", "make a trailer for the launch", "post about our new feature",
                  "create a social media image for the meetup", "turn this into a carousel"):
            out = self.ask(p)
            self.assertTrue(out, p)
            data = json.loads(out)
            self.assertEqual(data["hookSpecificOutput"]["hookEventName"], "UserPromptSubmit")
            self.assertIn("social-post", data["hookSpecificOutput"]["additionalContext"])

    def test_other_requests_stay_silent(self):
        for p in ("fix the post request handler in api.py", "refactor the image loader", "run the tests", ""):
            self.assertEqual(self.ask(p), "", p)

    def test_bad_input_is_ignored(self):
        r = subprocess.run([sys.executable, str(self.HOOK)], input="not json", capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stdout), (0, ""))


class Installer(unittest.TestCase):
    def setUp(self):
        self.home = Path(tempfile.mkdtemp(prefix="sp-home-"))
        (self.home / ".claude").mkdir()
        self.md = self.home / ".claude" / "CLAUDE.md"
        self.md.write_text("# My rules\n\nKeep this line.\n")
        self.settings = self.home / ".claude" / "settings.json"
        self.settings.write_text(json.dumps({"model": "x", "hooks": {"UserPromptSubmit": [
            {"hooks": [{"type": "command", "command": "mine.sh"}]}]}}))
        self.env = dict(os.environ, HOME=str(self.home))
        self.env.pop("SOCIAL_POST_CONFIG", None)

    def tearDown(self):
        shutil.rmtree(self.home, ignore_errors=True)

    def install(self, *args):
        r = subprocess.run([sys.executable, str(REPO / "install.py"), *args], capture_output=True, text=True,
                           env=self.env, timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r.stdout

    def test_rule_and_hook_are_added_once_and_removed_cleanly(self):
        self.install("--hook")
        self.install("--hook")
        text = self.md.read_text()
        self.assertEqual(text.count("<!-- social-post:begin -->"), 1)
        self.assertIn("Keep this line.", text)
        self.assertIn("social-post", text)
        hooks = json.loads(self.settings.read_text())["hooks"]["UserPromptSubmit"]
        self.assertEqual(len(hooks), 2)
        self.assertEqual(json.loads(self.settings.read_text())["model"], "x")
        self.assertTrue(list((self.home / ".claude" / "skill-backups").glob("CLAUDE.md.bak-*")))
        self.assertTrue(list((self.home / ".claude" / "skill-backups").glob("settings.json.bak-*")))
        self.assertTrue((self.home / ".claude" / "skills" / "social-post" / "SKILL.md").exists())
        self.install("--uninstall")
        self.assertEqual(self.md.read_text(), "# My rules\n\nKeep this line.\n")
        hooks = json.loads(self.settings.read_text())["hooks"]["UserPromptSubmit"]
        self.assertEqual(hooks, [{"hooks": [{"type": "command", "command": "mine.sh"}]}])

    def test_help_installs_nothing(self):
        out = self.install("--help")
        self.assertIn("--hook", out)
        self.assertFalse((self.home / ".claude" / "skills").exists())
        r = subprocess.run([sys.executable, str(REPO / "install.py"), "--hooks"], capture_output=True, text=True, env=self.env)
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse((self.home / ".claude" / "skills").exists())

    def test_no_claude_md_flag_leaves_it_alone(self):
        self.install("--no-claude-md")
        self.assertNotIn("social-post", self.md.read_text())
        self.assertNotIn("social_post_hint", self.settings.read_text())


class Hooks(TempHome):
    def setUp(self):
        super().setUp()
        sys.path.insert(0, str(SCRIPTS))
        import titles
        self.titles = titles
        self.doc = (SKILL / "references" / "hooks.md").read_text()

    def test_every_style_and_slot_is_documented(self):
        for fid, f in self.titles.FAMILIES.items():
            self.assertIn(f"`{fid}`", self.doc, fid)
            self.assertIn(f["label"], self.doc, fid)
            for slot in f["slots"]:
                self.assertIn(slot, self.titles.SLOTS, f"{fid} names unknown slot {slot}")
        for slot in self.titles.SLOTS:
            self.assertIn(f"| `{slot}` |", self.doc, slot)
        self.assertGreaterEqual(len(self.titles.FAMILIES), 15)
        self.assertIn("Trend watch", self.doc)
        self.assertRegex(self.doc, r"Last reviewed: \d{4}-\d{2}")

    def test_board_marks_options_and_writes_markdown(self):
        board = self.tmp / "titles.json"
        board.write_text(json.dumps({
            "thumbnail": [{"text": "5 repos, 1 ticket", "family": "proof-first"},
                          {"text": "You won't believe how fast this new tool is", "family": "curiosity"}],
            "overlay": [{"text": "POV: forty Jira comments", "family": "pov"},
                        {"text": "Before: two days. After: one afternoon.", "family": "before-after"}]}))
        r = run("titles.py", board, env=self.env)
        self.assertEqual(r.returncode, 1, r.stdout)
        md = (self.tmp / "titles-board.md").read_text()
        self.assertIn("| 1 | 5 repos, 1 ticket | Proof first | OK |", md)
        self.assertIn("ERROR", md)
        self.assertIn("On-screen text", md)

    def test_board_needs_two_to_four_options(self):
        board = self.tmp / "titles.json"
        board.write_text(json.dumps({"poster": [{"text": "Ship it", "family": "pattern-break"}]}))
        r = run("titles.py", board, env=self.env)
        self.assertEqual(r.returncode, 1)
        self.assertIn("give 2-4", (self.tmp / "titles-board.md").read_text())

    def test_example_board_is_clean_and_picks_are_recorded(self):
        board = self.tmp / "titles.json"
        shutil.copy(EXAMPLES / "titles.json", board)
        self.assertEqual(run("titles.py", board, env=self.env).returncode, 0)
        posts = self.tmp / "posts.json"
        shutil.copy(EXAMPLES / "posts-good.json", posts)
        r = run("titles.py", board, "--pick", "poster=2", "thumbnail=3", "--into", posts, env=self.env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        hooks = json.loads(posts.read_text())["hooks"]
        self.assertEqual(hooks["poster"], {"text": "Five repos. One ticket.", "family": "proof-first"})
        self.assertEqual(hooks["thumbnail"]["family"], "pattern-break")
        r = run("titles.py", board, "--pick", "poster=9", "--into", posts, env=self.env)
        self.assertNotEqual(r.returncode, 0)

    def test_checker_warns_when_one_style_dominates(self):
        p = self.tmp / "p.json"
        p.write_text(json.dumps({"hooks": {s: {"text": "Five repos, one ticket", "family": "proof-first"}
                                           for s in ("poster", "carousel_cover", "overlay")}}))
        r = run("check_post.py", p, env=self.env)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("mix styles", r.stdout)

    def test_unknown_slot_is_an_error(self):
        p = self.tmp / "p.json"
        p.write_text(json.dumps({"hooks": {"banner": {"text": "Ship it", "family": "pattern-break"}}}))
        r = run("check_post.py", p, env=self.env)
        self.assertEqual(r.returncode, 1)
        self.assertIn("unknown title slot", r.stdout)


class Decisions(unittest.TestCase):
    def test_titles_board_card_is_documented_and_asked(self):
        doc = (SKILL / "references" / "decisions.md").read_text()
        skill = (SKILL / "SKILL.md").read_text()
        self.assertIn("| 1b | **Titles board** |", doc)
        self.assertIn("[card 1b]", skill)
        self.assertIn("references/hooks.md", skill)
        self.assertIn("titles.py", skill)

    POINTS = ("Brief", "Hook and copy", "Visuals", "Thumbnail style", "Video format", "Sizes", "Script",
              "Voice and music", "Video cut", "Drafts")

    def test_every_decision_point_is_documented_and_used(self):
        doc = (SKILL / "references" / "decisions.md").read_text()
        skill = (SKILL / "SKILL.md").read_text()
        self.assertIn("AskUserQuestion", doc)
        self.assertIn("(Recommended)", doc)
        for n, point in enumerate(self.POINTS):
            self.assertIn(f"| {n} | **{point}** |", doc, point)
            self.assertRegex(skill, rf"\[cards? (\d+ and )?{n}( and \d+)?\]", f"SKILL.md never asks card {n}")
        self.assertIn("references/decisions.md", skill)

    def test_intake_asks_every_question_before_the_brief(self):
        doc = (SKILL / "references" / "decisions.md").read_text()
        intake = doc[doc.index("## Intake"):doc.index("## The decision points")]
        for q in ("I1", "I2", "I3", "I4", "I5", "I6", "I7", "I8"):
            self.assertIn(f"| {q} |", intake)
        for style in ("Comic characters", "Real face", "Product / demo", "Bold typographic", "Geometric", "Illustration"):
            self.assertIn(style, intake)
        for length in ("15 s", "1 min", "2 min", "3 min", "4 min", "5 min"):
            self.assertIn(length, intake)
        self.assertIn("multi-select", intake)
        self.assertIn("brief.py", (SKILL / "SKILL.md").read_text())

    def test_no_card_offers_publishing(self):
        doc = (SKILL / "references" / "decisions.md").read_text()
        table = doc[doc.index("| # |"):doc.index("Rules that stay true")]
        self.assertNotRegex(table.lower(), r"\bpublish|schedule now|share now")


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg missing")
class VideoTools(TempHome):
    def make_clip(self, name="in.mp4", size="1920x1080", sec=4, audio=True):
        out = self.tmp / name
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"testsrc2=s={size}:d={sec}:r=30"]
        if audio:
            cmd += ["-f", "lavfi", "-i", f"sine=f=440:d={sec}", "-shortest"]
        subprocess.run(cmd + ["-pix_fmt", "yuv420p", str(out)], check=True)
        return out

    def info(self, path):
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration",
                            "-of", "json", str(path)], capture_output=True, text=True)
        d = json.loads(r.stdout)
        v = next(s for s in d["streams"] if s["codec_type"] == "video")
        return (v["width"], v["height"]), float(d["format"]["duration"]), any(s["codec_type"] == "audio" for s in d["streams"])

    def test_reframe_to_every_size_without_letterbox(self):
        clip = self.make_clip()
        r = run("video_tools.py", "reframe", clip, "--to", "9:16,1:1", "--out", self.tmp / "r.mp4", env=self.env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.info(self.tmp / "r-9x16.mp4")[0], (1080, 1920))
        self.assertEqual(self.info(self.tmp / "r-1x1.mp4")[0], (1080, 1080))
        r = run("video_tools.py", "reframe", clip, "--to", "9:16", "--mode", "fill", "--out", self.tmp / "f.mp4", env=self.env)
        self.assertEqual(r.returncode, 0, r.stderr)
        from PIL import Image
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1", "-i", str(self.tmp / "f.mp4"), "-frames:v", "1",
                        str(self.tmp / "f.png")], check=True)
        with Image.open(self.tmp / "f.png") as im:
            top = im.convert("L").crop((0, 0, 1080, 200)).getextrema()
        self.assertGreater(top[1] - top[0], 20, "fill mode must not leave a flat bar (letterbox)")

    def test_captions_from_srt_and_scene_list(self):
        clip = self.make_clip()
        srt = self.tmp / "c.srt"
        srt.write_text("1\n00:00:00,200 --> 00:00:02,000\nOne ticket touched *all of them* today and more words here\n\n"
                       "2\n00:00:02,000 --> 00:00:03,800\nOne commit flow.\n")
        r = run("video_tools.py", "captions", clip, "--cues", srt, "--accent", "red", "--out", self.tmp / "cap.mp4", env=self.env)
        self.assertEqual(r.returncode, 0, r.stderr)
        size, dur, audio = self.info(self.tmp / "cap.mp4")
        self.assertEqual(size, (1920, 1080))
        self.assertTrue(audio)
        self.assertIn("all of them today", (self.tmp / "cap.srt").read_text().replace("\n", " "))
        sys.path.insert(0, str(SCRIPTS))
        import video_tools
        ass = video_tools.build_ass(video_tools.parse_srt(srt.read_text()), 1080, 1920, "#FF3B30")
        self.assertIn("\\c&H00303BFF&", ass, "emphasised words take the accent colour")
        for line in [l for l in ass.splitlines() if l.startswith("Dialogue")]:
            words = line.split(",", 9)[9].split("\\N")
            self.assertLessEqual(len(words), 2)
        r = run("video_tools.py", "captions", clip, "--cues", EXAMPLES / "animation.json", "--out", self.tmp / "c2.mp4",
                env=self.env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("One ticket touched all of them.", (self.tmp / "c2.srt").read_text())

    def test_brand_adds_logo_and_end_card(self):
        clip = self.make_clip(size="1080x1920", sec=3)
        logo = SKILL / "assets" / "characters" / "dev-male-smile-happy-friendly.png"
        r = run("video_tools.py", "brand", clip, "--logo", logo, "--end-card", "example.com/tool", "--handle", "@me",
                "--out", self.tmp / "b.mp4", env=self.env)
        self.assertEqual(r.returncode, 0, r.stderr)
        size, dur, audio = self.info(self.tmp / "b.mp4")
        self.assertEqual(size, (1080, 1920))
        self.assertAlmostEqual(dur, 5.0, delta=0.3)
        self.assertTrue(audio)
        r = run("video_tools.py", "brand", clip, "--logo", SKILL / "assets" / "icons" / "x.svg", env=self.env)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("PNG", r.stdout + r.stderr)

    def test_cut_lengths_and_slideshow(self):
        clip = self.make_clip(sec=5)
        r = run("video_tools.py", "cut", clip, "--lengths", "2,4,60", "--out", self.tmp / "k.mp4", env=self.env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertAlmostEqual(self.info(self.tmp / "k-2s.mp4")[1], 2.0, delta=0.15)
        self.assertAlmostEqual(self.info(self.tmp / "k-4s.mp4")[1], 4.0, delta=0.15)
        self.assertFalse((self.tmp / "k-60s.mp4").exists())
        self.assertIn("skipped 60s", r.stderr)
        from PIL import Image
        imgs = []
        for i, c in enumerate(("red", "blue", "green")):
            f = self.tmp / f"s{i}.png"
            Image.new("RGB", (1080, 1080), c).save(f)
            imgs.append(f)
        r = run("video_tools.py", "slideshow", *imgs, "--size", "9:16", "--sec", "2", "--silent",
                "--out", self.tmp / "ss.mp4", env=self.env)
        self.assertEqual(r.returncode, 0, r.stderr)
        size, dur, _ = self.info(self.tmp / "ss.mp4")
        self.assertEqual(size, (1080, 1920))
        self.assertAlmostEqual(dur, 5.0, delta=0.2)


class Brief(unittest.TestCase):
    def brief(self, data, *args):
        tmp = Path(tempfile.mkdtemp(prefix="sp-brief-"))
        self.addCleanup(shutil.rmtree, tmp, True)
        f = tmp / "brief.json"
        f.write_text(json.dumps(data))
        r = run("brief.py", f, *args)
        return r, (tmp / "brief.md")

    def test_example_brief_lists_every_channel_and_cut(self):
        data = json.loads((EXAMPLES / "brief.json").read_text())
        r, md = self.brief(data)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        text = md.read_text()
        for name in ("X", "LinkedIn", "Instagram", "YouTube", "Blog (Wix)", "TikTok"):
            self.assertIn(f"| {name} |", text)
        self.assertIn("| YouTube | title, description, chapters, tags | thumbnail.jpg 16:9 (style on card 3) | 16:9, 2 min |", text)
        self.assertIn("9:16, 1 min", text, "short-form platforms get a cut of 60 s or less")
        self.assertIn("TTS voice-over", text)
        self.assertIn("Nothing is published", text)

    def test_bad_brief_is_rejected(self):
        r, _ = self.brief({"channels": ["myspace"], "poster_style": "oil painting",
                           "video": {"platforms": ["youtube"], "length": "7min"}}, "--check")
        self.assertEqual(r.returncode, 1)
        for bit in ("myspace", "poster_style", "video length"):
            self.assertIn(bit, r.stdout)

    def test_options_cover_the_intake(self):
        opts = json.loads(run("brief.py", "--options").stdout)
        self.assertEqual(len(opts["poster_style"]), 6)
        self.assertEqual(opts["video_length"], ["15s", "30s", "1min", "2min", "3min", "4min", "5min"])
        self.assertIn("whatsapp", opts["channels"])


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

    def _doctor(self):
        sys.path.insert(0, str(SCRIPTS))
        import doctor
        return doctor

    def test_fix_without_pip_says_how_to_get_it(self):
        kind, lines = self._doctor().pip_plan(["numpy"], has_pip=False, managed=True, venv=False,
                                              platform="linux", apt=True)
        self.assertEqual(kind, "tell")
        self.assertEqual(lines[0], "sudo apt install python3-pip")
        self.assertTrue(lines[1].endswith("doctor.py --fix"))
        kind, lines = self._doctor().pip_plan(["numpy"], has_pip=False, managed=False, venv=False, platform="darwin")
        self.assertIn("ensurepip", lines[0])

    def test_fix_on_externally_managed_python_installs_to_user(self):
        kind, argv = self._doctor().pip_plan(["numpy", "playwright"], has_pip=True, managed=True, venv=False)
        self.assertEqual(kind, "run")
        self.assertEqual(argv[1:], ["-m", "pip", "install", "--user", "--break-system-packages", "numpy", "playwright"])

    def test_fix_in_venv_installs_plainly(self):
        kind, argv = self._doctor().pip_plan(["numpy"], has_pip=True, managed=False, venv=True)
        self.assertEqual(argv[1:], ["-m", "pip", "install", "numpy"])


class NoPersonalData(unittest.TestCase):
    def test_repo_has_no_personal_config(self):
        self.assertFalse((SKILL / "assets" / "brand.json").exists(), "personal brand.json must not be in the repo")
        example = json.loads((SKILL / "assets" / "brand.example.json").read_text())
        self.assertIsNone(example["wix"]["site_id"])
        self.assertIsNone(example["logo"])


if __name__ == "__main__":
    unittest.main()
