#!/usr/bin/env python3
"""Titles board: hook options for every title in a package, checked before the user picks.

    python3 titles.py --slots                 # the title slots and their limits
    python3 titles.py --families              # the hook styles (ids, shapes, best slots)
    python3 titles.py titles.json             # check every option, write titles-board.md
    python3 titles.py titles.json --pick poster=2 thumbnail=1 ... --into posts.json

titles.json (one list of options per slot that the package needs):
{
  "feed":      [{"text": "...", "family": "proof-first"}, {"text": "...", "family": "story"}, ...],
  "poster":    [...],
  "thumbnail": [...]
}

The board marks each option OK, WARN or ERROR (length limits per slot, the AI tells
from check_post.py, unknown hook style). --pick records the chosen option per slot in
posts.json under "hooks" ({slot: {"text", "family"}}), which check_post.py checks again.
Style and slot guide: ../references/hooks.md.
"""
import argparse
import json
import sys
from pathlib import Path

# slot -> label, where it is used, hard limit and soft limit.
# "words"/"chars": error above max, warning above soft (and below min where given).
SLOTS = {
    "feed":           {"label": "Feed opener", "use": "X tweet 1, LinkedIn line 1, Threads", "chars": (210, 140)},
    "poster":         {"label": "Poster punchline", "use": "social.png and status.png title", "words": (9, 7)},
    "thumbnail":      {"label": "Thumbnail text", "use": "YouTube thumbnail", "words": (5, 4), "chars": (32, 24)},
    "youtube_title":  {"label": "YouTube title", "use": "long-form video title", "chars": (100, 60)},
    "short_title":    {"label": "Short / Reel title", "use": "9:16 video title (+ #Shorts)", "chars": (100, 60)},
    "verbal":         {"label": "Video verbal hook", "use": "voice-over line 1, the first 3 seconds", "words": (14, 10)},
    "overlay":        {"label": "On-screen text", "use": "first-frame text for sound-off viewers", "words": (8, 6), "min_words": 2},
    "carousel_cover": {"label": "Carousel cover", "use": "slide 1 title", "words": (10, 8)},
    "blog_headline":  {"label": "Blog headline", "use": "Wix article title", "chars": (100, 70)},
}

# hook style id -> shape, what it suits, best slots. The full guide with formulas is references/hooks.md.
FAMILIES = {
    "curiosity":       {"label": "Curiosity", "shape": "a surprising cause, result or reversal", "slots": ["feed", "youtube_title", "blog_headline"]},
    "story":           {"label": "Story", "shape": "\"Last week...\" / \"I almost...\" / then vs now", "slots": ["feed", "verbal", "blog_headline"]},
    "value":           {"label": "Value", "shape": "\"How to [outcome] without [pain]\" / \"[n] things that...\"", "slots": ["feed", "carousel_cover", "youtube_title"]},
    "contrarian":      {"label": "Contrarian", "shape": "\"Unpopular opinion: ...\" / \"[advice] cost us [result]\"", "slots": ["feed", "poster"]},
    "pov":             {"label": "POV", "shape": "\"POV: you just [real situation]\"", "slots": ["overlay", "short_title", "verbal"]},
    "before-after":    {"label": "Before / After", "shape": "\"Before: [x]. After: [y].\" or \"[x] to [y]\"", "slots": ["poster", "thumbnail", "overlay"]},
    "proof-first":     {"label": "Proof first", "shape": "the result or number first, then what did it", "slots": ["thumbnail", "verbal", "feed"]},
    "build-in-public": {"label": "Build in public", "shape": "\"Day [n] of building [x]\" / \"Watch me [x]\"", "slots": ["short_title", "verbal", "feed"]},
    "tested":          {"label": "I tested it", "shape": "\"I tested [x] for [period]. [result]\"", "slots": ["youtube_title", "feed"]},
    "versus":          {"label": "Versus", "shape": "\"[x] vs [y]: [verdict]\"", "slots": ["youtube_title", "thumbnail", "carousel_cover"]},
    "ranked":          {"label": "Ranked", "shape": "\"Ranked: [n] [things] for [goal]\"", "slots": ["carousel_cover", "youtube_title"]},
    "myth-fact":       {"label": "Myth vs fact", "shape": "\"[myth]. Actually, [fact].\"", "slots": ["feed", "poster", "carousel_cover"]},
    "nobody-tells":    {"label": "Nobody tells you", "shape": "\"What nobody says about [topic]: [fact]\"", "slots": ["feed", "verbal"]},
    "pattern-break":   {"label": "Pattern break", "shape": "one or two hard words, then the point (\"Stop.\" \"Wrong.\")", "slots": ["overlay", "thumbnail", "poster"]},
    "question":        {"label": "Question", "shape": "a real question this audience asks, answered in the post", "slots": ["feed", "youtube_title", "blog_headline"]},
}


def _checker():
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import check_post
    return check_post


