#!/usr/bin/env python3
"""Check everything the skill needs, and say how to fix what is missing.

    python3 doctor.py          # report
    python3 doctor.py --fix    # also pip-install the missing Python packages (Pillow, numpy, playwright);
                               # adds --break-system-packages on distro Pythons, or says how to get pip

Posters need Pillow + Chrome. Videos (animate.py) also need ffmpeg, numpy and
Python Playwright (it drives the installed Chrome; no browser download).
New characters need an image model (Figma, Canva, Picsart or any generator) plus
cut_sheet.py; see ../references/characters.md.
"""
import importlib.util
import shutil
import subprocess
import sys
import sysconfig
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from animate import find_chrome  # noqa: E402
from sp_config import config_path, load_config  # noqa: E402

PIP = {"PIL": "pillow", "numpy": "numpy", "playwright": "playwright"}
FFMPEG_HELP = {"darwin": "brew install ffmpeg", "linux": "sudo apt install ffmpeg  (or your distro's package)",
               "win32": "winget install Gyan.FFmpeg"}


def in_venv():
    return sys.prefix != sys.base_prefix


def externally_managed():
    """PEP 668: distro Pythons (Debian, Ubuntu, Fedora, Homebrew) refuse plain pip installs."""
    return not in_venv() and (Path(sysconfig.get_path("stdlib")) / "EXTERNALLY-MANAGED").exists()


def pip_plan(missing, has_pip, managed, venv, platform=sys.platform, apt=False):
    """How to install the missing packages: ("run", argv) or ("tell", [shell lines])."""
    if not has_pip:
        lines = []
        if platform == "linux" and apt:
            lines.append("sudo apt install python3-pip")
        else:
            lines.append(f"{Path(sys.executable).name} -m ensurepip --user")
        lines.append(f"python3 {Path(__file__).resolve()} --fix")
        return "tell", lines
    argv = [sys.executable, "-m", "pip", "install"]
    if not venv:
        argv.append("--user")
    if managed:
        argv.append("--break-system-packages")  # with --user this only touches ~/.local
    return "run", argv + list(missing)


def has(mod):
    return importlib.util.find_spec(mod) is not None


def pip_hint(pkg):
    extra = " --break-system-packages" if externally_managed() else ""
    return f"pip install{'' if in_venv() else ' --user'}{extra} {pkg}"


def main():
    fix = "--fix" in sys.argv
    rows, missing_py = [], []
    for mod, pkg in PIP.items():
        ok = has(mod)
        if not ok:
            missing_py.append(pkg)
        need = "posters" if mod == "PIL" else "videos"
        rows.append((ok, f"python: {pkg}", need, pip_hint(pkg)))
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
        kind, plan = pip_plan(missing_py, has("pip"), externally_managed(), in_venv(),
                              apt=bool(shutil.which("apt")))
        if kind == "tell":
            print(f"\ncannot install {' '.join(missing_py)}: this Python has no pip. Run:")
            for line in plan:
                print(f"    {line}")
        else:
            print(f"\ninstalling: {' '.join(missing_py)}\n    {' '.join(plan[1:])}")
            if subprocess.run(plan, check=False).returncode == 0:
                importlib.invalidate_caches()
                mods = {pkg: mod for mod, pkg in PIP.items()}
                rows = [(has(mods[w[8:]]) if w.startswith("python: ") else ok, w, n, h) for ok, w, n, h in rows]
                print("installed")
            else:
                print("pip failed; see the messages above")
    bad = [r for r in rows if not r[0] and not r[1].startswith("font")]
    print("\nall set" if not bad else f"\n{len(bad)} item(s) missing" + ("" if fix else "; run with --fix to pip-install Python packages"))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
