#!/usr/bin/env python3
"""Render a social poster (1280x720, exported at 2x) from a JSON spec.

Usage:
    python3 render_card.py card.json                 # writes card.html + card.png
    python3 render_card.py card.json --out x.png
    python3 render_card.py card.json --style brutal  # override the house style for a preview
    python3 render_card.py card.json --all           # thumbnail.png/.jpg (YouTube, pop 16:9, rounded frame),
                                                     # social.png (X + LinkedIn + blog, 1:1), status.png (WhatsApp, 9:16)
    python3 render_card.py card.json --format social # one format only
    python3 render_card.py card.json --thumbnail-options  # every thumbnail style + thumbnail-options.png (picker)
    python3 render_card.py card.json --all --thumbnail-style behind   # render the style the user picked
    python3 render_card.py --list-thumbnail-styles   # the styles offered in the picker, as JSON
    python3 render_card.py carousel.json --carousel  # slide-NN.png (1:1) + carousel.pdf (LinkedIn document)

Sizes are fixed per platform: X, LinkedIn and blog 1:1 (1080x1080); YouTube
thumbnail 16:9 (1280x720) with the artwork inset in a rounded-corner frame.
The house style comes from the brand config ("style"; see sp_config.py); see
../references/card-design.md for the spec and the styles.
"""
import base64
import html
import json
import mimetypes
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sp_config import load_config  # noqa: E402

SKILL_DIR = Path(__file__).resolve().parent.parent
W, H = 1280, 720
STYLES = ("pop", "aurora", "brutal", "noir")

GRAIN = ("url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='240' height='240'>"
         "<filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='3' stitchTiles='stitch'/>"
         "<feColorMatrix values='0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .55 0'/></filter>"
         "<rect width='100%' height='100%' filter='url(%23n)'/></svg>\")")


def esc(s):
    return html.escape(str(s or ""))


def load_brand(spec):
    brand = load_config()
    brand.update(spec.get("brand") or {})
    return brand


def data_uri(path, base):
    p = Path(path).expanduser()
    if not p.is_absolute():
        p = (base / p).resolve()
    if not p.exists():
        return None
    mime = mimetypes.guess_type(p.name)[0] or "image/png"
    return f"data:{mime};base64,{base64.b64encode(p.read_bytes()).decode()}"


def logo_html(brand, base):
    """Creator logo (brand.logo) always; product logo (brand.product_logo) if given."""
    parts = []
    src = data_uri(brand["logo"], base) if brand.get("logo") else None
    if src:
        parts.append(f'<img class="logo" src="{src}" alt="">')
    else:
        mono = esc((brand.get("monogram") or brand.get("author") or "?")[:2])
        parts.append(f'<div class="logo mono">{mono}</div>')
    psrc = data_uri(brand["product_logo"], base) if brand.get("product_logo") else None
    if psrc:
        parts.append(f'<img class="plogo" src="{psrc}" alt="">')
    return "".join(parts)


def title_html(title, highlight):
    t = esc(title)
    if highlight and esc(highlight) in t:
        h = esc(highlight)
        t = t.replace(h, f'<em class="hl">{h}</em>', 1)
    return t


def viz_html(spec):
    layout = spec.get("layout", "flow")
    items = spec.get("items") or []
    if layout == "compare":
        def col(d, cls, default):
            lis = "".join(f"<li>{esc(p)}</li>" for p in d.get("points", []))
            return f'<div class="col {cls}"><div class="colhead">{esc(d.get("label", default))}</div><ul>{lis}</ul></div>'
        return ('<div class="cmp">' + col(spec.get("before") or {}, "before", "Before")
                + col(spec.get("after") or {}, "after", "After") + "</div>")
    cap = {"flow": 6, "stats": 4, "features": 6}.get(layout, 6)
    items = items[:cap]
    out = []
    for i, it in enumerate(items, 1):
        val = it.get("value")
        out.append(
            f'<div class="item"><div class="idx">{i:02d}</div>'
            + (f'<div class="val">{esc(val)}</div>' if val else "")
            + f'<div class="lab">{esc(it.get("label"))}</div>'
            + (f'<div class="det">{esc(it.get("detail"))}</div>' if it.get("detail") else "")
            + "</div>")
    return f'<div class="items {layout}" style="--n:{len(items)}">{"".join(out)}</div>'


BASE_CSS = """
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1280px;height:720px;overflow:hidden}
body{position:relative;-webkit-font-smoothing:antialiased;font-family:'Inter',sans-serif}
.layer{position:absolute;inset:0;pointer-events:none}
.frame{position:absolute;inset:0;display:flex;flex-direction:column;z-index:2}
header{display:flex;align-items:center;gap:14px}
.logo{height:46px;max-width:170px;object-fit:contain}
.logo.mono{width:46px;display:flex;align-items:center;justify-content:center;font:900 20px 'Inter Display',sans-serif}
.plogo{height:34px;max-width:140px;object-fit:contain}
.name{font:600 18px 'Inter',sans-serif}
.pill{margin-left:auto}
main{flex:1;display:flex;min-height:0}
main.band{flex-direction:column;justify-content:space-between}
main.split{flex-direction:row;align-items:center}
main.split .text{flex:0 0 50%}
main.split .viz{flex:1}
h1{text-wrap:balance}
.sub{text-wrap:pretty}
h1 em{font-style:normal}
footer{display:flex;justify-content:space-between;align-items:center}
.items{display:grid;grid-template-columns:repeat(var(--n),1fr)}
.items.features{grid-template-columns:1fr 1fr}
.cmp{display:grid;grid-template-columns:1fr 1fr}
.cmp ul{list-style:none}
"""

