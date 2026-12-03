#!/usr/bin/env python3
"""Turn the intake answers (brief.json) into the brief the user confirms before any work.

    python3 brief.py brief.json             # prints brief.md (also written next to brief.json)
    python3 brief.py brief.json --check     # only validate; exit 1 on errors
    python3 brief.py --options              # the intake options as JSON (for building the cards)

brief.json holds what the user picked on the intake cards (references/decisions.md):

    {"topic": "v2 release", "channels": ["x", "linkedin", "instagram", "youtube"],
     "poster_style": "comic", "hero": "maya",
     "video": {"platforms": ["youtube", "instagram"], "length": "2min", "format": "explainer", "sound": "bed"},
     "goal": "clicks", "tone": "casual", "link": "https://example.com", "notes": "mention the new CLI"}

The brief lists, per channel, the copy and the files that will be made (with
their sizes), the video cuts per platform, which steps spend credits, and any
warning (a long video on a short-form platform gets a shorter cut, a channel
without a Buffer connection is handed to the user). Nothing here calls a service.
"""
import argparse
import json
import sys
from pathlib import Path

CHANNELS = {
    "x": ("X", "thread of 3-6 tweets", ["social.png 1:1"], "16:9"),
    "linkedin": ("LinkedIn", "post (or carousel + short post)", ["social.png 1:1"], "16:9"),
    "threads": ("Threads", "post", ["social.png 1:1"], "9:16"),
    "facebook": ("Facebook", "post", ["social.png 1:1"], "16:9"),
    "blog": ("Blog (Wix)", "900-1800 word article (draft)", ["social.png 1:1 as cover"], None),
    "instagram": ("Instagram", "caption + hashtags", ["social.png 1:1 feed", "status.png 9:16 story"], "9:16"),
    "youtube": ("YouTube", "title, description, chapters, tags", ["thumbnail.jpg 16:9 (style on card 3)"], "16:9"),
    "tiktok": ("TikTok", "caption + hashtags", [], "9:16"),
    "whatsapp": ("WhatsApp status", "one line of text", ["status.png 9:16"], "9:16"),
}
VIDEO_ONLY = {"tiktok"}                       # no post without a video
NO_API = {"instagram", "tiktok", "whatsapp", "threads", "facebook"}  # handed to the user unless Buffer has it
SHORT_FORM = {"instagram", "tiktok", "whatsapp", "threads"}         # 9:16 feeds: keep a <= 60 s cut

POSTER_STYLES = {
    "comic": ("Comic characters", "Dev or Maya, the house comic characters, reacting to the hook (default)", "hero: character"),
    "photo": ("Real face", "your own photo cut-out from the library", "hero: photo --transparent"),
    "product": ("Product / demo", "an app or terminal window with real commands and output", "composition: window"),
    "bold": ("Bold typographic", "one giant word, version or number carries the poster", "composition: behind / number"),
    "geometric": ("Geometric / minimal", "shapes, colour fields and type, no character (aurora or brutal style)",
                  "style: aurora|brutal, hero: number|window"),
    "illustration": ("Illustration / generated art", "a new scene drawn for this post with an image model (spends credits)",
                     "generated art in posters/"),
}
LENGTHS = {"15s": 15, "30s": 30, "1min": 60, "2min": 120, "3min": 180, "4min": 240, "5min": 300}
VIDEO_FORMATS = {
    "short": "Short / Reel (one idea, 9:16)", "trailer": "Trailer / launch (comic animation)",
    "explainer": "Explainer (beats + voice-over)", "release": "Release / ship video",
    "slideshow": "Carousel / poster slideshow", "footage": "Captioned clip from your footage",
}
SOUNDS = {"bed": "generated music bed (free)", "voice": "TTS voice-over + bed (spends credits)",
          "track": "your licensed track", "silent": "silent"}
GOALS = {"awareness": "reach and recognition", "clicks": "clicks to the link", "signups": "sign-ups / installs",
         "discussion": "comments and discussion"}
TONES = {"casual": "casual, first person", "professional": "professional", "playful": "playful",
         "technical": "technical, for developers"}


def options():
    return {"channels": {k: v[0] for k, v in CHANNELS.items()},
            "poster_style": {k: {"label": v[0], "about": v[1]} for k, v in POSTER_STYLES.items()},
            "video_length": list(LENGTHS), "video_format": VIDEO_FORMATS, "sound": SOUNDS,
            "goal": GOALS, "tone": TONES}


