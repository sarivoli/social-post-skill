#!/usr/bin/env python3
"""Install the social-post skill for Claude Code.

    python3 install.py            # copy the skill into ~/.claude/skills/social-post
    python3 install.py --link     # symlink instead, so `git pull` updates it in place
    python3 install.py --target DIR
    python3 install.py --uninstall

It also:
- creates your personal brand config at ~/.config/social-post/brand.json from the
  example (or migrates an older assets/brand.json from a previous install),
- creates the asset library (~/social-posts/library by default) and copies the
  starter characters (Dev and Maya, 9 poses each) into it,
- checks for Python Pillow and Chrome/Chromium, which the poster renderer needs,
  and names what animated videos still need (ffmpeg, numpy, playwright).

Nothing personal is ever written into this repository.
"""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent
SRC = REPO / "skill"
DEFAULT_TARGET = Path("~/.claude/skills/social-post").expanduser()
CONFIG = Path("~/.config/social-post/brand.json").expanduser()
STARTER_LICENSE = "starter character (social-post-skill, MIT)"


def say(msg):
    print(f"  {msg}")


def backup(path):
    # outside the skills folder, so Claude does not load the backup as a second skill
    root = Path("~/.claude/skill-backups").expanduser()
    root.mkdir(parents=True, exist_ok=True)
    dest = root / f"{path.name}.bak-{time.strftime('%Y%m%d-%H%M%S')}"
    shutil.move(str(path), str(dest))
    return dest


def install_skill(target, link):
    legacy_config = None
    if target.is_symlink():
        target.unlink()
    elif target.exists():
        old = target / "assets" / "brand.json"
        if old.exists():
            legacy_config = json.loads(old.read_text())
        say(f"existing skill moved to {backup(target)}")
    target.parent.mkdir(parents=True, exist_ok=True)
    if link:
        target.symlink_to(SRC, target_is_directory=True)
        say(f"linked {target} -> {SRC}")
    else:
        shutil.copytree(SRC, target, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        say(f"copied skill to {target}")
    return legacy_config


def ensure_config(legacy):
    if CONFIG.exists():
        say(f"brand config kept: {CONFIG}")
        return json.loads(CONFIG.read_text())
    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    data = legacy or json.loads((SRC / "assets" / "brand.example.json").read_text())
    CONFIG.write_text(json.dumps(data, indent=2, ensure_ascii=False))
    say(f"brand config {'migrated' if legacy else 'created'}: {CONFIG}" + ("" if legacy else "  <- fill in your name, handles and logo"))
    return data


def ensure_library(cfg, target):
    lib = Path(cfg.get("library") or "~/social-posts/library").expanduser()
    tool = target / "scripts" / "library.py"
    subprocess.run([sys.executable, str(tool), "init"], check=True, capture_output=True)
    chars = lib / "characters"
    (chars / "_source").mkdir(parents=True, exist_ok=True)
    added = []
    for f in sorted((SRC / "assets" / "characters").rglob("*.png")):
        rel = f.relative_to(SRC / "assets" / "characters")
        dest = chars / rel
        if not dest.exists():
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dest)
            if rel.parent == Path("."):
                added.append(f"characters/{rel.as_posix()}")
    subprocess.run([sys.executable, str(tool), "scan"], check=True, capture_output=True)
    for rel in added:
        subprocess.run([sys.executable, str(tool), "meta", rel, f"license={STARTER_LICENSE}", "source=social-post-skill"],
                       check=True, capture_output=True)
    say(f"library ready: {lib} ({len(added)} starter character poses added)")


def check_deps():
    ok = True
    try:
        import PIL  # noqa: F401
    except ImportError:
        ok = False
        say("MISSING Pillow: pip install --user pillow")
    if not any(shutil.which(n) for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome")):
        ok = False
        say("MISSING Chrome or Chromium on PATH (used to render posters)")
    if ok:
        say("dependencies OK (Pillow, Chrome)")
    missing = [n for n, present in (("ffmpeg", shutil.which("ffmpeg")),
                                    ("numpy", _has("numpy")), ("playwright", _has("playwright"))) if not present]
    if missing:
        say(f"for animated videos also install: {', '.join(missing)}  (details: python3 {SRC / 'scripts' / 'doctor.py'})")


def _has(mod):
    import importlib.util
    return importlib.util.find_spec(mod) is not None


def uninstall(target):
    if target.is_symlink():
        target.unlink()
    elif target.exists():
        shutil.rmtree(target)
    say(f"removed {target}. Your config ({CONFIG}) and library were left in place.")


def main():
    args = sys.argv[1:]
    target = Path(args[args.index("--target") + 1]).expanduser() if "--target" in args else DEFAULT_TARGET
    print("social-post skill")
    if "--uninstall" in args:
        uninstall(target)
        return
    legacy = install_skill(target, "--link" in args)
    cfg = ensure_config(legacy)
    ensure_library(cfg, target)
    check_deps()
    print("""
Next:
  1. Edit ~/.config/social-post/brand.json: name, website, handles, logo path.
  2. Put your logos and photos in the library folders (see its README.md),
     then ask Claude to "scan the library".
  3. Connect the services you use in Claude: Buffer (X, LinkedIn, YouTube drafts),
     Wix (blog drafts), Picsart (media hosting), Figma (new characters).
  4. In Claude Code, say: "create a post about ..." or "create this week's post".
""")


if __name__ == "__main__":
    main()
