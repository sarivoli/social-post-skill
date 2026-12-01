"""Where the personal brand config lives.

Order: $SOCIAL_POST_CONFIG, then ~/.config/social-post/brand.json, then the
example shipped with the skill (assets/brand.example.json). The personal file is
never part of the skill folder, so the skill can be shared and updated freely.
"""
import json
import os
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
EXAMPLE = SKILL_DIR / "assets" / "brand.example.json"
USER_CONFIG = Path(os.environ.get("SOCIAL_POST_CONFIG") or "~/.config/social-post/brand.json").expanduser()


def config_path():
    return USER_CONFIG if USER_CONFIG.exists() else EXAMPLE


def load_config():
    p = config_path()
    return json.loads(p.read_text()) if p.exists() else {}