STYLE_CSS = {
# ---------------------------------------------------------------- AURORA
"aurora": """
body{background:#07060D;color:#F5F3FF}
.blob{position:absolute;border-radius:50%;filter:blur(90px);opacity:.85}
.b1{width:620px;height:620px;left:560px;top:-260px;background:#7C3AED}
.b2{width:520px;height:520px;left:900px;top:240px;background:#EC4899;opacity:.6}
.b3{width:460px;height:460px;left:-160px;top:420px;background:#06B6D4;opacity:.45}
.grain{background-image:GRAIN;opacity:.16;mix-blend-mode:overlay}
.frame{padding:52px 64px 44px}
.logo{border-radius:14px}
.logo.mono{background:linear-gradient(135deg,#A78BFA,#F472B6);color:#0B0614}
.name{color:#E9E5FF}
.pill{font:600 14px 'Inter',sans-serif;letter-spacing:.4px;padding:10px 18px;border-radius:999px;
  background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.18);backdrop-filter:blur(12px);color:#fff}
.pill:before{content:'';display:inline-block;width:8px;height:8px;border-radius:50%;background:#A3E635;margin-right:10px;
  box-shadow:0 0 12px #A3E635;vertical-align:1px}
.text{padding-top:34px}
.kicker{font:600 15px 'Go Mono',monospace;letter-spacing:1.5px;text-transform:uppercase;color:#C4B5FD;margin-bottom:16px}
h1{font:900 82px/.95 'Inter Display',sans-serif;letter-spacing:-3.6px;max-width:1080px}
main.split h1{font-size:66px;letter-spacing:-2.8px}
h1 em{background:linear-gradient(92deg,#C4B5FD 0%,#F472B6 55%,#FDBA74 100%);-webkit-background-clip:text;color:transparent}
.sub{margin-top:20px;font:400 21px/1.45 'Inter',sans-serif;color:rgba(245,243,255,.72);max-width:560px}
.viz{padding:24px;border-radius:26px;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.14);
  backdrop-filter:blur(18px);box-shadow:0 30px 80px rgba(0,0,0,.35), inset 0 1px 0 rgba(255,255,255,.12)}
main.split .viz{margin-left:44px}
.items{gap:14px}
.item{position:relative}
.idx{font:600 12px 'Go Mono',monospace;color:#C4B5FD;letter-spacing:1px}
.val{font:900 50px/1 'Inter Display',sans-serif;letter-spacing:-2px;margin-top:6px;
  background:linear-gradient(92deg,#fff,#F9A8D4);-webkit-background-clip:text;color:transparent}
.lab{font:700 18px 'Inter',sans-serif;margin-top:8px;letter-spacing:-.2px}
.det{font:400 14px/1.4 'Inter',sans-serif;color:rgba(245,243,255,.65);margin-top:5px}
.items.flow .item:not(:last-child):after{content:'';position:absolute;right:-10px;top:4px;width:1px;height:100%;
  background:linear-gradient(#ffffff40,transparent)}
.items.features{gap:12px}
.items.features .item{padding:14px 16px;border-radius:16px;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.1)}
.items.features .lab{margin-top:4px;font-size:16.5px}
.cmp{gap:14px}
.colhead{font:600 12px 'Go Mono',monospace;letter-spacing:1.5px;text-transform:uppercase;margin-bottom:10px;color:rgba(245,243,255,.55)}
.after .colhead{color:#A3E635}
.cmp li{font:500 16px/1.35 'Inter',sans-serif;padding:9px 0;border-top:1px solid rgba(255,255,255,.1)}
.before li{color:rgba(245,243,255,.45);text-decoration:line-through}
footer{margin-top:26px;font:500 15px 'Go Mono',monospace;color:rgba(245,243,255,.7)}
footer .link{color:#fff}
""",
# ---------------------------------------------------------------- NEO-BRUTAL
"brutal": """
body{background:#F3EFE6;color:#111}
.dots{background-image:radial-gradient(#11111122 1.4px,transparent 1.4px);background-size:22px 22px}
.frame{padding:44px 56px 38px}
.logo{border:3px solid #111;border-radius:12px;background:#fff;padding:4px;box-shadow:4px 4px 0 #111}
.logo.mono{background:#C6F432;color:#111;padding:0}
.name{font:800 19px 'Inter',sans-serif;text-transform:uppercase;letter-spacing:.5px}
.pill{font:900 15px 'Roboto Condensed',sans-serif;text-transform:uppercase;letter-spacing:1px;padding:10px 18px;
  background:#FF5C28;color:#111;border:3px solid #111;box-shadow:5px 5px 0 #111;transform:rotate(-3deg)}
.text{padding-top:26px}
.kicker{display:inline-block;font:700 15px 'Go Mono',monospace;text-transform:uppercase;letter-spacing:1px;
  background:#111;color:#C6F432;padding:7px 12px;margin-bottom:18px}
h1{font:900 100px/.9 'Roboto Condensed',sans-serif;text-transform:uppercase;letter-spacing:-2px;max-width:1120px}
main.split h1{font-size:80px}
h1 em{background:#C6F432;padding:0 10px;box-decoration-break:clone;-webkit-box-decoration-break:clone;
  border:3px solid #111;box-shadow:6px 6px 0 #111;display:inline;line-height:1.05}
.sub{margin-top:24px;font:500 20px/1.4 'Inter',sans-serif;max-width:540px}
main.split .viz{margin-left:40px}
.items{gap:16px}
.item{background:#fff;border:3px solid #111;box-shadow:6px 6px 0 #111;padding:14px 16px}
.items.flow .item:nth-child(odd){background:#C6F432}
.items.stats .item:nth-child(2){background:#FF5C28}
.items.stats .item:nth-child(3){background:#C6F432}
.idx{font:700 13px 'Go Mono',monospace}
.val{font:900 58px/1 'Roboto Condensed',sans-serif;margin-top:4px}
.lab{font:900 19px 'Roboto Condensed',sans-serif;text-transform:uppercase;margin-top:6px;letter-spacing:.2px}
.det{font:500 13.5px/1.35 'Inter',sans-serif;margin-top:4px}
.items.features{gap:14px}
.cmp{gap:16px}
.col{border:3px solid #111;box-shadow:6px 6px 0 #111;background:#fff;padding:14px 16px}
.col.after{background:#C6F432}
.colhead{font:900 18px 'Roboto Condensed',sans-serif;text-transform:uppercase;margin-bottom:8px}
.cmp li{font:600 15.5px/1.3 'Inter',sans-serif;padding:8px 0;border-top:2px solid #111}
.before li{text-decoration:line-through;text-decoration-thickness:2px}
footer{margin-top:24px;padding-top:14px;border-top:3px solid #111;font:700 15px 'Go Mono',monospace}
.sticker{position:absolute;right:64px;top:150px;width:132px;height:132px;border-radius:50%;background:#111;color:#C6F432;
  display:flex;align-items:center;justify-content:center;text-align:center;font:900 20px/1 'Roboto Condensed',sans-serif;
  text-transform:uppercase;transform:rotate(12deg);z-index:3;border:3px solid #111}
""",
# ---------------------------------------------------------------- EDITORIAL NOIR
"noir": """
body{background:#0A0A0B;color:#F2F0EA}
.ghost{position:absolute;right:-40px;bottom:-70px;font:900 330px/1 'Inter Display',sans-serif;letter-spacing:-16px;
  color:transparent;-webkit-text-stroke:1.5px rgba(242,240,234,.055);white-space:nowrap}
.spot{background:radial-gradient(ellipse 700px 420px at 85% 0%,rgba(255,106,61,.20),transparent 70%)}
.grain{background-image:GRAIN;opacity:.10;mix-blend-mode:overlay}
.frame{padding:48px 64px 40px}
.rule{position:absolute;left:64px;right:64px;top:118px;height:1px;background:rgba(242,240,234,.16);z-index:2}
.logo{filter:none}
.logo.mono{background:#FF6A3D;color:#0A0A0B;border-radius:50%}
.name{font:500 16px 'Go Mono',monospace;letter-spacing:1px;text-transform:uppercase;color:rgba(242,240,234,.8)}
.pill{font:500 14px 'Go Mono',monospace;letter-spacing:1px;text-transform:uppercase;color:#FF6A3D}
.pill:before{content:'\\2014\\00a0'}
.text{padding-top:46px}
.kicker{font:500 15px 'Go Mono',monospace;letter-spacing:1.5px;text-transform:uppercase;color:rgba(242,240,234,.6);margin-bottom:14px}
.kicker:before{content:'N\\00BA\\00a0';color:#FF6A3D}
h1{font:800 84px/.96 'Inter Display',sans-serif;letter-spacing:-3.4px;max-width:1100px}
main.split h1{font-size:68px;letter-spacing:-2.6px}
h1 em{font:italic 500 1.08em/.9 'EB Garamond',serif;letter-spacing:-1.5px;color:#FF6A3D}
.sub{margin-top:20px;font:400 20px/1.5 'Inter',sans-serif;color:rgba(242,240,234,.66);max-width:540px}
main.split .viz{margin-left:48px;border-left:1px solid rgba(242,240,234,.16);padding-left:36px}
.items{gap:0}
.item{padding:0 18px;border-left:1px solid rgba(242,240,234,.16)}
.items .item:first-child{padding-left:0;border-left:none}
.idx{font:500 13px 'Go Mono',monospace;color:#FF6A3D;letter-spacing:1px}
.val{font:italic 500 64px/1 'EB Garamond',serif;margin-top:6px;color:#F2F0EA}
.lab{font:700 18px 'Inter',sans-serif;margin-top:10px;letter-spacing:-.2px}
.det{font:400 14px/1.45 'Inter',sans-serif;color:rgba(242,240,234,.58);margin-top:5px}
.items.features{row-gap:22px}
.items.features .item{padding:0 0 0 16px;border-left:2px solid #FF6A3D}
.items.features .item:first-child{padding-left:16px;border-left:2px solid #FF6A3D}
.items.features .lab{margin-top:4px}
.cmp{gap:30px}
.colhead{font:500 13px 'Go Mono',monospace;letter-spacing:1.5px;text-transform:uppercase;margin-bottom:10px;color:rgba(242,240,234,.5)}
.after .colhead{color:#FF6A3D}
.cmp li{font:500 16px/1.35 'Inter',sans-serif;padding:9px 0;border-top:1px solid rgba(242,240,234,.14)}
.before li{color:rgba(242,240,234,.4);text-decoration:line-through}
footer{margin-top:24px;font:500 14px 'Go Mono',monospace;letter-spacing:.5px;color:rgba(242,240,234,.6)}
footer .link{color:#F2F0EA}
""",
}


