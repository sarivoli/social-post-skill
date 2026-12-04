#!/usr/bin/env python3
"""Render an animated comic video (trailer, explainer, Short) from a scene list.

    python3 animate.py trailer.json --out trailer.mp4            # 16:9 or 9:16 from the spec
    python3 animate.py trailer.json --size 9:16 --out short.mp4  # same scenes, vertical
    python3 animate.py trailer.json --still 4.2 --out frame.png  # one frame, for checking
    python3 animate.py trailer.json --no-music
    python3 animate.py trailer.json --sizes 16:9,9:16,1:1 --out trailer.mp4   # trailer-16x9.mp4, -9x16, -1x1
    python3 animate.py trailer.json --teaser --size 9:16 --out teaser.mp4     # only scenes marked "teaser": true
    python3 animate.py trailer.json --srt trailer.srt                         # subtitles from bubbles (no render)
    python3 animate.py trailer.json --contact-sheet --out sheet.png           # one still per scene, for review

Audio: scenes may carry a voice-over file ("vo"; the scene stretches to fit the
line), and "music_file" replaces the generated bed; it loops, sits at
"music_volume" and ducks under the voice. "watermark" puts a logo in a corner
at a given opacity. {x} {linkedin} {youtube} in any text become platform icons,
and "icons": [...] pops them in large.

Each scene is a comic panel: a coloured burst background, house characters
(Dev, Maya or your own cut-outs) that pop in and bob while they talk, a speech
bubble, a slammed caption, an SFX burst, and optional content (poster images that
fly in, chips, a terminal that types). Scenes wipe in diagonally. A synthesized
music bed with whooshes and pops is mixed in, and the creator logo bug stays in
the corner. Spec and examples: ../references/animation.md.

A scene with a "showcase" key shows clean product UI in a glass window that
tilts in 3D instead of comic content (showcase.py, references/screen-showcase.md).

Needs: Chrome/Chromium, ffmpeg, and Python Playwright (`pip install playwright`;
no `playwright install` needed, it drives your installed Chrome). Check with
`python3 doctor.py`.
"""
import argparse
import base64
import html
import json
import math
import re
import mimetypes
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sp_config import load_config  # noqa: E402
import showcase  # noqa: E402

SKILL_DIR = Path(__file__).resolve().parent.parent
SIZES = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080), "4:5": (1080, 1350)}
COLORS = {"yellow": "#FFD23F", "red": "#FF3B30", "blue": "#2F6BFF", "teal": "#00B3A4",
          "pink": "#FF4FA3", "orange": "#FF8A1F", "ink": "#151515", "purple": "#7B4DFF", "green": "#22C55E"}
WIPE_T = 0.32  # seconds a scene takes to wipe in


def esc(s):
    return html.escape(str(s or ""))


def color(c, default="#FFD23F"):
    return COLORS.get(c, c) if c else default


def find_chrome():
    for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome"):
        p = shutil.which(n)
        if p:
            return p
    for p in ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              "/opt/pw-browsers/chromium", r"C:\Program Files\Google\Chrome\Application\chrome.exe"):
        if Path(p).exists():
            return p
    return None


def data_uri(path):
    p = Path(path)
    mime = mimetypes.guess_type(p.name)[0] or "image/png"
    return f"data:{mime};base64,{base64.b64encode(p.read_bytes()).decode()}"


def char_dirs(cfg):
    lib = Path(cfg.get("library") or "~/social-posts/library").expanduser() / "characters"
    return [lib, SKILL_DIR / "assets" / "characters"]


def resolve_char(c, base, cfg):
    """{"src": path} or {"who": "maya", "pose": "pointing"} -> absolute path."""
    if c.get("src"):
        p = Path(c["src"]).expanduser()
        return p if p.is_absolute() else (base / p).resolve()
    who, pose = c["who"].lower(), c.get("pose", "smile")
    for d in char_dirs(cfg):
        hits = sorted(d.glob(f"{who}-*{pose}*.png")) if d.exists() else []
        if hits:
            return hits[0]
    raise SystemExit(f"character not found: {who} / {pose} (looked in {', '.join(map(str, char_dirs(cfg)))})")


def resolve_img(src, base):
    p = Path(src).expanduser()
    p = p if p.is_absolute() else (base / p).resolve()
    if not p.exists():
        raise SystemExit(f"image not found: {p}")
    return p


# --------------------------------------------------------------------------- html