def check_text(slot, text, family=None):
    """(errors, warnings) for one title in one slot."""
    cp = _checker()
    cp.errors, cp.warnings = [], []
    cp.scan(slot, text)
    errs, warns = list(cp.errors), list(cp.warnings)
    spec = SLOTS.get(slot)
    if spec is None:
        return [f"{slot}: unknown title slot; one of {', '.join(SLOTS)}"], warns
    words, chars = len(text.split()), len(text)
    if not text.strip():
        errs.append(f"{slot}: empty")
    if "words" in spec:
        hard, soft = spec["words"]
        if words > hard:
            errs.append(f"{slot}: {words} words (max {hard})")
        elif words > soft:
            warns.append(f"{slot}: {words} words; {soft} or fewer reads at a glance")
    if words and words < spec.get("min_words", 0):
        warns.append(f"{slot}: {words} word(s); {spec['min_words']}+ carries the point")
    if "chars" in spec:
        hard, soft = spec["chars"]
        if chars > hard:
            errs.append(f"{slot}: {chars} chars (max {hard})")
        elif chars > soft:
            warns.append(f"{slot}: {chars} chars; over {soft} gets cut off")
    if slot in ("youtube_title", "short_title", "blog_headline", "thumbnail") and ("<" in text or ">" in text):
        errs.append(f"{slot}: '<' or '>' is not allowed")
    if family is not None and family not in FAMILIES:
        errs.append(f"{slot}: unknown hook style {family!r}; one of {', '.join(FAMILIES)}")
    return errs, warns


def check_hooks(hooks):
    """Check the picked hooks ({slot: {text, family}}): every slot, and style variety across slots."""
    errs, warns = [], []
    fams = []
    for slot, h in hooks.items():
        if isinstance(h, str):
            h = {"text": h}
        e, w = check_text(slot, h.get("text", ""), h.get("family"))
        errs += [f"hooks.{x}" for x in e]
        warns += [f"hooks.{x}" for x in w]
        if h.get("family"):
            fams.append(h["family"])
        else:
            warns.append(f"hooks.{slot}: no \"family\"; record the hook style so the next post can rotate")
    if len(fams) >= 3:
        top = max(set(fams), key=fams.count)
        if fams.count(top) > len(fams) / 2:
            warns.append(f"hooks: {fams.count(top)} of {len(fams)} titles use the {top!r} style; mix styles across slots")
    return errs, warns


def board(titles):
    """Markdown board and the error count."""
    lines = ["# Titles board", "", "Pick one option per title. OK = ready, WARN = usable, ERROR = fix or drop.", ""]
    n_err = 0
    for slot, opts in titles.items():
        spec = SLOTS.get(slot, {"label": slot, "use": "?"})
        lines += [f"## {spec['label']} (`{slot}`)", f"_{spec['use']}_", "", "| # | Option | Style | Check |", "|---|---|---|---|"]
        if not 2 <= len(opts) <= 4:
            lines.append(f"| | {len(opts)} option(s): give 2-4 | | ERROR |")
            n_err += 1
        seen = set()
        for i, o in enumerate(opts, 1):
            text, fam = o.get("text", ""), o.get("family")
            e, w = check_text(slot, text, fam)
            if fam in seen:
                w.append("same style as an earlier option; use a different style per option")
            seen.add(fam)
            n_err += bool(e)
            mark = "ERROR: " + "; ".join(x.split(": ", 1)[-1] for x in e) if e else \
                ("WARN: " + "; ".join(x.split(": ", 1)[-1] for x in w) if w else "OK")
            label = FAMILIES.get(fam, {}).get("label", fam or "?")
            lines.append(f"| {i} | {text.replace('|', '/')} | {label} | {mark} |")
        lines.append("")
    return "\n".join(lines), n_err


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("titles", nargs="?", help="titles.json with 2-4 options per slot")
    ap.add_argument("--slots", action="store_true", help="list the title slots and limits")
    ap.add_argument("--families", action="store_true", help="list the hook styles")
    ap.add_argument("--pick", nargs="+", metavar="SLOT=N", help="record option N (1-based) per slot")
    ap.add_argument("--into", help="posts.json to record the picks in (with --pick)")
    a = ap.parse_args()

    if a.slots:
        print(json.dumps(SLOTS, indent=2))
        return
    if a.families:
        print(json.dumps(FAMILIES, indent=2))
        return
    if not a.titles:
        ap.error("give titles.json, --slots or --families")
    path = Path(a.titles)
    titles = json.loads(path.read_text(encoding="utf-8"))
    unknown = [s for s in titles if s not in SLOTS]
    if unknown:
        sys.exit(f"unknown slot(s): {', '.join(unknown)}; one of {', '.join(SLOTS)}")

    if a.pick:
        if not a.into:
            ap.error("--pick needs --into posts.json")
        posts_path = Path(a.into)
        posts = json.loads(posts_path.read_text(encoding="utf-8")) if posts_path.exists() else {}
        hooks = posts.setdefault("hooks", {})
        for p in a.pick:
            slot, _, n = p.partition("=")
            opts = titles.get(slot)
            if not opts or not n.isdigit() or not 1 <= int(n) <= len(opts):
                sys.exit(f"bad pick {p!r}: slot must be in titles.json and N between 1 and {len(opts or [])}")
            o = opts[int(n) - 1]
            hooks[slot] = {"text": o["text"], "family": o.get("family")}
        posts_path.write_text(json.dumps(posts, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        errs, warns = check_hooks(hooks)
        for w in warns:
            print("WARN ", w)
        for e in errs:
            print("ERROR", e)
        print(f"recorded {len(a.pick)} pick(s) in {posts_path}" + ("" if not errs else f"; {len(errs)} error(s)"))
        sys.exit(1 if errs else 0)

    md, n_err = board(titles)
    out = path.with_name("titles-board.md")
    out.write_text(md + "\n", encoding="utf-8")
    print(md)
    print(f"\nwrote {out}" + (f"; {n_err} option(s) with errors" if n_err else ""))
    sys.exit(1 if n_err else 0)


if __name__ == "__main__":
    main()