# ---------------------------------------------------------------- POP (YouTube-thumbnail style)
POP_PALETTES = {
    "red":     {"bg": "#E5243B", "bg2": "#FF5A6B", "fg": "#FFFFFF", "hl": "#1A0A0E", "bar": "#111111", "bartx": "#FFFFFF"},
    "yellow":  {"bg": "#FFC21A", "bg2": "#FFD966", "fg": "#141414", "hl": "#E5243B", "bar": "#141414", "bartx": "#FFC21A"},
    "orange":  {"bg": "#FF6B1A", "bg2": "#FF9450", "fg": "#FFFFFF", "hl": "#141414", "bar": "#141414", "bartx": "#FFFFFF"},
    "magenta": {"bg": "#D81B60", "bg2": "#F2508A", "fg": "#FFFFFF", "hl": "#FFD23F", "bar": "#141414", "bartx": "#FFFFFF"},
    "blue":    {"bg": "#1B4DFF", "bg2": "#4C74FF", "fg": "#FFFFFF", "hl": "#FFD23F", "bar": "#0A0F2C", "bartx": "#FFFFFF"},
    "teal":    {"bg": "#00A99D", "bg2": "#33C4B9", "fg": "#FFFFFF", "hl": "#0B1F1D", "bar": "#0B1F1D", "bartx": "#FFFFFF"},
}