CSS = r"""
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:%(W)spx;height:%(H)spx;overflow:hidden;background:#111}
body{font-family:"Inter","Helvetica Neue",Arial,sans-serif;color:#111;--u:%(U)spx}
.scene{position:absolute;inset:0;overflow:hidden;animation:wipe %(WIPE)ss cubic-bezier(.7,0,.3,1) both}
.scene.rev{animation-name:wipeR}
@keyframes wipe{from{clip-path:polygon(0 0,0 0,-30%% 100%%,-30%% 100%%)}to{clip-path:polygon(0 0,130%% 0,100%% 100%%,-30%% 100%%)}}
@keyframes wipeR{from{clip-path:polygon(130%% 0,130%% 0,100%% 100%%,100%% 100%%)}to{clip-path:polygon(-30%% 0,130%% 0,130%% 100%%,0 100%%)}}
.bg{position:absolute;inset:0}
.rays{position:absolute;left:50%%;top:50%%;width:260%%;height:260%%;margin:-130%% 0 0 -130%%;
 background:repeating-conic-gradient(from 0deg,rgba(255,255,255,.22) 0 7deg,transparent 7deg 18deg);animation:spin 40s linear infinite both}
.dark .rays{background:repeating-conic-gradient(from 0deg,rgba(255,255,255,.05) 0 7deg,transparent 7deg 18deg)}
@keyframes spin{to{transform:rotate(360deg)}}
.dots{position:absolute;inset:0;background-image:radial-gradient(rgba(0,0,0,.16) calc(var(--u)*.16),transparent calc(var(--u)*.18));
 background-size:calc(var(--u)*1.4) calc(var(--u)*1.4);-webkit-mask-image:linear-gradient(160deg,transparent 30%%,#000 90%%)}
.shake{position:absolute;inset:0;animation:shake .35s linear both}
@keyframes shake{0%%,100%%{transform:none}20%%{transform:translate(-1%%,.6%%)}40%%{transform:translate(.8%%,-.8%%)}60%%{transform:translate(-.6%%,.4%%)}80%%{transform:translate(.4%%,-.2%%)}}
.cap{position:absolute;left:5%%;right:5%%;top:var(--capy);text-align:center;font-family:"Inter Display","Inter",sans-serif;font-weight:900;
 font-size:var(--caps);line-height:.92;letter-spacing:-.04em;text-transform:uppercase;color:#fff;-webkit-text-stroke:calc(var(--u)*.45) #111;
 paint-order:stroke fill;text-shadow:calc(var(--u)*.7) calc(var(--u)*.7) 0 #111;animation:slam .45s cubic-bezier(.2,1.6,.4,1) both}
.cap em{font-style:normal;display:inline-block;background:var(--acc);padding:0 .12em .04em;border:calc(var(--u)*.45) solid #111;
 box-shadow:calc(var(--u)*.7) calc(var(--u)*.7) 0 #111;text-shadow:none;transform:rotate(-2deg);margin-top:.12em}
.cap small{display:block;font-family:"Inter",sans-serif;font-size:.3em;letter-spacing:0;text-transform:none;-webkit-text-stroke:0;text-shadow:none;color:var(--subc);margin-top:.5em;font-weight:800}
@keyframes slam{0%%{opacity:0;transform:scale(2.4) rotate(-6deg)}60%%{opacity:1;transform:scale(.94) rotate(1deg)}100%%{opacity:1;transform:none}}
.char{position:absolute;bottom:0;height:var(--ch);animation:pop .55s cubic-bezier(.2,1.5,.4,1) both}
.char.l{left:var(--cx)}.char.r{right:var(--cx)}.char.c{left:50%%;margin-left:calc(var(--ch)*-.48)}
.char .inner{height:100%%;transform-origin:50%% 100%%;animation:bob 1.6s ease-in-out infinite both}
.char.talk .inner{animation:talk .32s ease-in-out infinite both}
.char img{height:100%%;display:block;filter:drop-shadow(calc(var(--u)*.6) calc(var(--u)*.6) 0 rgba(0,0,0,.35))}
.char.flip img{transform:scaleX(-1)}
@keyframes pop{0%%{transform:translateY(60%%) scale(.6);opacity:0}100%%{transform:none;opacity:1}}
@keyframes slideL{0%%{transform:translateX(-110%%)}100%%{transform:none}}
@keyframes slideR{0%%{transform:translateX(110%%)}100%%{transform:none}}
@keyframes bob{0%%,100%%{transform:translateY(0) rotate(0)}50%%{transform:translateY(-1.2%%) rotate(.6deg)}}
@keyframes talk{0%%,100%%{transform:scale(1,1)}50%%{transform:scale(1.012,.985) rotate(-.4deg)}}
.bub{position:absolute;top:var(--by);width:var(--bw);background:#fff;border:calc(var(--u)*.4) solid #111;border-radius:calc(var(--u)*2.6);
 padding:calc(var(--u)*1.5) calc(var(--u)*2);font-weight:800;font-size:var(--bs);line-height:1.18;box-shadow:calc(var(--u)*.6) calc(var(--u)*.6) 0 #111;
 animation:bpop .4s cubic-bezier(.2,1.7,.4,1) both;z-index:5}
.bub em{font-style:normal;color:var(--accd)}
.bub.l{left:var(--bx)}.bub.r{right:var(--bx)}.bub.c{left:50%%;margin-left:calc(var(--bw)/-2)}
.bub:after{content:"";position:absolute;bottom:calc(var(--u)*-1.6);width:calc(var(--u)*3);height:calc(var(--u)*3);background:#fff;
 border-right:calc(var(--u)*.4) solid #111;border-bottom:calc(var(--u)*.4) solid #111;transform:rotate(45deg) skew(10deg,10deg)}
.bub.l:after{left:18%%}.bub.r:after{right:18%%}.bub.c:after{left:46%%}
@keyframes bpop{0%%{opacity:0;transform:scale(.2)}100%%{opacity:1;transform:none}}
.sfx{position:absolute;top:var(--sy);width:calc(var(--u)*17);height:calc(var(--u)*17);display:grid;place-items:center;background:#fff;
 clip-path:polygon(50%% 0,61%% 14%%,79%% 7%%,80%% 25%%,98%% 28%%,88%% 44%%,100%% 58%%,83%% 66%%,88%% 85%%,70%% 84%%,61%% 100%%,50%% 88%%,39%% 100%%,30%% 84%%,12%% 85%%,17%% 66%%,0 58%%,12%% 44%%,2%% 28%%,20%% 25%%,21%% 7%%,39%% 14%%);
 animation:sfx .5s cubic-bezier(.2,1.8,.4,1) both;z-index:4}
.sfx span{font-family:"Inter Display",sans-serif;font-weight:900;font-size:calc(var(--u)*3.6);color:var(--acc);-webkit-text-stroke:calc(var(--u)*.25) #111;paint-order:stroke fill;transform:rotate(-10deg)}
.sfx.l{left:4%%}.sfx.r{right:4%%}
@keyframes sfx{0%%{opacity:0;transform:scale(0) rotate(-40deg)}100%%{opacity:1;transform:rotate(8deg)}}
.stage.imgs{flex-wrap:nowrap}
.stage{position:absolute;left:var(--sl);right:var(--sr);top:var(--st);bottom:var(--sb);display:flex;align-items:center;justify-content:center;gap:calc(var(--u)*2);flex-wrap:wrap}
.card{height:var(--ih);border:calc(var(--u)*.45) solid #111;border-radius:calc(var(--u)*1);box-shadow:calc(var(--u)*.8) calc(var(--u)*.8) 0 #111;background:#fff;
 animation:fly .55s cubic-bezier(.2,1.4,.4,1) both}
@keyframes fly{0%%{opacity:0;transform:translateY(60%%) rotate(12deg) scale(.7)}100%%{opacity:1}}
.chip{background:#fff;border:calc(var(--u)*.4) solid #111;border-radius:calc(var(--u)*1.4);padding:calc(var(--u)*1.1) calc(var(--u)*1.8);
 font-weight:900;font-size:var(--chs);box-shadow:calc(var(--u)*.6) calc(var(--u)*.6) 0 #111;animation:bpop .4s cubic-bezier(.2,1.7,.4,1) both;white-space:nowrap}
.chip b{color:var(--accd)}
.term{width:var(--tw);background:#141414;border:calc(var(--u)*.45) solid #111;border-radius:calc(var(--u)*1.2);box-shadow:calc(var(--u)*.9) calc(var(--u)*.9) 0 rgba(0,0,0,.45);
 overflow:hidden;animation:fly .5s cubic-bezier(.2,1.4,.4,1) both;font-family:"JetBrains Mono","SFMono-Regular",Menlo,monospace}
.term .bar{background:#2a2a2a;padding:calc(var(--u)*.9) calc(var(--u)*1.3);display:flex;gap:calc(var(--u)*.7)}
.term .bar i{width:calc(var(--u)*1.2);height:calc(var(--u)*1.2);border-radius:50%%;background:#ff5f57}.term .bar i+i{background:#febc2e}.term .bar i+i+i{background:#28c840}
.term .body{padding:calc(var(--u)*1.4) calc(var(--u)*1.8);font-size:var(--ts);line-height:1.55;color:#eaeaea}
.term .ln{white-space:pre;overflow:hidden;width:0;animation-name:type;animation-fill-mode:both}
.term .ln.ok{color:#5BE37D}.term .ln.cmd{color:#FFD23F}.term .ln.dim{color:#9a9a9a}
@keyframes type{to{width:var(--n)}}
.logo{position:absolute;left:calc(var(--u)*2.6);top:var(--ly);display:flex;align-items:center;gap:calc(var(--u)*.9);z-index:50;
 font-weight:900;font-size:calc(var(--u)*2.1);color:#111;background:#fff;border:calc(var(--u)*.3) solid #111;border-radius:calc(var(--u)*1.2);padding:calc(var(--u)*.6) calc(var(--u)*1.2) calc(var(--u)*.6) calc(var(--u)*.6)}
.logo img{height:calc(var(--u)*3.2)}
.logo .m{background:#111;color:#FFD23F;border-radius:calc(var(--u)*.7);padding:calc(var(--u)*.3) calc(var(--u)*.6);font-family:"JetBrains Mono",monospace;font-size:calc(var(--u)*1.8)}
.ico{height:1.15em;vertical-align:-.22em;margin:0 .12em;border-radius:.22em}
.bigico{height:var(--ich);filter:drop-shadow(calc(var(--u)*.7) calc(var(--u)*.7) 0 #111);animation:sfx .5s cubic-bezier(.2,1.8,.4,1) both;border-radius:22%%;border:calc(var(--u)*.35) solid #111}
.wm{position:absolute;z-index:60;pointer-events:none}
.prog{position:absolute;left:0;bottom:0;height:calc(var(--u)*.6);background:#111;z-index:50;animation:prog linear both}
@keyframes prog{from{width:0}to{width:100%%}}
"""

