#!/usr/bin/env python3
"""Check everything the skill needs, and say how to fix what is missing.

    python3 doctor.py          # report
    python3 doctor.py --fix    # also pip-install the missing Python packages (Pillow, numpy, playwright)

Posters need Pillow + Chrome. Videos (animate.py) also need ffmpeg, numpy and
Python Playwright (it drives the installed Chrome; no browser download).
New characters need an image model (Figma, Canva, Picsart or any generator) plus
cut_sheet.py; see ../references/characters.md.
"""
import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from animate import find_chrome  # noqa: E402
from sp_config import config_path, load_config  # noqa: E402

PIP = {"PIL": "pillow", "numpy": "numpy", "playwright": "playwright"}
FFMPEG_HELP = {"darwin": "brew install ffmpeg", "linux": "sudo apt install ffmpeg  (or your distro's package)",
               "win32": "winget install Gyan.FFmpeg"}


def has(mod):
    return importlib.util.find_spec(mod) is not None


def main():
    fix = "--fix" in sys.argv
    rows, missing_py = [], []
    for mod, pkg in PIP.items():
        ok = has(mod)
        if not ok:
            missing_py.append(pkg)
        need = "posters" if mod == "PIL" else "videos"
        rows.append((ok, f"python: {pkg}", need, f"pip install --user {pkg}"))
    chrome = find_chrome()
    rows.append((bool(chrome), "Chrome / Chromium", "posters, videos", "install Google Chrome or Chromium"))
    rows.append((bool(shutil.which("ffmpeg")), "ffmpeg", "videos, logo bug, reframing",
                 FFMPEG_HELP.get(sys.platform, "install ffmpeg")))
    fonts = ""
    if shutil.which("fc-list"):
        fonts = subprocess.run(["fc-list", ":", "family"], capture_output=True, text=True).stdout
    if fonts:
        rows.append(("Inter Display" in fonts, "font: Inter / Inter Display", "best-looking posters (optional)",
                     "https://rsms.me/inter/ (falls back to system sans-serif)"))
    cfg = load_config()
    lib = Path(cfg.get("library") or "~/social-posts/library").expanduser() / "characters"
    nchar = len(list(lib.glob("*.png"))) if lib.exists() else 0
    rows.append((nchar > 0, f"character library ({nchar} poses)", "posters, videos", "python3 install.py (copies Dev and Maya)"))
    rows.append((config_path().name == "brand.json", f"brand config: {config_path()}", "your name, logo, handles",
                 "python3 install.py, then edit ~/.config/social-post/brand.json"))

    for ok, what, need, how in rows:
        print(f"  {'ok ' if ok else 'MISSING'}  {what:42} for {need}" + ("" if ok else f"\n           fix: {how}"))
    if fix and missing_py:
        print(f"\ninstalling: {' '.join(missing_py)}")
        subprocess.run([sys.executable, "-m", "pip", "install", "--user", *missing_py], check=False)
    bad = [r for r in rows if not r[0] and not r[1].startswith("font")]
    print("\nall set" if not bad else f"\n{len(bad)} item(s) missing" + ("" if fix else "; run with --fix to pip-install Python packages"))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