POP_CSS = """
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1280px;height:720px;overflow:hidden}
body{background:var(--bg);color:var(--fg);font-family:'Inter',sans-serif;-webkit-font-smoothing:antialiased;position:relative}
.disc{position:absolute;width:780px;height:780px;border-radius:50%;right:-170px;top:-30px;background:var(--bg2)}
.slash{position:absolute;width:260px;height:1100px;right:520px;top:-200px;background:rgba(255,255,255,.08);transform:rotate(18deg)}
.shade{position:absolute;inset:0;background:radial-gradient(ellipse 900px 600px at 0% 100%,rgba(0,0,0,.22),transparent 60%)}
.grain{position:absolute;inset:0;background-image:GRAIN;opacity:.10;mix-blend-mode:overlay}
.frame{position:absolute;inset:0;padding:40px 52px 30px;z-index:2}
header{display:flex;align-items:center;gap:12px}
.logo{height:44px;max-width:170px;object-fit:contain}
.logo.mono{width:44px;border-radius:50%;background:var(--fg);color:var(--bg);display:flex;align-items:center;justify-content:center;font:900 18px 'Inter Display',sans-serif}
.plogo{height:40px;max-width:150px;object-fit:contain;background:#fff;border-radius:10px;padding:5px 7px;box-shadow:0 4px 14px rgba(0,0,0,.15)}
.name{font:800 16px 'Inter',sans-serif;letter-spacing:2.5px;text-transform:uppercase}
.pill{margin-left:auto;display:flex;align-items:center;gap:8px;background:#fff;color:#111;border-radius:999px;padding:7px 16px 7px 8px;
  font:700 14px 'Inter',sans-serif;box-shadow:0 6px 20px rgba(0,0,0,.18)}
.pill i{width:22px;height:22px;border-radius:50%;background:var(--bg);display:inline-flex;align-items:center;justify-content:center}
.pill i:after{content:'';border-left:8px solid #fff;border-top:5px solid transparent;border-bottom:5px solid transparent;margin-left:2px}
.pill span{color:var(--bg);filter:saturate(1.2) brightness(.85)}
.text{position:absolute;left:52px;top:118px;width:660px;z-index:3}
.lead{font:700 26px 'Inter',sans-serif;letter-spacing:-.3px;margin-bottom:2px}
h1{font:900 var(--ts)/.88 'Inter Display',sans-serif;letter-spacing:-.045em;text-wrap:balance}
h1 em{font-style:normal;color:var(--hl)}
.script{display:block;font:400 var(--ss)/1 'Kaushan Script','Yellowtail','Permanent Marker','Caveat Brush','EB Garamond',serif;
  font-style:var(--sstyle);color:var(--hl);transform:rotate(-4deg);transform-origin:left;margin:22px 0 0 4px;
  text-shadow:0 4px 18px rgba(0,0,0,.15)}
.bar{display:inline-block;margin-top:22px;background:var(--bar);color:var(--bartx);padding:12px 22px 13px;
  font:600 24px/1.15 'Inter',sans-serif;letter-spacing:-.2px;max-width:600px;text-wrap:balance}
.bar b{font-weight:900}
.sub{margin-top:16px;font:600 15px 'Inter',sans-serif;letter-spacing:5px;text-transform:uppercase;opacity:.9}
.chips{display:flex;gap:10px;margin-top:22px;flex-wrap:wrap}
.chip{background:rgba(255,255,255,.95);color:#111;border-radius:14px;padding:10px 14px 9px;box-shadow:0 8px 22px rgba(0,0,0,.14)}
.chip .v{font:900 26px/1 'Inter Display',sans-serif;letter-spacing:-.5px;color:var(--chipv)}
.chip .l{font:600 12px 'Inter',sans-serif;margin-top:4px;color:#444;letter-spacing:.2px}
.hero{position:absolute;right:40px;bottom:64px;width:560px;height:520px;z-index:2;display:flex;align-items:flex-end;justify-content:center}
.hero img.photo{max-width:100%;max-height:100%;object-fit:contain;object-position:bottom;filter:drop-shadow(0 30px 40px rgba(0,0,0,.35))}
.has-photo .hero{right:10px;bottom:0;width:600px;height:640px}
.has-photo footer{justify-content:flex-start}
.has-photo footer .site{margin-right:12px}
.has-photo footer .h{display:none}
.win{width:520px;background:#0E1117;border-radius:16px;transform:rotate(4deg) translateY(-30px);
  box-shadow:0 40px 80px rgba(0,0,0,.40),0 0 0 1px rgba(255,255,255,.06);overflow:hidden}
.win .tb{height:38px;display:flex;align-items:center;gap:8px;padding:0 14px;background:#1A1F29}
.win .tb i{width:12px;height:12px;border-radius:50%;background:#FF5F57}.win .tb i:nth-child(2){background:#FEBC2E}.win .tb i:nth-child(3){background:#28C840}
.win .tb span{margin-left:10px;font:500 13px 'Go Mono',monospace;color:#8B93A7}
.win pre{padding:18px 20px 22px;font:500 15.5px/1.75 'Go Mono',monospace;color:#D7DCE6;white-space:pre-wrap}
.win .ok{color:#3DDC84}.win .dim{color:#6B7385}.win .acc{color:#FFC21A}.win .bad{color:#FF6B6B}
.big{font:900 300px/.8 'Inter Display',sans-serif;letter-spacing:-18px;color:var(--hl);transform:translateY(-40px)}
.play{position:absolute;left:var(--px,640px);top:var(--py,300px);width:104px;height:104px;border-radius:50%;background:rgba(255,255,255,.28);
  backdrop-filter:blur(6px);border:2px solid rgba(255,255,255,.55);z-index:4;display:flex;align-items:center;justify-content:center}
.play:after{content:'';border-left:30px solid #fff;border-top:19px solid transparent;border-bottom:19px solid transparent;margin-left:8px}
footer{position:absolute;left:52px;right:52px;bottom:26px;display:flex;align-items:center;gap:28px;z-index:3;font:600 14px 'Inter',sans-serif}
footer .site{font-weight:800;font-size:16px;margin-right:auto}
footer .h{display:flex;flex-direction:column;line-height:1.15}
footer .h small{font:700 10px 'Inter',sans-serif;letter-spacing:1.5px;text-transform:uppercase;opacity:.75}

/* compositions */
.flip img.photo{transform:scaleX(-1)}
.comp-left .text{left:620px;width:610px}
.comp-left .hero{right:auto;left:10px}
.comp-left .disc{right:auto;left:-170px}
.comp-left .slash{right:auto;left:520px}
.comp-left.has-photo footer{left:auto;right:52px}
.comp-behind .disc,.comp-center .disc{right:auto;left:50%;transform:translateX(-50%);top:60px;width:720px;height:720px}
.comp-behind .hero,.comp-center .hero{right:auto;left:50%;transform:translateX(-50%);width:560px;height:600px}
.bigword{position:absolute;left:0;right:0;top:118px;text-align:center;z-index:1;white-space:nowrap;
  font:900 var(--bw)/.82 'Inter Display',sans-serif;letter-spacing:-.05em;color:var(--fg);text-shadow:0 10px 40px rgba(0,0,0,.12)}
.bigword em{font-style:normal;color:var(--hl)}
.comp-behind h1{display:none}
.comp-behind .text{top:auto;bottom:66px;width:400px}
.comp-behind .lead{font-size:22px}
.comp-behind .bar{font-size:20px;max-width:400px}
.comp-behind .script{position:static;margin:4px 0 0 2px;font-size:50px}
.comp-behind .chips,.comp-center .chips{position:absolute;right:-780px;bottom:150px;flex-direction:column;align-items:flex-end;z-index:4}
.comp-center .text{left:0;right:0;width:auto;top:104px;text-align:center}
.comp-center h1{font-size:calc(var(--ts) * .78)}
.comp-center .script{position:absolute;left:870px;top:250px;margin:0}
.comp-center .bar{position:absolute;left:52px;top:330px;max-width:330px;font-size:20px;text-align:left}
.comp-center .lead{font-size:22px}
.comp-center .chips{left:auto;right:52px;bottom:auto;top:330px}
.comp-center .hero{height:470px}
"""


def _win_line(line):
    t = esc(line)
    for k in ("ok", "dim", "acc", "bad"):
        t = t.replace(f"[{k}]", f'<span class="{k}">').replace(f"[/{k}]", "</span>")
    return t


def hero_html(spec, base):
    hero = spec.get("hero") or {}
    kind = hero.get("type")
    if kind == "photo" and hero.get("src"):
        src = data_uri(hero["src"], base)
        return f'<div class="hero"><img class="photo" src="{src}" alt=""></div>' if src else ""
    if kind == "window":
        lines = "\n".join(_win_line(l) for l in hero.get("lines", []))
        return (f'<div class="hero"><div class="win"><div class="tb"><i></i><i></i><i></i><span>{esc(hero.get("title", "terminal"))}</span></div>'
                f'<pre>{lines}</pre></div></div>')
    if kind == "number":
        return f'<div class="hero"><div class="big">{esc(hero.get("text", ""))}</div></div>'
    return ""


def build_pop_html(spec, base, brand):
    pal = dict(POP_PALETTES.get(spec.get("color") or brand.get("pop_color") or "red", POP_PALETTES["red"]))
    pal.update((brand.get("overrides", {}).get("pop") or {}))
    title = spec.get("title", "")
    n = len(title)
    ts = 112 if n <= 14 else 96 if n <= 22 else 80 if n <= 32 else 66
    script = spec.get("script")
    has_script_font = bool(brand.get("script_font_installed"))
    css = POP_CSS.replace("GRAIN", GRAIN)
    root = (f":root{{--bg:{pal['bg']};--bg2:{pal['bg2']};--fg:{pal['fg']};--hl:{pal['hl']};--bar:{pal['bar']};"
            f"--bartx:{pal['bartx']};--ts:{ts}px;--ss:{88 if has_script_font else 76}px;"
            f"--sstyle:{'normal' if has_script_font else 'italic'};--chipv:{pal['bg'] if pal['fg'] == '#FFFFFF' else '#111'}}}")
    chips = "".join(f'<div class="chip"><div class="v">{esc(i.get("value"))}</div><div class="l">{esc(i.get("label"))}</div></div>'
                    for i in (spec.get("items") or [])[:3] if i.get("value"))
    handles = brand.get("handles") or {}
    foot = "".join(f'<div class="h"><small>{lbl}</small>{esc(handles[k])}</div>'
                   for k, lbl in (("twitter", "X"), ("linkedin", "LinkedIn"), ("youtube", "YouTube")) if handles.get(k))
    pill = spec.get("pill") or "Subscribe"
    tag = spec.get("tag")
    comp = spec.get("composition") or "side"
    hero = spec.get("hero") or {}
    big = spec.get("big_word") or title
    bw = max(120, min(330, int(1200 / max(len(big), 1) / 0.56)))
    bigword = (f'<div class="bigword" style="--bw:{bw}px">{title_html(big, spec.get("highlight"))}</div>'
               if comp == "behind" else "")
    classes = " ".join(c for c in ("s-pop", "has-photo" if hero.get("type") == "photo" else "",
                                   f"comp-{comp}", "flip" if hero.get("flip") else "") if c)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{root}{css}</style></head>