LAYOUT = {  # per aspect: css variables
    "wide": dict(capy="6%", caps="calc(var(--u)*9.4)", ch="64%", cx="1.5%", by="27%", bw="calc(var(--u)*40)", bx="22%",
                 bs="calc(var(--u)*3.2)", sy="30%", sl="27%", sr="27%", st="34%", sb="6%", ih="calc(var(--u)*36)",
                 chs="calc(var(--u)*3)", ich="calc(var(--u)*15)", tw="calc(var(--u)*80)", ts="calc(var(--u)*2.5)", ly="calc(var(--u)*2.4)"),
    "tall": dict(capy="11%", caps="calc(var(--u)*11.5)", ch="40%", cx="-6%", by="48%", bw="calc(var(--u)*62)", bx="8%",
                 bs="calc(var(--u)*4.2)", sy="44%", sl="5%", sr="5%", st="28%", sb="58%", ih="calc(var(--u)*44)",
                 chs="calc(var(--u)*4.2)", ich="calc(var(--u)*20)", tw="calc(var(--u)*88)", ts="calc(var(--u)*3)", ly="calc(var(--u)*6)"),
}


def caption_html(cap, ):
    if isinstance(cap, str):
        cap = {"text": cap}
    t = esc(cap.get("text", "")).replace("\\n", "<br>").replace("\n", "<br>")
    hl = cap.get("hl")
    if hl and esc(hl) in t:
        t = t.replace(esc(hl), f"<em>{esc(hl)}</em>", 1)
    if cap.get("sub"):
        t += f"<small>{esc(cap['sub'])}</small>"
    return with_icons(t)


