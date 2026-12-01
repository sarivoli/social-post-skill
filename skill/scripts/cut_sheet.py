#!/usr/bin/env python3
"""Cut a character expression sheet (grid of poses on a white background) into
transparent PNG cut-outs, one per pose.

    python3 cut_sheet.py sheet.png --out DIR --name dev --poses smile,celebrate,thinking,... [--scale 3]

Finds the panels from the white gutters, removes the white background by
flood-filling from each panel's border (white inside the character, like eyes
or a shirt, is kept because the ink outline encloses it), trims, and upscales.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

WHITE = 232  # a pixel brighter than this on all channels counts as background


def spans(profile, min_gap):
    """Return (start, end) runs where profile is True (content), merging gaps < min_gap."""
    runs, start = [], None
    for i, v in enumerate(profile + [False]):
        if v and start is None:
            start = i
        elif not v and start is not None:
            runs.append([start, i])
            start = None
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] < min_gap:
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    return [r for r in merged if r[1] - r[0] > 20]


def content_profile(im, axis):
    g = im.convert("L").point(lambda p: 255 if p < WHITE else 0)
    w, h = g.size
    px = g.load()
    if axis == 0:  # columns
        return [any(px[x, y] for y in range(0, h, 2)) for x in range(w)]
    return [any(px[x, y] for x in range(0, w, 2)) for y in range(h)]


def waist_crop(cell):
    """Crop the bottom to the waist cut line, so white clothing never touches a seeded edge."""
    g = cell.convert("L")
    w, h = g.size
    px = g.load()
    last = h
    for y in range(h - 1, h // 2, -1):
        filled = sum(1 for x in range(0, w, 3) if px[x, y] < WHITE) / (w / 3)
        if filled > 0.25:
            last = y + 1
            break
    # trim a few more rows so the cut runs through solid clothing, not the hem
    last = max(h // 2, last - max(4, h // 60))
    return cell.crop((0, 0, w, last))


def largest_component(mask):
    """Keep only the biggest opaque blob (drops slivers from neighbouring panels)."""
    small = mask.resize((mask.width // 3, mask.height // 3)).point(lambda a: 255 if a > 128 else 0)
    w, h = small.size
    px = small.load()
    label = 1
    for y in range(h):
        for x in range(w):
            if px[x, y] == 255 and label < 255:
                ImageDraw.floodfill(small, (x, y), label)
                label += 1
    counts = {c: n for n, c in small.getcolors(256) if c not in (0,)}
    if not counts:
        return mask
    keep = max(counts, key=counts.get)
    big = small.point(lambda v: 255 if v == keep else 0).resize(mask.size).filter(ImageFilter.MaxFilter(5))
    return Image.composite(mask, Image.new("L", mask.size, 0), big)


def cut(cell):
    rgb = waist_crop(cell).convert("RGB")
    key = (255, 0, 255)
    flood = rgb.copy()
    w, h = flood.size
    seeds = [(x, 0) for x in range(0, w, 6)] + [(0, y) for y in range(0, h, 6)] + [(w - 1, y) for y in range(0, h, 6)]
    for xy in seeds:  # top, left, right only; the bottom edge is the waist cut
        if min(flood.getpixel(xy)) >= WHITE:
            ImageDraw.floodfill(flood, xy, key, thresh=40)
    mask = Image.new("L", (w, h), 255)
    fp, mp = flood.load(), mask.load()
    for y in range(h):
        for x in range(w):
            if fp[x, y] == key:
                mp[x, y] = 0
    # bottom band: inside the body's outer span, a transparent run that starts at the
    # bottom edge is a leak into light clothing; make it opaque again
    band = int(h * 0.12)
    mp = mask.load()
    for x in range(w):
        if mp[x, h - 1] == 0:
            left = any(mp[i, h - 1] for i in range(0, x))
            right = any(mp[i, h - 1] for i in range(x + 1, w))
            if left and right:
                for y in range(h - 1, h - 1 - band, -1):
                    if mp[x, y]:
                        break
                    mp[x, y] = 255
    mask = mask.filter(ImageFilter.MinFilter(3))  # drop the white fringe
    mask = largest_component(mask).filter(ImageFilter.GaussianBlur(0.6))
    out = rgb.convert("RGBA")
    out.putalpha(mask)
    bbox = mask.point(lambda a: 255 if a > 20 else 0).getbbox()
    return out.crop(bbox) if bbox else out


def main():
    a = sys.argv[1:]
    sheet = Image.open(a[0])
    out = Path(a[a.index("--out") + 1]).expanduser()
    name = a[a.index("--name") + 1]
    poses = a[a.index("--poses") + 1].split(",")
    scale = float(a[a.index("--scale") + 1]) if "--scale" in a else 3.0
    out.mkdir(parents=True, exist_ok=True)
    gap = max(8, sheet.width // 80)
    cols = spans(content_profile(sheet, 0), gap)
    rows = spans(content_profile(sheet, 1), gap)
    if len(cols) * len(rows) != len(poses):
        # fall back to an even grid sized from the pose count
        n = int(round(len(poses) ** 0.5))
        cw, ch = sheet.width / n, sheet.height / n
        cols = [[int(i * cw), int((i + 1) * cw)] for i in range(n)]
        rows = [[int(i * ch), int((i + 1) * ch)] for i in range(n)]
        print(f"gutters unclear; using an even {n}x{n} grid")
    i = 0
    for r in rows:
        for c in cols:
            if i >= len(poses):
                break
            pad = gap // 2
            box = (max(c[0] - pad, 0), max(r[0] - pad, 0), min(c[1] + pad, sheet.width), min(r[1] + pad, sheet.height))
            piece = cut(sheet.crop(box))
            piece = piece.resize((int(piece.width * scale), int(piece.height * scale)), Image.LANCZOS)
            piece = piece.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
            dest = out / f"{name}-{poses[i]}.png"
            piece.save(dest)
            print(dest, piece.size)
            i += 1


if __name__ == "__main__":
    main()
