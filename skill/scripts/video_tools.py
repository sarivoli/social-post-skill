#!/usr/bin/env python3
"""Finish social videos with ffmpeg: captions, reframes, branding, slideshows, cuts.

    python3 video_tools.py captions  in.mp4 --cues scenes.json --accent red --out captioned.mp4
    python3 video_tools.py captions  in.mp4 --cues lines.srt --out captioned.mp4
    python3 video_tools.py reframe   in.mp4 --to 9:16,1:1 --focus 0.6 --out clip.mp4    # clip-9x16.mp4, clip-1x1.mp4
    python3 video_tools.py brand     in.mp4 --end-card "example.com/tool" --handle @me --out branded.mp4
    python3 video_tools.py slideshow slide-01.png slide-02.png ... --size 9:16 --sec 3 --out carousel.mp4
    python3 video_tools.py cut       in.mp4 --lengths 15,30,60 --out cut.mp4             # cut-15s.mp4, cut-30s.mp4 ...

captions: burns 2-line captions (3-5 words a line) in Inter bold with a black
outline, the *emphasised* word in the accent colour, kept out of the platform
UI zones (bottom 20% and top 10% on 9:16), and writes the matching .srt next to
the output for YouTube. Cues come from an animate.py scene list (the same lines
as its bubbles / voice-over) or an .srt (from a transcription).

reframe: never letterboxes. `crop` (default) fills the new frame and keeps the
horizontal focus point (0 = left, 0.5 = centre, 1 = right); `fill` puts the whole
picture on a blurred, zoomed copy of itself for shots where a crop would lose
the subject (a wide terminal, two people at the edges).

brand: the creator logo (brand.logo from the config, or --logo) as a corner bug
the whole time, plus an optional end card (link + handle, held 2 s).

slideshow: carousel slides or posters with a slow push-in and crossfades over
the music bed (a --music file, else the generated bed, else silence).

cut: shorter versions from the start (or --start) with a fade out, for the
teaser / 15 s / 30 s / 60 s variants. Lengths longer than the clip are skipped.

Needs ffmpeg (with libass for captions). Spec and workflow: ../references/video-formats.md.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sp_config import load_config  # noqa: E402

SIZES = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080)}
COLORS = {"yellow": "#FFD23F", "red": "#FF3B30", "blue": "#2F6BFF", "teal": "#00B3A4",
          "pink": "#FF4FA3", "orange": "#FF8A1F", "ink": "#151515", "purple": "#7B4DFF", "green": "#22C55E"}
FPS = 30


def ff():
    p = shutil.which("ffmpeg")
    if not p:
        raise SystemExit("ffmpeg not found on PATH (python3 doctor.py says how to install it)")
    return p


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("ffmpeg failed:\n" + (r.stderr or r.stdout)[-1500:])
    return r


def probe(path):
    """(width, height, seconds, has_audio)"""
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration",
                        "-of", "json", str(path)], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"cannot read video: {path}")
    d = json.loads(r.stdout)
    v = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), None)
    if not v:
        raise SystemExit(f"no video stream in {path}")
    has_audio = any(s.get("codec_type") == "audio" for s in d["streams"])
    return v["width"], v["height"], float(d["format"]["duration"]), has_audio


def size_of(name):
    if name in SIZES:
        return SIZES[name]
    m = re.fullmatch(r"(\d+)x(\d+)", name)
    if not m:
        raise SystemExit(f"unknown size {name!r}: use 16:9, 9:16, 1:1 or WxH")
    return int(m.group(1)), int(m.group(2))


def suffixed(out, tag):
    out = Path(out)
    return out.with_name(f"{out.stem}-{tag}{out.suffix}")


def hexcolor(c):
    return COLORS.get(c, c) if c else COLORS["yellow"]


ENCODE = ["-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]


# ---------- captions ----------

def parse_srt(text):
    cues = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.strip().splitlines()
        tl = next((i for i, l in enumerate(lines) if "-->" in l), None)
        if tl is None:
            continue
        a, b = [t.strip().replace(",", ".") for t in lines[tl].split("-->")]
        sec = [sum(float(x) * m for x, m in zip(reversed(t.split(":")), (1, 60, 3600))) for t in (a, b)]
        cues.append((sec[0], sec[1], " ".join(lines[tl + 1:])))
    return cues


def load_cues(path):
    p = Path(path)
    if p.suffix.lower() == ".srt":
        return parse_srt(p.read_text())
    from animate import fit_voiceover, subtitles
    spec = json.loads(p.read_text())
    fit_voiceover(spec, p.parent)
    return subtitles(spec)


def chunk_cues(cues, per_line=4, lines=2):
    """Split long lines so at most `lines` x `per_line` words show at once; time shared by word count."""
    out = []
    size = per_line * lines
    for a, b, text in cues:
        words = text.split()
        if not words:
            continue
        groups = [words[i:i + size] for i in range(0, len(words), size)]
        if len(groups) > 1 and len(groups[-1]) < 3:  # no orphan of one or two words
            groups[-2] += groups.pop()
        t = a
        for g in groups:
            d = (b - a) * len(g) / len(words)
            out.append((t, t + d, g))
            t += d
    return out


def ass_time(s):
    cs = int(round(s * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def ass_color(hex_):
    h = hex_.lstrip("#")
    return f"&H00{h[4:6]}{h[2:4]}{h[0:2]}&".upper()


def build_ass(cues, W, H, accent="#FFD23F", per_line=4):
    fs = round(min(W, H) * (0.075 if H > W else 0.062))
    margin_v = round(H * (0.24 if H > W else 0.08))
    hl, white = ass_color(accent), "&H00FFFFFF&"
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter,{fs},{white},{white},&H00000000&,&H80000000&,-1,0,0,0,100,100,0,0,1,{max(4, fs // 12)},0,2,{round(W * 0.08)},{round(W * 0.08)},{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    for a, b, words in chunk_cues(cues, per_line):
        on, parts = False, []
        for w in words:
            starts, ends = w.startswith("*"), w.rstrip(".,!?:;").endswith("*")
            w = w.replace("*", "")
            if starts:
                on = True
            parts.append(("{\\c" + hl + "}" + w + "{\\c" + white + "}") if on else w)
            if ends:
                on = False
        n = len(parts)
        text = " ".join(parts) if n <= per_line + 1 else " ".join(parts[:(n + 1) // 2]) + "\\N" + " ".join(parts[(n + 1) // 2:])
        events.append(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},Cap,,0,0,0,,{text}")
    return head + "\n".join(events) + "\n"


def cmd_captions(a):
    W, H, _, has_audio = probe(a.video)
    cues = load_cues(a.cues)
    if not cues:
        raise SystemExit(f"no caption lines found in {a.cues}")
    out = Path(a.out or suffixed(a.video, "captioned"))
    from animate import write_srt
    write_srt(cues, out.with_suffix(".srt"))
    with tempfile.TemporaryDirectory() as tmp:
        ass = Path(tmp) / "c.ass"
        ass.write_text(build_ass(cues, W, H, hexcolor(a.accent)))
        vf = f"ass={ass.as_posix()}"
        run([ff(), "-y", "-loglevel", "error", "-i", str(a.video), "-vf", vf, *ENCODE,
             *(["-c:a", "copy"] if has_audio else []), str(out)])
    print(out)
    print(out.with_suffix(".srt"))


# ---------- reframe ----------

def reframe_filter(W, H, mode, focus):
    if mode == "crop":
        x = f"(iw-{W})*{max(0.0, min(1.0, focus))}"
        return f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}:{x}:(ih-{H})/2,setsar=1"
    return (f"split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=28:2,"
            f"eq=brightness=-0.08[bg];[b]scale={W}:{H}:force_original_aspect_ratio=decrease[fg];"
            f"[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1")


def cmd_reframe(a):
    _, _, _, has_audio = probe(a.video)
    out = Path(a.out or suffixed(a.video, "reframed"))
    sizes = [s.strip() for s in a.to.split(",") if s.strip()]
    for s in sizes:
        W, H = size_of(s)
        o = out if len(sizes) == 1 else suffixed(out, s.replace(":", "x"))
        run([ff(), "-y", "-loglevel", "error", "-i", str(a.video), "-filter_complex",
             f"[0:v]{reframe_filter(W, H, a.mode, a.focus)}[v]", "-map", "[v]",
             *(["-map", "0:a", "-c:a", "copy"] if has_audio else []), *ENCODE, str(o)])
        print(o)


# ---------- brand ----------

def find_font(size, names=("Inter-Black.otf", "InterDisplay-Black.otf", "Inter-Bold.otf", "DejaVuSans-Bold.ttf")):
    from PIL import ImageFont
    for n in names:
        try:
            return ImageFont.truetype(n, size)
        except OSError:
            for d in ("/usr/share/fonts", "/Library/Fonts", str(Path.home() / ".local/share/fonts")):
                hit = next(Path(d).rglob(n), None) if Path(d).exists() else None
                if hit:
                    return ImageFont.truetype(str(hit), size)
    return ImageFont.load_default()


def end_card(W, H, link, handle, accent, out):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (W, H), hexcolor(accent))
    dr = ImageDraw.Draw(im)
    big = find_font(round(min(W, H) * 0.085))
    small = find_font(round(min(W, H) * 0.05))
    lines = [(link, big), (handle, small)] if handle else [(link, big)]
    boxes = [dr.textbbox((0, 0), t, font=f) for t, f in lines]
    total = sum(b[3] - b[1] for b in boxes) + 40 * (len(lines) - 1)
    y = (H - total) // 2
    for (t, f), b in zip(lines, boxes):
        dr.text(((W - (b[2] - b[0])) // 2 - b[0], y - b[1]), t, font=f, fill="#151515")
        y += b[3] - b[1] + 40
    im.save(out)
    return out


def cmd_brand(a):
    W, H, dur, has_audio = probe(a.video)
    logo = a.logo or load_config().get("logo")
    if logo:
        logo = Path(logo).expanduser()
        if not logo.exists() or logo.suffix.lower() == ".svg":
            raise SystemExit(f"logo must be an existing PNG/JPG (got {logo}); export the SVG to PNG first")
    elif not a.end_card:
        raise SystemExit("no logo: set brand.logo in the config or pass --logo (and/or --end-card)")
    out = Path(a.out or suffixed(a.video, "branded"))
    with tempfile.TemporaryDirectory() as tmp:
        cmd = [ff(), "-y", "-loglevel", "error", "-i", str(a.video)]
        fc, v = [], "[0:v]"
        fc.append(f"{v}scale={W}:{H},setsar=1,fps={FPS},format=yuv420p[base]")
        v = "[base]"
        n = 1
        if logo:
            cmd += ["-i", str(logo)]
            h = round(min(W, H) * 0.09)
            m = round(min(W, H) * 0.033)
            fc.append(f"[{n}:v]scale=-1:{h},format=rgba,colorchannelmixer=aa={a.opacity}[lg]")
            fc.append(f"{v}[lg]overlay=W-w-{m}:{m}[bv]")
            v, n = "[bv]", n + 1
        a_main = "[0:a]" if has_audio else None
        if a.end_card:
            card = end_card(W, H, a.end_card, a.handle, a.accent, Path(tmp) / "end.png")
            cmd += ["-loop", "1", "-t", str(a.end_sec), "-framerate", str(FPS), "-i", str(card)]
            fc.append(f"[{n}:v]scale={W}:{H},setsar=1,fps={FPS},format=yuv420p[ec]")
            if not has_audio:
                fc.append(f"{v}[ec]concat=n=2:v=1:a=0[vout]")
            else:
                cmd += ["-f", "lavfi", "-t", str(a.end_sec), "-i", "anullsrc=r=48000:cl=stereo"]
                fc.append(f"[0:a]aresample=48000,aformat=channel_layouts=stereo[a0]")
                fc.append(f"{v}[a0][ec][{n + 1}:a]concat=n=2:v=1:a=1[vout][aout]")
                a_main = "[aout]"
            v = "[vout]"
        cmd += ["-filter_complex", ";".join(fc), "-map", v]
        if a_main:
            cmd += ["-map", a_main, "-c:a", "aac", "-b:a", "192k"]
        run(cmd + ENCODE + [str(out)])
    print(out)


# ---------- slideshow ----------

def cmd_slideshow(a):
    W, H = size_of(a.size)
    imgs = [Path(p) for p in a.images]
    for p in imgs:
        if not p.exists():
            raise SystemExit(f"image not found: {p}")
    sec, fade = float(a.sec), min(0.5, float(a.sec) / 4)
    total = sec * len(imgs) - fade * (len(imgs) - 1)
    frames = int(round(sec * FPS))
    out = Path(a.out or "slideshow.mp4")
    cmd = [ff(), "-y", "-loglevel", "error"]
    fc = []
    for i, p in enumerate(imgs):
        cmd += ["-loop", "1", "-t", str(sec), "-framerate", str(FPS), "-i", str(p)]
        # the slide sits whole on a blurred copy of itself (slides keep all their text), then a slow push-in
        fc.append(f"[{i}:v]{reframe_filter(W * 2, H * 2, 'fill', 0.5)},"
                  f"zoompan=z='1+0.06*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},"
                  f"format=yuv420p,trim=duration={sec},setpts=PTS-STARTPTS,fps={FPS},settb=AVTB[s{i}]")
    last, off = "[s0]", 0.0
    for i in range(1, len(imgs)):
        off += sec - fade
        fc.append(f"{last}[s{i}]xfade=transition=fade:duration={fade}:offset={off:.3f}[x{i}]")
        last = f"[x{i}]"
    with tempfile.TemporaryDirectory() as tmp:
        audio = None
        if a.music:
            audio = ["-stream_loop", "-1", "-i", str(Path(a.music).expanduser())]
        elif not a.silent:
            try:
                from animate import synth_audio
                bed = Path(tmp) / "bed.wav"
                synth_audio(bed, total, [], bpm=a.bpm)
                audio = ["-i", str(bed)]
            except ImportError:  # numpy missing: silent video
                audio = None
        if audio:
            cmd += audio
            fc.append(f"[{len(imgs)}:a]atrim=0:{total:.3f},afade=t=out:st={max(0, total - 1):.3f}:d=1,volume={a.volume}[aout]")
        cmd += ["-filter_complex", ";".join(fc), "-map", last]
        if audio:
            cmd += ["-map", "[aout]", "-c:a", "aac", "-b:a", "192k"]
        run(cmd + ENCODE + ["-t", f"{total:.3f}", str(out)])
    print(f"{out}  ({total:.1f}s)")


# ---------- cut ----------

def cmd_cut(a):
    _, _, dur, has_audio = probe(a.video)
    out = Path(a.out or suffixed(a.video, "cut"))
    made = 0
    for L in [float(x) for x in a.lengths.split(",") if x.strip()]:
        if a.start + L > dur + 0.05:
            print(f"skipped {L:g}s: the clip is only {dur - a.start:.1f}s from --start", file=sys.stderr)
            continue
        o = suffixed(out, f"{L:g}s")
        fo = max(0.0, L - 0.5)
        cmd = [ff(), "-y", "-loglevel", "error", "-ss", str(a.start), "-t", str(L), "-i", str(a.video),
               "-vf", f"fade=t=out:st={fo}:d=0.5"]
        if has_audio:
            cmd += ["-af", f"afade=t=out:st={max(0.0, L - 0.7)}:d=0.7", "-c:a", "aac", "-b:a", "192k"]
        run(cmd + ENCODE + [str(o)])
        print(o)
        made += 1
    if not made:
        raise SystemExit("no cut made: every length is longer than the clip")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("captions", help="burn captions and write the .srt")
    c.add_argument("video")
    c.add_argument("--cues", required=True, help="animate.py scene list (.json) or subtitles (.srt)")
    c.add_argument("--accent", default="yellow", help="key-word colour (name or hex)")
    c.add_argument("--out")
    c.set_defaults(fn=cmd_captions)

    r = sub.add_parser("reframe", help="16:9 <-> 9:16 / 1:1 without letterboxing")
    r.add_argument("video")
    r.add_argument("--to", required=True, help="one or more sizes: 9:16,1:1,16:9 or WxH")
    r.add_argument("--mode", choices=("crop", "fill"), default="crop")
    r.add_argument("--focus", type=float, default=0.5, help="crop focus, 0 left .. 1 right")
    r.add_argument("--out")
    r.set_defaults(fn=cmd_reframe)

    b = sub.add_parser("brand", help="logo bug and end card")
    b.add_argument("video")
    b.add_argument("--logo", help="PNG/JPG (default: brand.logo from the config)")
    b.add_argument("--opacity", type=float, default=0.85)
    b.add_argument("--end-card", help="link written out on the last card, e.g. example.com/tool")
    b.add_argument("--handle", help="second line of the end card, e.g. @handle")
    b.add_argument("--accent", default="yellow")
    b.add_argument("--end-sec", type=float, default=2.0)
    b.add_argument("--out")
    b.set_defaults(fn=cmd_brand)

    s = sub.add_parser("slideshow", help="images -> video with push-in and crossfades")
    s.add_argument("images", nargs="+")
    s.add_argument("--size", default="1:1")
    s.add_argument("--sec", type=float, default=3.0, help="seconds per image")
    s.add_argument("--music", help="licensed track (default: the generated bed)")
    s.add_argument("--silent", action="store_true")
    s.add_argument("--bpm", type=int, default=112)
    s.add_argument("--volume", type=float, default=0.8)
    s.add_argument("--out")
    s.set_defaults(fn=cmd_slideshow)

    k = sub.add_parser("cut", help="shorter versions with a fade out")
    k.add_argument("video")
    k.add_argument("--lengths", default="15,30,60")
    k.add_argument("--start", type=float, default=0.0)
    k.add_argument("--out")
    k.set_defaults(fn=cmd_cut)

    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