ICON_DIR = SKILL_DIR / "assets" / "icons"
ICONS = ("x", "linkedin", "youtube")


def icon_uri(name):
    p = ICON_DIR / f"{name}.svg"
    return data_uri(p) if p.exists() else None


def with_icons(html_text):
    """{x} {linkedin} {youtube} -> inline platform icons."""
    for n in ICONS:
        if "{" + n + "}" in html_text:
            html_text = html_text.replace("{" + n + "}", f'<img class="ico" src="{icon_uri(n)}" alt="{n}">')
    return html_text


def emph(text):
    """*word* -> accent colour; {x} {linkedin} {youtube} -> platform icons."""
    out, parts = [], esc(text).split("*")
    for i, p in enumerate(parts):
        out.append(f"<em>{p}</em>" if i % 2 else p)
    return with_icons("".join(out))


def build_html(spec, base, W, H, cfg, include_logo=True):
    tall = H > W
    lay = dict(LAYOUT["tall" if tall else "wide"])
    U = round(min(W, H) / 100, 2)
    css = CSS % {"W": W, "H": H, "U": U, "WIPE": WIPE_T} + showcase.CSS
    scenes_html, t0, events = [], 0.0, []
    # one look for the whole video: "glass" (shared background and type) whenever it shows product screens
    look = spec.get("look") or ("glass" if any(s.get("showcase") for s in spec["scenes"]) else "comic")
    if look not in ("glass", "comic"):
        raise SystemExit(f"look must be glass or comic; got {look!r}")
    theme = spec.get("theme", "light")
    if theme not in showcase.THEMES:
        raise SystemExit(f"theme must be light or dark; got {theme!r}")
    brand_accent = spec.get("showcase_accent", "#D81B60")
    for i, sc in enumerate(spec["scenes"]):
        dur = float(sc.get("dur", 3))
        st = t0
        bgc = color(sc.get("bg"), "#FFD23F")
        dark = bgc.lower() in ("#151515", "#111", "#111111", "#000", "#000000") or sc.get("dark")
        acc = color(sc.get("accent") or spec.get("accent"), "#FF3B30")
        accd = color(sc.get("accent_text") or acc)
        over = {**lay, **(sc.get("layout_tall" if tall else "layout_wide") or {})}
        v = ";".join(f"--{k}:{val}" for k, val in over.items())
        sub_c = "#fff" if dark else "#111"
        d = lambda off: f"animation-delay:{st + off:.3f}s"  # noqa: E731
        if sc.get("showcase"):  # glass product-UI scene: its own background, motion and hand-over
            inner, ev = showcase.scene_html(sc, i, st, dur, data_uri, lambda p: resolve_img(p, base),
                                            brand_accent, theme)
            events += ev
            scenes_html.append(f'<div class="scene gs" data-s="{st:.3f}" data-e="{st + dur + WIPE_T + 0.05:.3f}" '
                               f'style="z-index:{i + 1};{d(0)};{showcase.layout_vars(W, H)}">{inner}</div>')
            t0 += dur
            continue
        parts = [f'<div class="bg" style="background:{bgc}"><div class="rays"></div><div class="dots"></div></div>',
                 f'<div class="shake" style="{d(0.18)}">']
        glass = look == "glass"
        cap = sc.get("caption")
        if cap and glass:
            cap = {"text": cap} if isinstance(cap, str) else cap
            head = showcase.head_html(cap.get("text", "").replace("\\n", "\n"), cap.get("hl"), st, dur, sub=cap.get("sub", ""))
            parts.append(with_icons(head))
            events.append(("hit", st + 0.2))
        elif cap:
            parts.append(f'<div class="cap" style="{d(0.12)}">{caption_html(cap)}</div>')
            events.append(("hit", st + 0.2))
        stage = []
        for j, im in enumerate(sc.get("images") or []):
            src = resolve_img(im if isinstance(im, str) else im["src"], base)
            rot = [-4, 3, -2, 4, -3][j % 5]
            stage.append(f'<img class="card" src="{data_uri(src)}" style="{d(0.35 + j * 0.18)};rotate:{rot}deg">')
            events.append(("pop", st + 0.4 + j * 0.18))
        for j, ic in enumerate(sc.get("icons") or []):
            if icon_uri(ic):
                stage.append(f'<img class="bigico" src="{icon_uri(ic)}" style="{d(0.3 + j * 0.16)};rotate:{[-6, 4, -3][j % 3]}deg">')
                events.append(("pop", st + 0.33 + j * 0.16))
        for j, ch in enumerate(sc.get("chips") or []):
            stage.append(f'<div class="chip" style="{d(0.35 + j * 0.14)};rotate:{[-2, 2, -1, 1][j % 4]}deg">{emph(ch)}</div>')
            events.append(("pop", st + 0.38 + j * 0.14))
        if sc.get("terminal"):
            lines, tt = [], st + 0.45
            for ln in sc["terminal"]:
                cls = "cmd" if ln.startswith(">") or ln.startswith("$") else "ok" if ln[:1] in "+✓" else "dim" if ln.startswith("#") else ""
                n = max(len(ln), 1)
                dur_ln = min(0.8, 0.022 * n) if cls == "cmd" else 0.16
                lines.append(f'<div class="ln {cls}" style="--n:{n}ch;animation-delay:{tt:.3f}s;animation-duration:{dur_ln:.3f}s;'
                             f'animation-timing-function:steps({n})">{esc(ln)}</div>')
                tt += dur_ln + (0.22 if cls == "cmd" else 0.1)
            stage.append(f'<div class="term" style="{d(0.3)}"><div class="bar"><i></i><i></i><i></i></div><div class="body">{"".join(lines)}</div></div>')
        if stage:
            parts.append(f'<div class="stage{" imgs" if sc.get("images") else ""}">{"".join(stage)}</div>')
        talk_side = (sc.get("bubble") or {}).get("from")
        for c in sc.get("chars") or []:
            side = c.get("side", "l")[0]
            src = resolve_char(c, base, cfg)
            enter = {"slide": "slideL" if side == "l" else "slideR"}.get(c.get("enter"), "pop")
            cls = f"char {side}" + (" flip" if c.get("flip") else "") + (" talk" if talk_side and talk_side[0] == side else "")
            hh = f";height:{c['height']}" if c.get("height") else ""
            parts.append(f'<div class="{cls}" style="{d(0.08 + (0.1 if side == "r" else 0))};animation-name:{enter}{hh}">'
                         f'<div class="inner" style="{d(0)}"><img src="{data_uri(src)}"></div></div>')
            events.append(("whoosh", st + 0.05))
        if sc.get("bubble"):
            b = sc["bubble"]
            side = b.get("from", "l")[0]
            parts.append(f'<div class="bub {side}" style="{d(b.get("at", 0.45))}">{emph(b["text"])}</div>')
            events.append(("pop", st + b.get("at", 0.45) + 0.05))
        if sc.get("sfx"):
            sside = "r" if (sc.get("sfx_side", "r")[0] == "r") else "l"
            parts.append(f'<div class="sfx {sside}" style="{d(0.3)}"><span>{esc(sc["sfx"])}</span></div>')
            events.append(("hit", st + 0.32))
        parts.append("</div>")
        if glass:  # swap the comic burst for the shared backdrop, and hand over softly
            own = sc.get("theme") or theme
            body = "".join(parts[1:])
            gv = ";".join(f"--{k}:{val}" for k, val in over.items())
            scenes_html.append(f'<div class="scene gs gl {own}" data-s="{st:.3f}" data-e="{st + dur + WIPE_T + 0.05:.3f}" '
                               f'style="z-index:{i + 1};{d(0)};--ga:{esc(brand_accent)};{showcase.layout_vars(W, H)};{gv}">'
                               f'{showcase.backdrop(own, brand_accent)}<div class="gx" data-st="{st:.3f}" data-dur="{dur:.3f}">{body}</div></div>')
            t0 += dur
            continue
        rev = " rev" if i % 2 else ""
        dk = " dark" if dark else ""
        scenes_html.append(f'<div class="scene{rev}{dk}" data-s="{st:.3f}" data-e="{st + dur + WIPE_T + 0.05:.3f}" style="z-index:{i + 1};{d(0)};--acc:{acc};--accd:{accd};--subc:{sub_c};{v}">'
                           + "".join(parts) + "</div>")
        t0 += dur
    total = t0
    logo = ""
    if include_logo and spec.get("logo", True):
        lp = cfg.get("logo")
        if lp and Path(lp).expanduser().exists():
            logo = f'<div class="logo"><img src="{data_uri(Path(lp).expanduser())}"></div>'
        else:
            mono = esc(spec.get("logo_mark") or cfg.get("monogram") or "Me")
            name = esc(spec.get("logo_text") or cfg.get("author") or "")
            logo = f'<div class="logo"><span class="m">{mono}</span>{name}</div>'
    wm = spec.get("watermark")
    if wm:
        wsrc = cfg.get("logo") if wm.get("src") in (None, "brand") else wm["src"]
        wp = Path(wsrc).expanduser() if wsrc else None
        if wp and not wp.is_absolute():
            wp = (base / wp).resolve()
        if wp and wp.exists():
            corner = wm.get("corner", "top-right")
            vert, horiz = corner.split("-")
            m = "calc(var(--u)*2.4)"
            pos = f"{vert}:{wm.get('margin_y', m)};{horiz}:{wm.get('margin_x', m)}"
            logo += (f'<img class="wm" src="{data_uri(wp)}" style="{pos};height:{wm.get("height", "calc(var(--u)*7)")};'
                     f'opacity:{float(wm.get("opacity", 0.25))}">')
        else:
            print(f"watermark not found, skipped: {wsrc}", file=sys.stderr)
    root = ";".join(f"--{k}:{val}" for k, val in lay.items())
    page = (f'<!doctype html><html><head><meta charset="utf-8"><style>{css}:root{{{root};--u:{U}px}}</style></head><body class="{look}" data-total="{total:.3f}">'
            + "".join(scenes_html) + logo
            + f'<div class="prog" style="animation-duration:{total:.3f}s"></div>'
            + f"<script>{showcase.JS}</script>"
            + "<script>const SC=[...document.querySelectorAll('.scene')];"
              "window.seek=t=>{for(const s of SC){s.style.display=(t>=+s.dataset.s-.001&&t<=+s.dataset.e)?'':'none'}"
              "for(const a of document.getAnimations()){a.pause();a.currentTime=t*1000}};"
              "seek(0)</script></body></html>")
    return page, total, events