<body class="{classes}">{bigword}<div class="slash"></div><div class="disc"></div><div class="shade"></div><div class="grain"></div>
{hero_html(spec, base)}
{('<div class="play" style="--px:' + ('910px;--py:455px' if (spec.get("hero") or {}).get("type") in ("window", "photo") else '640px;--py:300px') + '"></div>') if spec.get("play") else ''}
<div class="frame"><header>{logo_html(brand, base)}<div class="name">{esc(spec.get("product") or brand.get("name") or brand.get("author") or "")}</div>
<div class="pill"><i></i>{esc(pill)}</div></header></div>
<div class="text">
  {f'<div class="lead">{esc(spec.get("lead") or spec.get("kicker"))}</div>' if (spec.get("lead") or spec.get("kicker")) else ''}
  {f'<span class="script">{esc(script)}</span>' if script and spec.get("script_pos") == "above" else ''}
  <h1>{title_html(title, spec.get("highlight"))}</h1>
  {f'<span class="script">{esc(script)}</span>' if script and spec.get("script_pos") != "above" else ''}
  {f'<div class="bar">{esc(tag)}</div>' if tag else ''}
  {f'<div class="sub">{esc(spec.get("subtitle"))}</div>' if spec.get("subtitle") else ''}
  {f'<div class="chips">{chips}</div>' if chips else ''}
