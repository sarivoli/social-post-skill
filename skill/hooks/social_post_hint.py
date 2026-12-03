#!/usr/bin/env python3
"""UserPromptSubmit hook: remind Claude to use the social-post skill.

Claude Code runs this before each prompt with the hook JSON on stdin. When the
prompt asks for a social post, a social image or a social video, it prints one
line of extra context telling Claude to load the skill. Otherwise it prints
nothing. No network, no files, standard library only.

Installed by `python3 install.py --hook` (into ~/.claude/settings.json) or by
the plugin (hooks/hooks.json). Test by hand:

    echo '{"prompt": "make a LinkedIn post about v2"}' | python3 social_post_hint.py
"""
import json
import re
import sys

PLATFORMS = r"(linkedin|twitter|\bx\b|tweet|instagram|insta\b|threads|tiktok|youtube|yt\b|whatsapp status|facebook|social(?: media)?)"
THINGS = (r"(post|thread|caption|carousel|thumbnail|banner|poster|cover image|image|graphic|visual|card|"
          r"video|clip|reel|short|story|trailer|teaser|promo|announcement)")
PATTERNS = [
    rf"{PLATFORMS}\W+(?:\w+\W+){{0,3}}{THINGS}",          # "linkedin post", "youtube thumbnail", "social media image"
    rf"{THINGS}\W+(?:\w+\W+){{0,3}}(?:for|on|to)\W+(?:\w+\W+){{0,2}}{PLATFORMS}",  # "a video for instagram"
    r"\b(reels?|shorts|tiktoks?|carousel|youtube thumbnail|launch video|release video|trailer|teaser video|"
    r"promo video|explainer video|ship post|launch post|release (?:post|announcement))\b",
    r"\b(post|tweet|announce)\s+(?:about|on|for)\b",
    r"\b(create|make|write|draft)\s+(?:a|an|the|this week'?s|my)?\s*post\b",
]
RX = re.compile("|".join(f"(?:{p})" for p in PATTERNS), re.I)
HINT = ("This request is about social media content (posts, social images or video). "
        "Use the social-post skill (Skill tool: social-post) and follow its workflow, "
        "including its choice cards at each decision and its drafts-only rule.")


def matches(prompt):
    return bool(prompt and RX.search(prompt))


def main():
    try:
        data = json.load(sys.stdin)
    except (ValueError, OSError):
        return 0
    prompt = data.get("prompt") or data.get("user_prompt") or ""
    if "social-post" in prompt or not matches(prompt):
        return 0
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": HINT}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