def scene_starts(spec):
    out, t = [], 0.0
    for sc in spec["scenes"]:
        out.append(t)
        t += float(sc.get("dur", 3))
    return out, t


def teaser_spec(spec):
    """The short cut: scenes marked "teaser": true, else the first two and the last scene."""
    marked = [sc for sc in spec["scenes"] if sc.get("teaser")]
    if not marked:
        sc = spec["scenes"]
        marked = sc[:2] + sc[-1:] if len(sc) > 3 else list(sc)
    return dict(spec, scenes=marked)


def plain(text):
    """Bubble/caption text without *emphasis* marks or {icon} tokens."""
    text = re.sub(r"\{(x|linkedin|youtube)\}\s*", "", str(text or ""))
    return " ".join(text.replace("*", "").split())


def caption_of(sc):
    """The scene's caption; a showcase scene uses its title."""
    if sc.get("caption"):
        return sc["caption"]
    sh = sc.get("showcase") or {}
    return {"text": sh["title"], "hl": sh.get("highlight")} if sh.get("title") else {}


def subtitles(spec):
    """(start, end, text) cues: each scene's spoken line (vo_text), else its bubble, else its caption.
    The text keeps *emphasis* marks so captions can colour the key word; strip with plain()."""
    starts, _ = scene_starts(spec)
    cues = []
    for st, sc in zip(starts, spec["scenes"]):
        end = st + float(sc.get("dur", 3))
        if sc.get("vo_text"):
            text, at = sc["vo_text"], float(sc.get("vo_at", 0.35))
        elif sc.get("bubble"):
            text, at = sc["bubble"].get("text", ""), float(sc["bubble"].get("at", 0.45))
        elif caption_of(sc):
            cap = caption_of(sc)
            text = cap.get("text", "") if isinstance(cap, dict) else cap
            hl = cap.get("hl") if isinstance(cap, dict) else None
            text = text.replace("\n", " ")
            if hl and hl in text and "*" not in text:
                text = text.replace(hl, f"*{hl}*", 1)
            at = 0.2
        else:
            continue
        text = re.sub(r"\{(x|linkedin|youtube)\}\s*", "", text).strip()
        if text:
            cues.append((round(st + at, 3), round(end - 0.05, 3), text))
    return cues