def check(b):
    errors, warnings = [], []
    ch = b.get("channels") or []
    if not ch:
        errors.append("no channels picked")
    for c in ch:
        if c not in CHANNELS:
            errors.append(f"unknown channel {c!r} (use: {', '.join(CHANNELS)})")
    ps = b.get("poster_style")
    if ps and ps not in POSTER_STYLES and not b.get("poster_style_custom"):
        errors.append(f"unknown poster_style {ps!r}: use one of {', '.join(POSTER_STYLES)} or set poster_style_custom")
    v = b.get("video") or {}
    vp = v.get("platforms") or []
    for p in vp:
        if p not in CHANNELS or p == "blog":
            errors.append(f"video platform {p!r} is not a video channel")
        elif p not in ch:
            warnings.append(f"video for {CHANNELS[p][0]}, which is not in the channels: added to the channels")
    if vp:
        if v.get("length") not in LENGTHS:
            errors.append(f"video length must be one of {', '.join(LENGTHS)}")
        if v.get("format") and v["format"] not in VIDEO_FORMATS:
            errors.append(f"unknown video format {v['format']!r}")
        if v.get("sound") and v["sound"] not in SOUNDS:
            errors.append(f"unknown sound {v['sound']!r}")
    for c in ch:
        if c in VIDEO_ONLY and c not in vp:
            warnings.append(f"{CHANNELS[c][0]} needs a video: add it to the video platforms or drop the channel")
    secs = LENGTHS.get(v.get("length"), 0)
    long_short = [CHANNELS[p][0] for p in vp if p in SHORT_FORM and secs > 60]
    if long_short:
        warnings.append(f"{', '.join(long_short)}: a {v['length']} video gets a 60 s (or shorter) 9:16 cut there")
    if v.get("format") == "footage" and not v.get("source"):
        warnings.append("captioned clip needs your footage: give the file path before production")
    if ps == "photo":
        warnings.append("real face: uses your photo from the library (library.py pick --kind photo --transparent)")
    return errors, warnings


def video_rows(b):
    v = b.get("video") or {}
    secs = LENGTHS.get(v.get("length"), 0)
    rows = []
    for p in v.get("platforms") or []:
        if p not in CHANNELS or p == "blog":
            continue
        ratio = CHANNELS[p][3]
        if p == "youtube" and secs <= 60:
            ratio = "9:16"  # a Short
        cut = secs if not (p in SHORT_FORM and secs > 60) else 60
        rows.append((CHANNELS[p][0], ratio, cut))
    return rows


def credits(b):
    out = []
    v = b.get("video") or {}
    if b.get("poster_style") == "illustration":
        out.append("image generation for the poster art")
    if v.get("sound") == "voice":
        out.append("TTS voice-over (characters counted on card 7)")
    if v.get("format") == "footage":
        out.append("transcription for the captions (or bring an .srt)")
    return out


def fmt_len(s):
    return f"{s} s" if s < 60 else (f"{s // 60} min" + (f" {s % 60} s" if s % 60 else ""))


def render_md(b):
    errors, warnings = check(b)
    ch = list(dict.fromkeys((b.get("channels") or []) + [p for p in (b.get("video") or {}).get("platforms") or []
                                                         if p in CHANNELS and p != "blog"]))
    v = b.get("video") or {}
    vp = set(v.get("platforms") or [])
    ps = b.get("poster_style")
    style = b.get("poster_style_custom") or (POSTER_STYLES[ps][0] + ": " + POSTER_STYLES[ps][1] if ps in POSTER_STYLES else "-")
    L = [f"# Brief: {b.get('topic') or 'untitled'}", ""]
    L += ["| Choice | Answer |", "|---|---|",
          f"| Channels | {', '.join(CHANNELS[c][0] for c in ch if c in CHANNELS) or '-'} |",
          f"| Poster style | {style} |"]
    if b.get("hero"):
        L.append(f"| Hero | {b['hero']} |")
    if vp:
        L += [f"| Video on | {', '.join(CHANNELS[p][0] for p in v['platforms'] if p in CHANNELS)} |",
              f"| Video length | {fmt_len(LENGTHS.get(v.get('length'), 0))} |",
              f"| Video format | {VIDEO_FORMATS.get(v.get('format'), v.get('format') or 'picked on card 4')} |",
              f"| Sound | {SOUNDS.get(v.get('sound'), 'picked on card 7')} |"]
    else:
        L.append("| Video | none |")
    for key, table, label in (("goal", GOALS, "Goal"), ("tone", TONES, "Tone")):
        if b.get(key):
            L.append(f"| {label} | {table.get(b[key], b[key])} |")
    if b.get("link"):
        L.append(f"| Link | {b['link']} |")
    if b.get("notes"):
        L.append(f"| Notes | {b['notes']} |")
    L += ["", "## What will be made", "", "| Channel | Copy | Images | Video | Delivered as |", "|---|---|---|---|---|"]
    vids = {name: (ratio, cut) for name, ratio, cut in video_rows(b)}
    for c in ch:
        if c not in CHANNELS:
            continue
        name, copy, imgs, _ = CHANNELS[c]
        vid = f"{vids[name][0]}, {fmt_len(vids[name][1])}" if name in vids else "-"
        how = "Buffer draft if connected, else handed to you" if c in NO_API else ("Wix draft" if c == "blog" else "Buffer draft")
        L.append(f"| {name} | {copy} | {', '.join(imgs) or '-'} | {vid} | {how} |")
    cr = credits(b)
    L += ["", "**Spends credits:** " + ("; ".join(cr) if cr else "nothing (all local)")]
    if warnings:
        L += ["", "**Notes:**"] + [f"- {w}" for w in warnings]
    if errors:
        L += ["", "**Fix before starting:**"] + [f"- {e}" for e in errors]
    L += ["", "Nothing is published: every post is a draft you publish yourself."]
    return "\n".join(L) + "\n", errors


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("brief", nargs="?")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--options", action="store_true")
    a = ap.parse_args()
    if a.options:
        print(json.dumps(options(), indent=2))
        return 0
    if not a.brief:
        ap.error("give brief.json or --options")
    p = Path(a.brief)
    b = json.loads(p.read_text())
    md, errors = render_md(b)
    if a.check:
        for e in errors:
            print("ERROR", e)
        print("OK" if not errors else "")
        return 1 if errors else 0
    p.with_suffix(".md").write_text(md)
    print(md)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