</div>
<footer><span class="site">{esc(spec.get("footer_left") or brand.get("website") or "")}</span>{foot}</footer>
</body></html>"""


# ---------------------------------------------------------------- SOCIAL (X / LinkedIn / blog 1:1, WhatsApp status 9:16)
SOCIAL_INK = {"red": "#E5243B", "yellow": "#C77700", "orange": "#F25C05", "magenta": "#D81B60", "blue": "#1B4DFF", "teal": "#00897B"}

SOCIAL_CSS = """
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:__W__px;height:__H__px;overflow:hidden}
body{background:#F4F0E8;color:#111;font-family:'Inter',sans-serif;-webkit-font-smoothing:antialiased;position:relative}
.grain{position:absolute;inset:0;background-image:GRAIN;opacity:.18;mix-blend-mode:multiply}
.dots{position:absolute;inset:0;background-image:radial-gradient(rgba(17,17,17,.08) 1.6px,transparent 1.6px);background-size:26px 26px;
  mask-image:linear-gradient(to bottom,#000 0%,transparent 55%)}
.disc{position:absolute;width:var(--dd);height:var(--dd);border-radius:50%;background:var(--acc);
  left:50%;transform:translateX(-50%);bottom:calc(var(--band) + var(--hh) * .04);z-index:1}
.ring{position:absolute;width:calc(var(--dd) + 44px);height:calc(var(--dd) + 44px);border-radius:50%;border:3px dashed var(--acc);opacity:.45;
  left:50%;transform:translateX(-50%);bottom:calc(var(--band) + var(--hh) * .04 - 22px);z-index:1}
header{position:absolute;left:60px;right:60px;top:var(--top);display:flex;align-items:center;gap:14px;z-index:5}
.logo{height:58px;max-width:200px;object-fit:contain}
.logo.mono{width:58px;border-radius:50%;background:#111;color:#fff;display:flex;align-items:center;justify-content:center;font:900 22px 'Inter Display',sans-serif}
.plogo{height:50px;max-width:170px;object-fit:contain;background:#fff;border-radius:12px;padding:6px 8px;box-shadow:0 4px 14px rgba(0,0,0,.10)}
.name{font:800 19px 'Inter',sans-serif;letter-spacing:3px;text-transform:uppercase}
.pill{margin-left:auto;background:var(--acc);color:#fff;border-radius:999px;padding:11px 22px;font:800 17px 'Inter',sans-serif;letter-spacing:.3px}
.text{position:absolute;left:60px;right:60px;top:calc(var(--top) + 96px);z-index:5}
.lead{font:700 34px 'Inter',sans-serif;letter-spacing:-.4px;color:#333}
h1{font:900 var(--ts)/1.04 'Inter Display',sans-serif;letter-spacing:-.05em;text-wrap:balance;margin-top:14px}
h1 em{font-style:normal;color:#fff;background:var(--acc);padding:0 .1em .02em;border-radius:.06em;box-decoration-break:clone;-webkit-box-decoration-break:clone}
.script{display:block;font:400 var(--ss)/1 'Kaushan Script','Yellowtail','Permanent Marker','EB Garamond',serif;font-style:var(--sstyle);
  color:var(--acc);transform:rotate(-4deg);transform-origin:left;margin:30px 0 0 6px}
.bar{display:inline-block;margin-top:22px;background:#111;color:#fff;padding:14px 24px 15px;font:600 30px/1.18 'Inter',sans-serif;
  letter-spacing:-.3px;max-width:100%;text-wrap:balance}
.hero{position:absolute;left:0;right:0;bottom:var(--band);height:var(--hh);display:flex;justify-content:center;align-items:flex-end;z-index:3}
.hero img{max-height:100%;max-width:92%;object-fit:contain;object-position:bottom;filter:drop-shadow(0 24px 30px rgba(0,0,0,.22))}
.flip .hero img{transform:scaleX(-1)}
.hero .win{width:86%;background:#0E1117;border-radius:20px;transform:rotate(-3deg) translateY(-60px);box-shadow:0 40px 80px rgba(0,0,0,.30);overflow:hidden}
.win .tb{height:46px;display:flex;align-items:center;gap:9px;padding:0 16px;background:#1A1F29}
.win .tb i{width:14px;height:14px;border-radius:50%;background:#FF5F57}.win .tb i:nth-child(2){background:#FEBC2E}.win .tb i:nth-child(3){background:#28C840}
.win .tb span{margin-left:10px;font:500 16px 'Go Mono',monospace;color:#8B93A7}
.win pre{padding:22px 26px 26px;font:500 21px/1.7 'Go Mono',monospace;color:#D7DCE6;white-space:pre-wrap}
.win .ok{color:#3DDC84}.win .dim{color:#6B7385}.win .acc{color:#FFC21A}.win .bad{color:#FF6B6B}
.hero .big{font:900 calc(__W__px * .42)/.8 'Inter Display',sans-serif;letter-spacing:-.06em;color:#111;margin-bottom:60px}
.bigword{position:absolute;left:-20px;right:-20px;text-align:center;bottom:calc(var(--band) + var(--hh) * .52);z-index:2;white-space:nowrap;
  font:900 var(--bw)/.8 'Inter Display',sans-serif;letter-spacing:-.06em;color:var(--acc)}
.chip{position:absolute;z-index:6;background:#fff;border-radius:18px;padding:16px 20px 14px;box-shadow:0 14px 30px rgba(0,0,0,.16);min-width:150px}
.chip .v{font:900 46px/1 'Inter Display',sans-serif;color:var(--acc);letter-spacing:-1px}
.chip .l{font:600 16px/1.25 'Inter',sans-serif;color:#444;margin-top:6px;max-width:190px}
.chip.c1{left:48px;bottom:calc(var(--band) + var(--hh) * .48);transform:rotate(-5deg)}
.chip.c2{right:48px;bottom:calc(var(--band) + var(--hh) * .30);transform:rotate(4deg)}
.chip.c3{left:70px;bottom:calc(var(--band) + var(--hh) * .12);transform:rotate(3deg)}
.comp-side .hero{justify-content:flex-end;padding-right:0}
.comp-side .hero img{max-width:70%}
.comp-side .disc,.comp-side .ring{left:auto;right:calc(__W__px * -.18);transform:none}
.comp-side .chip.c1{left:60px;bottom:calc(var(--band) + var(--hh) * .55);transform:none}
.comp-side .chip.c2{left:60px;right:auto;bottom:calc(var(--band) + var(--hh) * .33);transform:none}
.comp-side .chip.c3{left:60px;bottom:calc(var(--band) + var(--hh) * .11);transform:none}
.comp-behind .disc,.comp-behind .ring{display:none}
.has-window .disc,.has-window .ring{display:none}
.has-window .hero{align-items:center}
.has-window.comp-side .hero{justify-content:center}
.has-window .hero .win{transform:rotate(-3deg)}
.play{position:absolute;z-index:6;left:50%;bottom:calc(var(--band) + var(--hh) * .38);transform:translateX(-50%);width:120px;height:120px;border-radius:50%;
  background:rgba(17,17,17,.55);border:3px solid #fff;display:flex;align-items:center;justify-content:center}
.play:after{content:'';border-left:34px solid #fff;border-top:22px solid transparent;border-bottom:22px solid transparent;margin-left:9px}
footer{position:absolute;left:0;right:0;bottom:0;height:var(--band);background:#111;color:#fff;z-index:7;
  display:flex;align-items:flex-start;gap:30px;padding:26px 60px 0;font:600 18px 'Inter',sans-serif}
footer .site{font-weight:800;font-size:22px;margin-right:auto;padding-top:6px}
footer .h{display:flex;flex-direction:column;line-height:1.2}
footer .h small{font:700 12px 'Inter',sans-serif;letter-spacing:1.5px;text-transform:uppercase;color:var(--acc2)}
/* 1:1 (X, LinkedIn, blog): tighter type so the headline block and the hero share the square */
.f-social .text{top:calc(var(--top) + 84px)}
.f-social .lead{font-size:28px}
.f-social h1{margin-top:6px}
.f-social .script{margin-top:22px;font-size:calc(var(--ss) * .8)}
.f-social .bar{margin-top:14px;font-size:24px;padding:11px 20px 12px}
.f-social .chip{padding:12px 16px 11px;min-width:130px}
.f-social .chip .v{font-size:38px}
.f-social .chip .l{font-size:14px;max-width:170px}
.f-social.comp-behind .bigword{bottom:calc(var(--band) + var(--hh) * .40)}
.f-social.has-window .hero{height:calc(var(--hh) + 40px)}
.f-social .win pre{font-size:19px}
.f-social .play{bottom:calc(var(--band) + var(--hh) * .30);width:100px;height:100px}
"""

FORMATS = {
    "thumbnail": {"w": 1280, "h": 720},
    "social": {"w": 1080, "h": 1080, "top": 48, "band": 90, "hh": 540},
    "status": {"w": 1080, "h": 1920, "top": 150, "band": 230, "hh": 900},
}


def build_social_html(spec, base, brand, fmt):
    f = FORMATS[fmt]
    W, H = f["w"], f["h"]
    color = spec.get("color") or "red"
    acc = SOCIAL_INK.get(color, "#E5243B")
    acc2 = POP_PALETTES.get(color, POP_PALETTES["red"])["bg"]
    title = spec.get("title", "")
    n = len(title)
    ts = 150 if n <= 14 else 128 if n <= 22 else 108 if n <= 32 else 92
    if fmt == "status":
        ts = int(ts * 1.08)
    elif fmt == "social":
        ts = int(ts * 0.78)
    comp = spec.get("composition") or "center"
    hero = spec.get("hero") or {}
    has_script_font = bool(brand.get("script_font_installed"))
    big = spec.get("big_word") or ""
    bw = max(160, min(int(W * 0.5), int(W * 1.05 / max(len(big), 1) / 0.55))) if big else 0
    dd = min(int(W * 0.9), int(f["hh"] * 1.05))
    root = (f":root{{--dd:{dd}px;--acc:{acc};--acc2:{acc2};--ts:{ts}px;--ss:{84 if has_script_font else 70}px;"
            f"--sstyle:{'normal' if has_script_font else 'italic'};--top:{f['top']}px;--band:{f['band']}px;--hh:{f['hh']}px;--bw:{bw}px}}")
    css = SOCIAL_CSS.replace("GRAIN", GRAIN).replace("__W__", str(W)).replace("__H__", str(H))
    kind = hero.get("type")
    if kind == "photo" and hero.get("src"):
        src = data_uri(hero["src"], base)
        hero_html_ = f'<div class="hero"><img src="{src}" alt=""></div>' if src else ""
    elif kind == "window":
        lines = "\n".join(_win_line(l) for l in hero.get("lines", []))
        hero_html_ = (f'<div class="hero"><div class="win"><div class="tb"><i></i><i></i><i></i><span>{esc(hero.get("title", "terminal"))}</span></div>'
                      f'<pre>{lines}</pre></div></div>')
    elif kind == "number":
        hero_html_ = f'<div class="hero"><div class="big">{esc(hero.get("text", ""))}</div></div>'
    else:
        hero_html_ = ""
    chips = "".join(f'<div class="chip c{i+1}"><div class="v">{esc(it.get("value"))}</div><div class="l">{esc(it.get("label"))}</div></div>'
                    for i, it in enumerate((spec.get("items") or [])[:3]) if it.get("value"))
    handles = brand.get("handles") or {}
    foot = "".join(f'<div class="h"><small>{lbl}</small>{esc(handles[k])}</div>'
                   for k, lbl in (("twitter", "X"), ("linkedin", "LinkedIn"), ("youtube", "YouTube")) if handles.get(k))
    script = spec.get("script")
    tag = spec.get("tag")
    classes = " ".join(c for c in (f"s-social f-{fmt}", f"comp-{comp}", "flip" if hero.get("flip") else "",
                                   "has-window" if kind == "window" else "") if c)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{root}{css}</style></head>
<body class="{classes}"><div class="dots"></div><div class="grain"></div>
<div class="ring"></div><div class="disc"></div>
{f'<div class="bigword">{title_html(big, spec.get("highlight"))}</div>' if comp == "behind" and big else ''}
{hero_html_}{chips}{'<div class="play"></div>' if spec.get("play") else ''}
<header>{logo_html(brand, base)}<div class="name">{esc(spec.get("product") or brand.get("name") or "")}</div>
{f'<div class="pill">{esc(spec.get("pill"))}</div>' if spec.get("pill") else ''}</header>
<div class="text">
  {f'<div class="lead">{esc(spec.get("lead") or spec.get("kicker"))}</div>' if (spec.get("lead") or spec.get("kicker")) else ''}
  <h1>{title_html(title, spec.get("highlight"))}</h1>
  {f'<span class="script">{esc(script)}</span>' if script else ''}
  {f'<div class="bar">{esc(tag)}</div>' if tag else ''}
</div>
<footer><span class="site">{esc(spec.get("footer_left") or brand.get("website") or "")}</span>{foot}</footer>
</body></html>"""


def decorations(style, spec):
    if style == "aurora":
        return '<div class="layer"><div class="blob b1"></div><div class="blob b2"></div><div class="blob b3"></div></div><div class="layer grain"></div>'
    if style == "brutal":
        st = spec.get("sticker") if spec.get("layout", "flow") in ("flow", "stats") else None
        return '<div class="layer dots"></div>' + (f'<div class="sticker">{esc(st)}</div>' if st else "")
    if style == "noir":
        ghost = spec.get("ghost") or ""
        return (f'<div class="layer spot"></div><div class="ghost">{esc(ghost)}</div>'
                '<div class="layer grain"></div><div class="rule"></div>')
    return ""


def build_html(spec, base, style_override=None):
    brand = load_brand(spec)
    style = style_override or spec.get("style") or brand.get("style") or "aurora"
    if style not in STYLES:
        sys.exit(f"Unknown style {style!r}; choose from {', '.join(STYLES)}")
    if style == "pop":
        return build_pop_html(spec, base, brand)
    layout = spec.get("layout", "flow")
    split = layout in ("features", "compare")
    css = BASE_CSS + STYLE_CSS[style].replace("GRAIN", GRAIN)
    for k, v in (brand.get("overrides", {}).get(style) or {}).items():
        css = css.replace(k, v)  # optional colour swaps, e.g. {"#FF6A3D": "#00E0B8"}

    text = ('<section class="text">'
            + (f'<div class="kicker">{esc(spec.get("kicker") or spec.get("eyebrow"))}</div>' if (spec.get("kicker") or spec.get("eyebrow")) else "")
            + f'<h1>{title_html(spec.get("title", ""), spec.get("highlight"))}</h1>'
            + (f'<p class="sub">{esc(spec.get("subtitle"))}</p>' if spec.get("subtitle") else "")
            + "</section>")
    pill = spec.get("pill")
    foot_l = spec.get("footer_left") or brand.get("website") or ""
    foot_r = spec.get("footer_right") or (brand.get("handles") or {}).get("twitter") or brand.get("author") or ""
    name = spec.get("product") or brand.get("name") or ""
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head>
<body class="s-{style}">{decorations(style, spec)}
<div class="frame">
  <header>{logo_html(brand, base)}<div class="name">{esc(name)}</div>{f'<div class="pill">{esc(pill)}</div>' if pill else ''}</header>
  <main class="{'split' if split else 'band'}">{text}<section class="viz">{viz_html(spec)}</section></main>
  <footer><span class="link">{esc(foot_l)}</span><span>{esc(foot_r)}</span></footer>
</div></body></html>"""


def find_chrome():
    for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome"):
        if shutil.which(n):
            return shutil.which(n)
    sys.exit("No Chrome/Chromium on PATH; open the .html in a browser and screenshot it at 1280x720.")


def shoot(html, out, w, h, scale):
    html_path = out.with_suffix(".html")
    html_path.write_text(html)
    cmd = [find_chrome(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
           f"--force-device-scale-factor={scale}", f"--window-size={w},{h}", "--virtual-time-budget=3000",
           f"--screenshot={out}", html_path.as_uri()]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
    if not out.exists():
        sys.exit(f"Render failed:\n{r.stderr[-2000:]}")
    return out


def merged(spec, fmt):
    """Base spec plus the per-format overrides in spec[fmt] (e.g. a different composition)."""
    s = {k: v for k, v in spec.items() if k not in FORMATS}
    s.update(spec.get(fmt) or {})
    return s


COUNTER_CSS = """<style>.pg{position:absolute;right:60px;bottom:calc(var(--band) + 24px);z-index:8;background:#111;color:#fff;
font:800 18px 'Inter',sans-serif;letter-spacing:1px;padding:8px 14px;border-radius:999px}
.swipe{position:absolute;right:60px;top:calc(var(--top) + 8px);z-index:8;font:800 16px 'Inter',sans-serif;letter-spacing:2px;
text-transform:uppercase;color:var(--acc)}</style>"""


def render_carousel(spec, base, outdir):
    """LinkedIn document carousel: one 1080x1080 (1:1) social-style slide per entry, plus a PDF."""
    from PIL import Image
    slides = spec.get("slides") or []
    if not slides:
        sys.exit("carousel.json needs a non-empty 'slides' list")
    common = {k: v for k, v in spec.items() if k != "slides"}
    pngs = []
    for i, sl in enumerate(slides, 1):
        sp = dict(common)
        sp.update(sl)
        sp.setdefault("pill", None)
        html_ = build_social_html(sp, base, load_brand(sp), "social")
        extra = f'<div class="pg">{i}/{len(slides)}</div>' + ('<div class="swipe">Swipe</div>' if i == 1 else "")
        html_ = html_.replace("</head>", COUNTER_CSS + "</head>").replace("</body>", extra + "</body>")
        dims = FORMATS["social"]
        pngs.append(shoot(html_, outdir / f"slide-{i:02d}.png", dims["w"], dims["h"], 1))
    imgs = [Image.open(p).convert("RGB") for p in pngs]
    pdf = outdir / "carousel.pdf"
    imgs[0].save(pdf, save_all=True, append_images=imgs[1:], resolution=144)
    for p in pngs:
        print(p)
    print(pdf)


# ---------------------------------------------------------------- YouTube thumbnail: styles and rounded frame
# The styles offered in the picker before a YouTube thumbnail is rendered (SKILL.md step 3).
THUMB_STYLES = {
    "side":   {"label": "Side", "about": "Headline left, character right, chips under the title. The everyday default."},
    "left":   {"label": "Left", "about": "Mirror of Side: character left, headline right. Use after a Side post."},
    "behind": {"label": "Behind", "about": "One huge word or version behind the character (big_word, else the title). Releases, milestones."},
    "center": {"label": "Center", "about": "Character in the middle, headline across the top. Celebrations, character-led messages."},
    "window": {"label": "Window", "about": "An app or terminal window with real commands as the hero. Demos, tutorials."},
    "number": {"label": "Number", "about": "One giant number as the hero (number key). A stat or result carries the post."},
}

FRAME_DEFAULT = {"inset": 28, "radius": 44, "color": "#111111"}


def apply_thumb_style(spec, name):
    """Return the thumbnail spec rendered in one of THUMB_STYLES."""
    if name not in THUMB_STYLES:
        sys.exit(f"unknown thumbnail style {name!r}; choose one of: {', '.join(THUMB_STYLES)}")
    s = dict(spec)
    if name in ("side", "left", "behind", "center"):
        s["composition"] = name
        hero = s.get("hero") or {}
        if name == "left" and hero.get("type") == "photo":
            s["hero"] = dict(hero, flip=not hero.get("flip"))  # face the headline
        if name == "behind":
            s.setdefault("big_word", s.get("title", ""))
    elif name == "window":
        win = s.get("window") or (s.get("hero") if (s.get("hero") or {}).get("type") == "window" else None)
        if not win or not win.get("lines"):
            return None
        s["hero"] = dict(win, type="window")
        s["composition"] = "side"
    elif name == "number":
        num = s.get("number") or ((s.get("hero") or {}).get("text") if (s.get("hero") or {}).get("type") == "number" else None)
        if not num:
            return None
        s["hero"] = {"type": "number", "text": str(num)}
        s["composition"] = "side"
    return s


def thumb_spec(spec, style=None):
    """Thumbnail spec: per-format overrides, then the chosen style (CLI > spec["thumbnail_style"])."""
    sp = merged(spec, "thumbnail")
    name = style or sp.get("thumbnail_style")
    if name:
        styled = apply_thumb_style(sp, name)
        if styled is None:
            sys.exit(f"thumbnail style {name!r} needs a '{name}' key in card.json "
                     + ("(window: {title, lines})" if name == "window" else "(number: \"100K\")"))
        sp = styled
    return sp


def frame_thumbnail(png, spec, brand):
    """16:9 YouTube thumbnail with the artwork inset in a rounded-corner frame (never edge to edge).

    `frame` in card.json (or `thumbnail_frame` in brand.json): {"inset": px, "radius": px, "color": "#hex"}
    at 1280x720; false turns the frame off. The artwork is scaled to cover the inner 16:9-ish box."""
    from PIL import Image, ImageDraw
    cfg = spec.get("frame", brand.get("thumbnail_frame"))
    if cfg is False:
        im = Image.open(png).convert("RGB").resize((1280, 720), Image.LANCZOS)
        im.save(png)
        return png
    f = dict(FRAME_DEFAULT, **(cfg if isinstance(cfg, dict) else {}))
    art = Image.open(png).convert("RGB")
    k = art.width / 1280  # 1 at the default 1x render; scales the frame if rendered larger
    W2, H2, ins, rad = int(1280 * k), int(720 * k), int(f["inset"] * k), int(f["radius"] * k)
    iw, ih = W2 - 2 * ins, H2 - 2 * ins
    sc = max(iw / art.width, ih / art.height)
    art = art.resize((round(art.width * sc), round(art.height * sc)), Image.LANCZOS)
    x0, y0 = (art.width - iw) // 2, (art.height - ih) // 2
    art = art.crop((x0, y0, x0 + iw, y0 + ih))
    mask = Image.new("L", (iw, ih), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, iw - 1, ih - 1), radius=rad, fill=255)
    canvas = Image.new("RGB", (W2, H2), f["color"])
    canvas.paste(art, (ins, ins), mask)
    canvas.resize((1280, 720), Image.LANCZOS).save(png)
    return png


def render_thumbnail(spec, base, out, style=None):
    sp = thumb_spec(spec, style)
    brand = load_brand(sp)
    png = shoot(build_pop_html(sp, base, brand), out, 1280, 720, 1)
    frame_thumbnail(png, sp, brand)
    from PIL import Image  # YouTube wants JPG/PNG under 2 MB at 1280x720
    Image.open(png).convert("RGB").save(png.with_suffix(".jpg"), quality=92)
    return png


def render_thumbnail_options(spec, base, outdir):
    """One framed thumbnail per available style plus a labelled contact sheet, for the style picker."""
    from PIL import Image, ImageDraw, ImageFont
    od = outdir / "thumbnail-options"
    od.mkdir(parents=True, exist_ok=True)
    made = []
    for name in THUMB_STYLES:
        if apply_thumb_style(merged(spec, "thumbnail"), name) is None:
            print(f"skipped {name}: add a '{name}' key to card.json to offer it", file=sys.stderr)
            continue
        made.append((name, render_thumbnail(spec, base, od / f"{name}.png", name)))
    cols, tw, th, lab, gap = 2, 640, 360, 44, 24
    rows = (len(made) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * gap, rows * (th + lab) + (rows + 1) * gap), "white")
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", 26)
    except OSError:
        font = ImageFont.load_default()
    for i, (name, p) in enumerate(made):
        x, y = gap + (i % cols) * (tw + gap), gap + (i // cols) * (th + lab + gap)
        d.text((x + 4, y + 6), f"{i + 1}. {THUMB_STYLES[name]['label']}", fill="#111111", font=font)
        sheet.paste(Image.open(p).convert("RGB").resize((tw, th), Image.LANCZOS), (x, y + lab))
    sheet_path = outdir / "thumbnail-options.png"
    sheet.save(sheet_path)
    for name, p in made:
        print(f"{name}\t{p.with_suffix('.jpg')}")
    print(sheet_path)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    args = sys.argv[1:]
    if "--list-thumbnail-styles" in args:
        print(json.dumps(THUMB_STYLES, indent=2))
        return
    spec_path = Path(args[0]).resolve()
    spec = json.loads(spec_path.read_text())
    base = spec_path.parent
    style = args[args.index("--style") + 1] if "--style" in args else None
    fmt = args[args.index("--format") + 1] if "--format" in args else None
    tstyle = args[args.index("--thumbnail-style") + 1] if "--thumbnail-style" in args else None
    if tstyle and tstyle not in THUMB_STYLES:
        sys.exit(f"unknown thumbnail style {tstyle!r}; choose one of: {', '.join(THUMB_STYLES)}")
    if "--thumbnail-options" in args:
        outdir = Path(args[args.index("--outdir") + 1]).resolve() if "--outdir" in args else base
        outdir.mkdir(parents=True, exist_ok=True)
        render_thumbnail_options(spec, base, outdir)
        return
    if fmt is None and "--all" not in args and "--carousel" not in args:
        out = Path(args[args.index("--out") + 1]).resolve() if "--out" in args else spec_path.with_suffix(".png")
        print(shoot(build_html(spec, base, style), out, W, H, 2))
        return
    if "--carousel" in args:
        outdir = Path(args[args.index("--outdir") + 1]).resolve() if "--outdir" in args else base
        outdir.mkdir(parents=True, exist_ok=True)
        render_carousel(spec, base, outdir)
        return
    fmts = ["thumbnail", "social", "status"] if ("--all" in args or fmt == "all") else [fmt]
    outdir = Path(args[args.index("--outdir") + 1]).resolve() if "--outdir" in args else base
    outdir.mkdir(parents=True, exist_ok=True)
    for f in fmts:
        if f == "thumbnail":
            print(render_thumbnail(spec, base, outdir / "thumbnail.png", tstyle))
            continue
        sp = merged(spec, f)
        dims = FORMATS[f]
        print(shoot(build_social_html(sp, base, load_brand(sp), f), outdir / f"{f}.png", dims["w"], dims["h"], 1))

if __name__ == "__main__":
    main()