def srt_time(s):
    ms = int(round(s * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def write_srt(cues, path):
    lines = []
    for i, (a, b, text) in enumerate(cues, 1):
        lines += [str(i), f"{srt_time(a)} --> {srt_time(b)}", plain(text), ""]
    Path(path).write_text("\n".join(lines))
    return path


def contact_sheet(stills, labels, out, cols=None):
    """Lay scene stills out in a labelled grid (scene number, time, caption) for the review card."""
    from PIL import Image, ImageDraw, ImageFont
    ims = [Image.open(s).convert("RGB") for s in stills]
    w = 480 if ims[0].width >= ims[0].height else 270
    h = int(ims[0].height * w / ims[0].width)
    cols = min(cols or (3 if w == 480 else 5), len(ims))
    rows = (len(ims) + cols - 1) // cols
    pad, lab = 16, 44
    sheet = Image.new("RGB", (cols * (w + pad) + pad, rows * (h + lab + pad) + pad), "white")
    dr = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", 18)
    except OSError:
        font = ImageFont.load_default()
    for i, (im, label) in enumerate(zip(ims, labels)):
        x, y = pad + (i % cols) * (w + pad), pad + (i // cols) * (h + lab + pad)
        sheet.paste(im.resize((w, h)), (x, y))
        dr.text((x, y + h + 8), label[:48], fill="#151515", font=font)
    sheet.save(out)
    return out


def media_seconds(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        raise SystemExit(f"cannot read audio length: {path}")


def fit_voiceover(spec, base):
    """Resolve each scene's "vo" file and stretch the scene so the line fits."""
    for sc in spec["scenes"]:
        if not sc.get("vo"):
            continue
        p = Path(sc["vo"]).expanduser()
        p = p if p.is_absolute() else (base / p).resolve()
        if not p.exists():
            print(f"voice-over not found, scene stays silent: {p}", file=sys.stderr)
            continue
        sc["_vo"] = p
        need = float(sc.get("vo_at", 0.35)) + media_seconds(p) + float(sc.get("vo_tail", 0.35))
        sc["dur"] = max(float(sc.get("dur", 3)), round(need, 2))


def mix_audio(spec, base, tmp, total, sfx_wav, out_wav):
    """Voice-over lines at their scene times, the music file looped and ducked under the voice, plus the SFX."""
    ff = shutil.which("ffmpeg")
    starts, _ = scene_starts(spec)
    inputs, filters, labels = ["-i", str(sfx_wav)], ["[0:a]volume=%s[sfx]" % spec.get("sfx_volume", 0.6)], []
    idx = 1
    vo_labels = []
    for st, sc in zip(starts, spec["scenes"]):
        if sc.get("_vo"):
            inputs += ["-i", str(sc["_vo"])]
            ms = int((st + float(sc.get("vo_at", 0.35))) * 1000)
            filters.append(f"[{idx}:a]aformat=sample_rates=44100:channel_layouts=stereo,adelay={ms}|{ms},"
                           f"volume={spec.get('vo_volume', 1.0)}[v{idx}]")
            vo_labels.append(f"[v{idx}]")
            idx += 1
    music = spec.get("music_file")
    mp = None
    if music:
        mp = Path(music).expanduser()
        mp = mp if mp.is_absolute() else (base / mp).resolve()
        if not mp.exists():
            raise SystemExit(f"music file not found: {mp}")  # render() checks first and falls back
    if vo_labels:
        filters.append("".join(vo_labels) + f"amix=inputs={len(vo_labels)}:normalize=0,apad,atrim=0:{total:.3f},asplit=2[vo][key]")
    if mp:
        inputs += ["-stream_loop", "-1", "-i", str(mp)]
        mvol = spec.get("music_volume", 0.35)
        filters.append(f"[{idx}:a]aformat=sample_rates=44100:channel_layouts=stereo,atrim=0:{total:.3f},volume={mvol},"
                       f"afade=t=out:st={max(0, total - 2):.3f}:d=2[bed0]")
        if vo_labels:
            filters.append("[bed0][key]sidechaincompress=threshold=0.015:ratio=12:attack=15:release=400:makeup=1[bed]")
        else:
            filters.append("[bed0]anull[bed]")
        labels.append("[bed]")
    elif vo_labels:
        filters.append("[key]anullsink")
    labels += ["[sfx]"] + (["[vo]"] if vo_labels else [])
    filters.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0,alimiter=limit=0.9,loudnorm=I=-14:TP=-1.5:LRA=11[out]")
    cmd = [ff, "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(filters), "-map", "[out]",
           "-t", f"{total:.3f}", "-ar", "44100", "-ac", "2", str(out_wav)]
    subprocess.run(cmd, check=True)


# -------------------------------------------------------------------------- audio

def synth_audio(path, total, events, bpm=118, seed=7, bed=True):
    """A simple upbeat music bed (kick, snare, hats, bass, arpeggio) plus whooshes and pops.
    bed=False writes only the whooshes and pops (when a music file is mixed in instead)."""
    import numpy as np
    sr = 44100
    n = int(total * sr) + sr
    rng = np.random.default_rng(seed)
    mix = np.zeros(n)
    beat = 60 / bpm
    t = np.arange(int(sr * 0.5)) / sr

    def add(sig, at, gain=1.0):
        i = int(at * sr)
        if i >= n:
            return
        sig = sig[: n - i]
        mix[i:i + len(sig)] += sig * gain

    kick = np.sin(2 * np.pi * (50 + 110 * np.exp(-t * 28)) * t) * np.exp(-t * 9)
    snare = (rng.standard_normal(len(t)) * np.exp(-t * 22) * .7 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 18) * .4)
    th = t[: int(sr * .06)]
    hat = rng.standard_normal(len(th)) * np.exp(-th * 70)
    hat = np.diff(hat, prepend=0)  # crude high-pass
    prog = [(48, [60, 64, 67]), (43, [59, 62, 67]), (45, [60, 64, 69]), (41, [60, 65, 69])]  # C G Am F

    def tone(midi, dur, kind="saw", decay=6.0):
        tt = np.arange(int(sr * dur)) / sr
        f = 440 * 2 ** ((midi - 69) / 12)
        if kind == "saw":
            s = 2 * ((tt * f) % 1) - 1
            s = np.convolve(s, np.ones(6) / 6, mode="same")
        elif kind == "sq":
            s = np.sign(np.sin(2 * np.pi * f * tt)) * .6
        else:
            s = np.sin(2 * np.pi * f * tt)
        env = np.minimum(1, tt * 200) * np.exp(-tt * decay)
        return s * env

    bars = int(total / (beat * 4)) + 2 if bed else 0
    intro = beat * 4  # first bar: drums only build-up
    for bar in range(bars):
        b0 = bar * beat * 4
        root, chord = prog[bar % 4]
        for k in range(4):
            bt = b0 + k * beat
            add(kick, bt, .9)
            if k in (1, 3):
                add(snare, bt, .45)
            for h in (0, .5):
                add(hat, bt + h * beat, .12 if h else .07)
            if bt >= intro:
                add(tone(root - 12 + 12, beat * .9, "saw", 5), bt, .22)
                add(tone(root - 12 + 12, beat * .4, "saw", 9), bt + beat * .5, .14)
        if b0 >= intro:
            for s in range(8):
                note = chord[[0, 1, 2, 1, 0, 2, 1, 2][s]] + 12
                add(tone(note, beat * .45, "sq", 10), b0 + s * beat * .5, .06)
            for note in chord:
                add(tone(note, beat * 4, "sine", .6), b0, .05)
    # sfx
    wl = int(sr * .35)
    wt = np.arange(wl) / sr
    noise = rng.standard_normal(wl)
    whoosh = np.convolve(noise, np.ones(18) / 18, mode="same") * np.sin(np.pi * wt / wt[-1]) * 1.4
    popt = np.arange(int(sr * .09)) / sr
    pop = np.sin(2 * np.pi * (900 - 5000 * popt) * popt) * np.exp(-popt * 40)
    hit = np.sin(2 * np.pi * (80 + 200 * np.exp(-t * 20)) * t) * np.exp(-t * 7) + rng.standard_normal(len(t)) * np.exp(-t * 30) * .5
    last = {}
    for kind, at in sorted(events, key=lambda e: e[1]):
        if at - last.get(kind, -9) < 0.12:
            continue
        last[kind] = at
        add({"whoosh": whoosh, "pop": pop, "hit": hit}[kind], max(0, at), {"whoosh": .35, "pop": .3, "hit": .45}[kind])
    mix = mix[: int(total * sr)]
    fade = int(sr * 1.2)
    mix[-fade:] *= np.linspace(1, 0, fade)
    mix = np.tanh(mix * 1.0) * .7
    pcm = (mix * 32767).astype("<i2")
    stereo = np.repeat(pcm[:, None], 2, axis=1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(stereo.tobytes())


# ------------------------------------------------------------------------- render

def render(spec, base, out, size=None, fps=None, music=True, still=None, keep_html=False):
    cfg = load_config()
    size = size or spec.get("size", "16:9")
    W, H = SIZES[size] if size in SIZES else map(int, size.lower().split("x"))
    fps = fps or spec.get("fps", 30)
    fit_voiceover(spec, base)
    page, total, events = build_html(spec, base, W, H, cfg)
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    if still is None and spec.get("_srt"):
        write_srt(subtitles(spec), out.with_suffix(".srt"))
    if keep_html:
        out.with_suffix(".html").write_text(page)
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        raise SystemExit("Python Playwright is missing: pip install playwright   (it uses your installed Chrome)")
    chrome = find_chrome()
    if not chrome:
        raise SystemExit("Chrome/Chromium not found on PATH")
    ff = shutil.which("ffmpeg")
    if not ff and still is None:
        raise SystemExit("ffmpeg not found on PATH")
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
        hp = Path(tmp) / "anim.html"
        hp.write_text(page)
        b = p.chromium.launch(executable_path=chrome, args=["--disable-gpu", "--hide-scrollbars"])
        pg = b.new_page(viewport={"width": W, "height": H})
        pg.goto(hp.as_uri())
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(200)
        if isinstance(still, list):  # [(seconds, path), ...]
            for sec, path in still:
                pg.evaluate(f"seek({float(sec)})")
                pg.screenshot(path=str(path))
            b.close()
            return out, total
        if still is not None:
            pg.evaluate(f"seek({float(still)})")
            pg.screenshot(path=str(out))
            b.close()
            return out, total
        frames = int(round(total * fps))
        wav = Path(tmp) / "a.wav"
        if music:
            mf = spec.get("music_file")
            if mf:
                mp = Path(mf).expanduser()
                if not (mp if mp.is_absolute() else base / mp).exists():
                    print(f"music file not found, using the generated bed: {mf}", file=sys.stderr)
                    spec.pop("music_file")
            custom = spec.get("music_file") or any(sc.get("_vo") for sc in spec["scenes"])
            if custom:
                if not spec.get("music_file"):
                    # voice-over without a music file: the generated bed goes in as the music track,
                    # so it gets music_volume and ducks under the voice like a real track would
                    bed = Path(tmp) / "bed.wav"
                    synth_audio(bed, total, [], bpm=spec.get("bpm", 118))
                    spec["music_file"] = str(bed)
                sfx = Path(tmp) / "sfx.wav"
                synth_audio(sfx, total, events, bpm=spec.get("bpm", 118), bed=False)
                mix_audio(spec, base, tmp, total, sfx, wav)
            else:
                synth_audio(wav, total, events, bpm=spec.get("bpm", 118))
        cmd = [ff, "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps), "-c:v", "mjpeg", "-i", "-"]
        if music:
            cmd += ["-i", str(wav), "-c:a", "aac", "-b:a", "192k", "-shortest"]
        cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(fps),
                "-movflags", "+faststart", str(out)]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for f in range(frames):
            pg.evaluate(f"seek({f / fps:.4f})")
            proc.stdin.write(pg.screenshot(type="jpeg", quality=93))
            if f % (fps * 5) == 0:
                print(f"  frame {f}/{frames}", file=sys.stderr)
        proc.stdin.close()
        proc.wait()
        b.close()
        if proc.returncode:
            raise SystemExit("ffmpeg failed")
    return out, total


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec")
    ap.add_argument("--out", default=None)
    ap.add_argument("--size", default=None, help="16:9, 9:16, 1:1, 4:5 or WxH (default: spec size)")
    ap.add_argument("--fps", type=int, default=None)
    ap.add_argument("--no-music", action="store_true")
    ap.add_argument("--still", type=float, default=None, help="render one frame at this second to a PNG")
    ap.add_argument("--html", action="store_true", help="also write the animation HTML next to the output")
    ap.add_argument("--sizes", default=None, help="comma list, e.g. 16:9,9:16,1:1: one video per size (<out>-16x9.mp4 ...)")
    ap.add_argument("--teaser", action="store_true", help='only the scenes marked "teaser": true (else first two + last)')
    ap.add_argument("--srt", nargs="?", const="", default=None,
                    help="write subtitles: alone, to the given path without rendering; with a render, next to each video")
    ap.add_argument("--contact-sheet", action="store_true", help="one still per scene in a labelled sheet (PNG)")
    a = ap.parse_args()
    sp = Path(a.spec).resolve()
    spec = json.loads(sp.read_text())
    if a.teaser:
        spec = teaser_spec(spec)
    if a.srt:  # a path: subtitles only, no render
        fit_voiceover(spec, sp.parent)
        print(write_srt(subtitles(spec), a.srt))
        return
    if a.srt == "":
        spec["_srt"] = True
    if a.contact_sheet:
        fit_voiceover(spec, sp.parent)
        out = Path(a.out or sp.with_name(sp.stem + "-sheet.png"))
        starts, _ = scene_starts(spec)
        with tempfile.TemporaryDirectory() as tmp:
            shots, labels = [], []
            for i, (st, sc) in enumerate(zip(starts, spec["scenes"]), 1):
                at = st + min(1.5, float(sc.get("dur", 3)) * 0.6)
                shots.append((at, Path(tmp) / f"s{i:02d}.png"))
                cap = caption_of(sc)
                labels.append(f"{i}  {st:.1f}s  {plain(cap.get('text') if isinstance(cap, dict) else cap)}")
            render(json.loads(json.dumps(spec)), sp.parent, out, a.size, a.fps, False, shots)
            contact_sheet([s for _, s in shots], labels, out)
        print(out)
        return
    if a.sizes:
        base_out = Path(a.out or sp.with_suffix(".mp4"))
        for size in [s.strip() for s in a.sizes.split(",") if s.strip()]:
            o = base_out.with_name(f"{base_out.stem}-{size.replace(':', 'x')}{base_out.suffix}")
            o, total = render(json.loads(json.dumps(spec)), sp.parent, o, size, a.fps, not a.no_music, None, a.html)
            print(f"{o}  ({total:.1f}s)")
        return
    out = a.out or str(sp.with_suffix(".png" if a.still is not None else ".mp4"))
    o, total = render(spec, sp.parent, out, a.size, a.fps, not a.no_music, a.still, a.html)
    print(f"{o}  ({total:.1f}s)")


if __name__ == "__main__":
    main()
