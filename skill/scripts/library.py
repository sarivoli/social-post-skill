#!/usr/bin/env python3
"""Asset library for social posts: logos, photos of the creator, product logos, characters.

Library root: brand config -> "library" (default ~/social-posts/library).

    python3 library.py init                         # create folders + README
    python3 library.py scan                         # register new files, detect size/transparency
    python3 library.py list [--kind photo]          # show what is there
    python3 library.py pick --kind photo [--tags happy,pointing] [--project sdlc-ai-toolkit] [--transparent]
    python3 library.py use <id> --post <package-dir> # record that a post used an asset
    python3 library.py tag <id> happy,pointing       # add tags
    python3 library.py meta <id> license=CC0 source=https://...

Kinds (by folder): logo (logos/creator), product (logos/products/<project>/),
photo (photos/), character (characters/), background (backgrounds/).
`pick` returns the least recently used asset that matches, so consecutive posts
look different. Every asset records its license and source.
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sp_config import load_config  # noqa: E402

BRAND = load_config()
ROOT = Path(BRAND.get("library") or "~/social-posts/library").expanduser()
MANIFEST = ROOT / "library.json"
EXTS = {".png", ".jpg", ".jpeg", ".webp", ".svg"}
FOLDERS = {
    "logos/creator": "logo",
    "logos/products": "product",
    "photos": "photo",
    "characters": "character",
    "posters": "poster",
    "backgrounds": "background",
}

README = """# Social post asset library

Drop files into these folders; then ask Claude to "scan the library" (or run
`python3 ~/.claude/skills/social-post/scripts/library.py scan`).

- logos/creator/          your personal brand logo(s). Name variants clearly:
                          logo-dark.png (for light backgrounds), logo-light.png
                          (for dark backgrounds), logo-mark.svg (icon only).
- logos/products/<slug>/  one folder per product/tool, e.g. logos/products/ticket360/logo.png.
                          <slug> = the repo or product name in lowercase-with-dashes.
- photos/                 photos of you. Best: PNG with the background removed
                          (cut-out), at least 1200 px tall, varied poses and moods.
                          Name with a hint, e.g. pointing-smile.png, thinking-laptop.png,
                          arms-crossed-serious.png, celebrating.png. Tags come from the name.
- characters/             cartoon / illustrated characters you own or that have a
                          free commercial licence (CC0, unDraw, Open Peeps...). Add
                          license + source with `library.py meta`.
- posters/                finished artwork for a product (comic posters, release
                          art). Used as an extra image in X/LinkedIn posts and in
                          the blog body for that product, and as the style
                          reference when making new art for it. Name starts with
                          the product slug: ticket360-launch-comic.png.
- backgrounds/            optional textures or scenes.

