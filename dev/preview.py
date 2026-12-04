#!/usr/bin/env python3
"""Render every example with the skill as it is in this repo, and build one
contact sheet to eyeball after a design change.

    python3 dev/preview.py            # uses your real brand config (logo, handles)
    python3 dev/preview.py --example  # uses the example config (what other users see)

Output: build/preview/<example>/... and build/preview/sheet.png (git-ignored).
Then the YouTube thumbnail style options (the picker) and three stills and the scene contact sheet from examples/animation.json (animate.py; needs Playwright).
"""
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
RENDER = REPO / "skill" / "scripts" / "render_card.py"
OUT = REPO / "build" / "preview"


def main():
    env = dict(os.environ)
    if "--example" in sys.argv:
        env["SOCIAL_POST_CONFIG"] = str(REPO / "skill" / "assets" / "brand.example.json")
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for name in ("side", "behind", "window"):
        d = OUT / name
        d.mkdir(exist_ok=True)
        subprocess.run([sys.executable, str(RENDER), str(REPO / "examples" / f"{name}.json"), "--all", "--outdir", str(d)],
                       check=True, env=env, capture_output=True)
        rows.append([d / "thumbnail.png", d / "social.png", d / "status.png"])
    cd = OUT / "carousel"
    cd.mkdir(exist_ok=True)
    subprocess.run([sys.executable, str(RENDER), str(REPO / "examples" / "carousel.json"), "--carousel", "--outdir", str(cd)],
                   check=True, env=env, capture_output=True)
    rows.append(sorted(cd.glob("slide-*.png")))
    td = OUT / "thumbnail-styles"
    td.mkdir(exist_ok=True)
    subprocess.run([sys.executable, str(RENDER), str(REPO / "examples" / "side.json"), "--thumbnail-options", "--outdir", str(td)],
                   check=True, env=env, capture_output=True)
    opts = sorted((td / "thumbnail-options").glob("*.png"))
    rows += [opts[i:i + 3] for i in range(0, len(opts), 3)]
    ad = OUT / "animation"
    ad.mkdir(exist_ok=True)
    stills = []
    for t, size in ((1.5, "16:9"), (4.2, "16:9"), (4.2, "9:16")):
        f = ad / f"{size.replace(':', 'x')}-{t}.png"
        r = subprocess.run([sys.executable, str(REPO / "skill" / "scripts" / "animate.py"), str(REPO / "examples" / "animation.json"),
                            "--still", str(t), "--size", size, "--out", str(f)], env=env, capture_output=True, text=True)
        if r.returncode == 0:
            stills.append(f)
        else:
            print("animation preview skipped:", (r.stderr or r.stdout).strip().splitlines()[-1:])
    if stills:
        rows.append(stills)
    cs = ad / "contact-sheet.png"
    r = subprocess.run([sys.executable, str(REPO / "skill" / "scripts" / "animate.py"), str(REPO / "examples" / "animation.json"),
                        "--contact-sheet", "--out", str(cs)], env=env, capture_output=True, text=True)
    if r.returncode == 0:
        rows.append([cs])

    sd = OUT / "showcase"
    sd.mkdir(exist_ok=True)
    shots = []
    for t, size in ((5.5, "16:9"), (10.8, "16:9"), (10.8, "9:16")):
        f = sd / f"{size.replace(':', 'x')}-{t}.png"
        r = subprocess.run([sys.executable, str(REPO / "skill" / "scripts" / "animate.py"), str(REPO / "examples" / "showcase.json"),
                            "--still", str(t), "--size", size, "--out", str(f)], env=env, capture_output=True, text=True)
        if r.returncode == 0:
            shots.append(f)
        else:
            print("showcase preview skipped:", (r.stderr or r.stdout).strip().splitlines()[-1:])
    if shots:
        rows.append(shots)

    from PIL import Image
    H = 540
    built = []
    for row in rows:
        ims = []
        for p in row:
            im = Image.open(p).convert("RGB")
            h = H // 2 if im.width > im.height else H
            ims.append(im.resize((int(im.width * h / im.height), h)))
        r = Image.new("RGB", (sum(i.width for i in ims) + 20 * (len(ims) - 1), H), "white")
        x = 0
        for i in ims:
            r.paste(i, (x, 0))
            x += i.width + 20
        built.append(r)
    sheet = Image.new("RGB", (max(r.width for r in built), sum(r.height for r in built) + 20 * (len(built) - 1)), "white")
    y = 0
    for r in built:
        sheet.paste(r, (0, y))
        y += r.height + 20
    sheet.save(OUT / "sheet.png")
    print(OUT / "sheet.png")


if __name__ == "__main__":
    main()
