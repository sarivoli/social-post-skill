#!/usr/bin/env python3
"""Install the social-post skill for Claude Code.

    python3 install.py            # copy the skill into ~/.claude/skills/social-post
    python3 install.py --link     # symlink instead, so `git pull` updates it in place
    python3 install.py --target DIR
    python3 install.py --hook     # also add the prompt hook to ~/.claude/settings.json
    python3 install.py --no-claude-md   # do not add the standing rule to ~/.claude/CLAUDE.md
    python3 install.py --uninstall      # remove the skill, the rule block and the hook

It installs globally (every Claude Code session on this machine sees it) and
adds a short standing rule to ~/.claude/CLAUDE.md, inside a marked block, so
Claude uses the skill for any social post, social image or video request even
when the skill is not named. The file is backed up first, only the marked block
is ever written, and re-running replaces the block instead of adding another.
As a plugin instead: /plugin marketplace add sarivoli/social-post-skill, then
/plugin install social-post (that bundles the prompt hook too).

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
CLAUDE_MD = Path("~/.claude/CLAUDE.md").expanduser()
SETTINGS = Path("~/.claude/settings.json").expanduser()
BEGIN, END = "<!-- social-post:begin -->", "<!-- social-post:end -->"
RULE = f"""{BEGIN}
## Social posts, images and videos

For any request to write, make or plan social media content (a post, thread,
caption or announcement for LinkedIn, X, Instagram, Threads, YouTube, TikTok,
WhatsApp or a blog; a social image, poster, carousel or thumbnail; a Short,
Reel, trailer, teaser, promo or explainer video), use the `social-post` skill
even if the user does not name it. Follow its workflow, ask with its choice
cards at each decision, and never publish: drafts only.
{END}
"""
HOOK_MARK = "social_post_hint.py"
CONFIG = Path("~/.config/social-post/brand.json").expanduser()
STARTER_LICENSE = "starter character (social-post-skill, MIT)"


def say(msg):
    print(f"  {msg}")


def backup_copy(path):
    """Copy (not move) a file into ~/.claude/skill-backups before editing it."""
    root = Path("~/.claude/skill-backups").expanduser()
    root.mkdir(parents=True, exist_ok=True)
    dest = root / f"{path.name}.bak-{time.strftime('%Y%m%d-%H%M%S')}"
    shutil.copy2(path, dest)
    return dest


def strip_block(text):
    """Remove our marked block (and the blank line before it) from CLAUDE.md text."""
    while BEGIN in text and END in text:
        a, b = text.index(BEGIN), text.index(END) + len(END)
        while a > 0 and text[a - 1] == "\n":
            a -= 1
        text = text[:a] + ("\n" if a else "") + text[b:].lstrip("\n")
    return text


def ensure_claude_md(remove=False):
    old = CLAUDE_MD.read_text() if CLAUDE_MD.exists() else ""
    base = strip_block(old)
    new = base if remove else (base.rstrip("\n") + "\n\n" + RULE if base.strip() else RULE)
    if new == old:
        say(f"standing rule {'not present in' if remove else 'already in'} {CLAUDE_MD}")
        return
    if CLAUDE_MD.exists():
        say(f"backed up {CLAUDE_MD} to {backup_copy(CLAUDE_MD)}")
    CLAUDE_MD.parent.mkdir(parents=True, exist_ok=True)
    CLAUDE_MD.write_text(new)
    say(f"standing rule {'removed from' if remove else 'written to'} {CLAUDE_MD}")


def _is_ours(entry):
    return any(HOOK_MARK in h.get("command", "") for h in entry.get("hooks", []))


def ensure_hook(target, remove=False):
    try:
        data = json.loads(SETTINGS.read_text()) if SETTINGS.exists() else {}
    except ValueError:
        say(f"SKIPPED hook: {SETTINGS} is not valid JSON; fix it and run again")
        return
    events = data.setdefault("hooks", {}).setdefault("UserPromptSubmit", [])
    kept = [e for e in events if not _is_ours(e)]
    if not remove:
        script = target / "hooks" / HOOK_MARK
        kept.append({"hooks": [{"type": "command", "command": f'python3 "{script}"', "timeout": 5}]})
    if kept == events:
        say(f"prompt hook {'not present in' if remove else 'already in'} {SETTINGS}")
        return
    data["hooks"]["UserPromptSubmit"] = kept
    if not kept:
        del data["hooks"]["UserPromptSubmit"]
        if not data["hooks"]:
            del data["hooks"]
    if SETTINGS.exists():
        say(f"backed up {SETTINGS} to {backup_copy(SETTINGS)}")
    SETTINGS.parent.mkdir(parents=True, exist_ok=True)
    SETTINGS.write_text(json.dumps(data, indent=2) + "\n")
    say(f"prompt hook {'removed from' if remove else 'added to'} {SETTINGS}")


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
    if "-h" in args or "--help" in args:
        print(__doc__)
        return
    known = {"--link", "--hook", "--no-claude-md", "--uninstall", "--target"}
    unknown = [a for i, a in enumerate(args) if a.startswith("-") and a not in known]
    if unknown:
        raise SystemExit(f"unknown option {' '.join(unknown)}; see python3 install.py --help")
    target = Path(args[args.index("--target") + 1]).expanduser() if "--target" in args else DEFAULT_TARGET
    print("social-post skill")
    if "--uninstall" in args:
        uninstall(target)
        ensure_claude_md(remove=True)
        ensure_hook(target, remove=True)
        return
    legacy = install_skill(target, "--link" in args)
    cfg = ensure_config(legacy)
    ensure_library(cfg, target)
    if "--no-claude-md" not in args:
        ensure_claude_md()
    if "--hook" in args:
        ensure_hook(target)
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