library.json is the index (tags, licence, source, size, transparency, when each
asset was last used). Keep this folder in a synced drive (Google Drive, Dropbox,
OneDrive) if you want it on several machines, and point "library" in ~/.config/social-post/brand.json at it.
"""


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def load():
    return json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {"assets": {}}


def save(m):
    MANIFEST.write_text(json.dumps(m, indent=2, ensure_ascii=False))


def kind_of(rel):
    for folder, kind in FOLDERS.items():
        if rel.startswith(folder + "/"):
            return kind
    return None


def inspect(path):
    info = {"width": None, "height": None, "transparent": False}
    if path.suffix.lower() == ".svg":
        info["transparent"] = True
        return info
    try:
        from PIL import Image
        with Image.open(path) as im:
            info["width"], info["height"] = im.size
            if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
                # a real cut-out has a mostly transparent border, not just a few clear pixels
                alpha = im.convert("RGBA").getchannel("A")
                w, h = alpha.size
                px = alpha.load()
                step = max(1, min(w, h) // 200)
                border = [px[x, 0] for x in range(0, w, step)] + [px[0, y] for y in range(0, h, step)] + \
                         [px[w - 1, y] for y in range(0, h, step)]  # top, left, right (bottom may be cropped body)
                clear = sum(1 for a in border if a < 128) / max(len(border), 1)
                info["transparent"] = clear >= 0.6
                info["border_clear"] = round(clear, 2)
    except Exception as e:  # unreadable image: keep the entry, flag it
        info["error"] = str(e)
    return info


def cmd_init():
    for folder in FOLDERS:
        (ROOT / folder).mkdir(parents=True, exist_ok=True)
    (ROOT / "README.md").write_text(README)
    if not MANIFEST.exists():
        save({"assets": {}})
    print(ROOT)


def cmd_scan():
    m = load()
    seen = set()
    added = 0
    for p in sorted(ROOT.rglob("*")):
        if p.suffix.lower() not in EXTS or not p.is_file():
            continue
        rel = p.relative_to(ROOT).as_posix()
        if "/_source/" in "/" + rel:
            continue  # master sheets and originals, not picked directly
        kind = kind_of(rel)
        if not kind:
            continue
        seen.add(rel)
        entry = m["assets"].get(rel)
        if not entry:
            tags = [t for t in p.stem.lower().replace("_", "-").split("-") if t and not t.isdigit()]
            entry = {"kind": kind, "tags": tags, "license": "own" if kind in ("logo", "photo", "product") else None,
                     "source": None, "added": now(), "last_used": None, "used_in": []}
            if kind == "product":
                entry["project"] = rel.split("/")[2] if rel.count("/") >= 3 else None
            if kind == "poster":
                entry["project"] = None  # set with: library.py meta <id> project=<slug>
            m["assets"][rel] = entry
            added += 1
        entry.update(inspect(p))
    for rel in list(m["assets"]):
        if rel not in seen:
            m["assets"][rel]["missing"] = True
    save(m)
    print(f"{len(seen)} assets, {added} new")
    for rel, e in m["assets"].items():
        h, w = e.get("height") or 0, e.get("width") or 0
        if e["kind"] == "photo" and e.get("transparent") and h < 1200:
            print(f"  low-res cut-out ({w}x{h}); looks soft as a large hero, fine as an avatar: {rel}")
        if e["kind"] == "photo" and not e.get("transparent") and "avatar" not in e.get("tags", []):
            print(f"  has a background; not usable as a pop cut-out until the background is removed: {rel}")
        if e["kind"] in ("logo", "product") and max(h, w) < 256:
            print(f"  small logo ({w}x{h}); only for tiny placements: {rel}")
    for rel, e in m["assets"].items():
        if e["kind"] == "character" and not e.get("license"):
            print(f"  needs license/source: {rel}")


def cmd_list(args):
    kind = args[args.index("--kind") + 1] if "--kind" in args else None
    for rel, e in load()["assets"].items():
        if kind and e["kind"] != kind:
            continue
        flag = "T" if e.get("transparent") else "-"
        print(f"{e['kind']:<10} {flag} {e.get('width')}x{e.get('height')}  used {len(e.get('used_in', []))}x  "
              f"{rel}  [{', '.join(e.get('tags', []))}]  {e.get('license') or 'NO LICENSE'}")


def cmd_pick(args):
    kind = args[args.index("--kind") + 1]
    tags = set(args[args.index("--tags") + 1].split(",")) if "--tags" in args else set()
    project = args[args.index("--project") + 1] if "--project" in args else None
    need_alpha = "--transparent" in args
    cands = []
    for rel, e in load()["assets"].items():
        if e["kind"] != kind or e.get("missing") or e.get("error"):
            continue
        if kind == "character" and not e.get("license"):
            continue  # never use an asset without a known licence
        if project and e.get("project") and e["project"] != project:
            continue
        if need_alpha and not e.get("transparent"):
            continue
        score = len(tags & set(e.get("tags", [])))
        cands.append((-score, e.get("last_used") or "", rel))
    if not cands:
        sys.exit(f"no {kind} asset matches")
    cands.sort()
    print(ROOT / cands[0][2])


def cmd_use(args):
    rel = args[0]
    post = args[args.index("--post") + 1] if "--post" in args else ""
    m = load()
    key = rel if rel in m["assets"] else Path(rel).expanduser().resolve().relative_to(ROOT).as_posix()
    e = m["assets"][key]
    e["last_used"] = now()
    e.setdefault("used_in", []).append(post)
    save(m)
    print("recorded", key)


def cmd_tag(args):
    m = load()
    e = m["assets"][args[0]]
    e["tags"] = sorted(set(e.get("tags", [])) | set(args[1].split(",")))
    save(m)


def cmd_meta(args):
    m = load()
    e = m["assets"][args[0]]
    for kv in args[1:]:
        k, v = kv.split("=", 1)
        e[k] = v
    save(m)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    c, args = sys.argv[1], sys.argv[2:]
    {"init": lambda: cmd_init(), "scan": lambda: cmd_scan(), "list": lambda: cmd_list(args),
     "pick": lambda: cmd_pick(args), "use": lambda: cmd_use(args), "tag": lambda: cmd_tag(args),
     "meta": lambda: cmd_meta(args)}.get(c, lambda: sys.exit(__doc__))()


if __name__ == "__main__":
    main()
