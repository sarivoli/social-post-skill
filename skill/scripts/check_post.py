#!/usr/bin/env python3
"""Lint a posts.json before it goes to Buffer.

Usage: python3 check_post.py posts.json

posts.json shape:
{
  "twitter":  {"thread": ["tweet 1", "tweet 2", ...]},      # a single post is a thread of 1
  "linkedin": {"text": "..."},
  "youtube":  {"title": "...", "description": "...", "tags": ["...", ...], "categoryId": "28"},
  "blog":     {"title": "...", "text": "..."},                      # optional
  "video":    {"voiceover": ["line", ...], "overlays": ["text", ...]}, # optional
  "hooks":    {"poster": {"text": "...", "family": "before-after"}, ...}  # picked on the titles board
}

Fails (exit 1) on: emojis or decorative symbols, unicode bold/italic letters,
em dashes, stock AI phrases, platform limits, and title slots over their limits
or with an unknown hook style (see titles.py). Warnings do not fail.
"""
import json
import re
import sys

EMOJI = re.compile(
    "[\U0001F000-\U0001FAFF\U00002600-\U000027BF\U0001F900-\U0001F9FF←-⇿"
    "⬀-⯿⌀-⏿■-◿️‍•✓✔✅✨]"
)
FANCY = re.compile("[\U0001D400-\U0001D7FF]")  # mathematical bold/italic letters
DASH = re.compile("—|\\s–\\s")
URL = re.compile(r"https?://\S+")

BANNED = [
    "game-changer", "game changer", "revolutionize", "revolutionise", "unlock", "unleash", "supercharge",
    "seamless", "seamlessly", "delve", "elevate", "harness", "leverage", "robust", "cutting-edge",
    "cutting edge", "in today's fast-paced", "fast-paced world", "ever-evolving", "landscape",
    "navigate the", "tapestry", "testament to", "embark", "journey", "dive deep", "deep dive",
    "let's dive", "here's the thing", "the best part?", "it's not just", "not just a", "more than just",
    "level up", "take it to the next level", "next level", "empower", "transformative", "synergy",
    "groundbreaking", "state-of-the-art", "i'm thrilled", "i am thrilled", "thrilled to announce",
    "excited to announce", "excited to share", "buckle up", "in conclusion", "furthermore", "moreover",
    "additionally,", "whether you're", "look no further", "stay tuned", "the future of", "a new era",
    "ultimate", "boost your productivity", "streamline", "pivotal", "realm", "plethora", "myriad",
    "say goodbye to", "reimagined", "re-imagined", "unlock the power", "let that sink in",
    "read that again", "you won't believe", "you will not believe", "this changes everything",
    "nobody is talking about this", "wait for it", "watch till the end", "i'll be honest", "i will be honest", "i'm not ashamed to admit",
]

# structural AI tells: (regex, message, severity)
PATTERNS = [
    (r"\b(it'?s|this is|that'?s)\s+not\s+(just\s+|only\s+|about\s+)?[^.!?\n]{1,60}[,;.]\s*(it'?s|this is|that'?s)\b",
     "contrast reveal (\"it's not X, it's Y\"): state Y directly with the reason", "error"),
    (r"\bnot because\b[^.!?\n]{1,80}[.!?]\s*because\b", "contrast reveal (\"not because X. because Y\")", "error"),
    (r"\bno\s+[\w-]+(\s+[\w-]+)?,\s*no\s+[\w-]+", "negation list (\"no X, no Y\"): say what does happen", "error"),
    (r"(^|[.!?]\s+|\n)(the\s+)?(result|best part|catch|secret|answer|kicker|twist|truth|difference|outcome|problem|reason|trick)\s*[?:]\s",
     "self-answered question / colon reveal", "error"),
    (r"(^|\n)\s*(agree|thoughts|what do you think|who else)\s*\?\s*($|\n)", "engagement bait ending", "error"),
    (r"\bi (was|felt) (terrified|scared|so nervous)\b", "check for manufactured vulnerability: keep only if a real story follows", "warn"),
]


def broetry(where, text):
    """One short sentence per line for the whole post."""
    paras = [p.strip() for p in re.split(r"\n\s*\n|\n", text) if p.strip() and not p.strip().startswith(("#", "-", "http")) and not re.match(r"\d{1,2}:\d{2}\b", p.strip())]
    if len(paras) < 7:
        return
    short = [p for p in paras if len(re.findall(r"[.!?](\s|$)", p)) <= 1 and len(p.split()) <= 14]
    if len(short) / len(paras) >= 0.7:
        errors.append(f"{where}: broetry ({len(short)}/{len(paras)} lines are one short sentence); write paragraphs")


def triples(where, text):
    n = len(re.findall(r"\b[\w'-]+(?: [\w'-]+){0,3}, [\w'-]+(?: [\w'-]+){0,3},? and [\w'-]+", text))
    if n > 1:
        warnings.append(f"{where}: {n} lists of three; keep one per post")

errors, warnings = [], []


def scan(where, text):
    low = text.lower()
    for m in set(EMOJI.findall(text)):
        errors.append(f"{where}: emoji/icon {m!r} (U+{ord(m):04X})")
    if FANCY.search(text):
        errors.append(f"{where}: unicode bold/italic letters")
    if DASH.search(text):
        errors.append(f"{where}: em/en dash used as punctuation; use a full stop, comma or colon")
    for w in BANNED:
        if w in low:
            errors.append(f"{where}: stock phrase {w!r}")
    if low.count("!") > 1:
        warnings.append(f"{where}: {low.count('!')} exclamation marks; one at most")
    for rx, msg, sev in PATTERNS:
        if re.search(rx, low):
            (errors if sev == "error" else warnings).append(f"{where}: {msg}")


def x_len(t):
    return len(URL.sub("x" * 23, t))


def main():
    with open(sys.argv[1], encoding="utf-8") as f:
        posts = json.load(f)

    tw = posts.get("twitter")
    if tw:
        thread = tw.get("thread") or [tw.get("text", "")]
        for i, t in enumerate(thread, 1):
            scan(f"x[{i}]", t)
            n = x_len(t)
            if n > 280:
                errors.append(f"x[{i}]: {n} chars (max 280, URLs count 23)")
        tags = sum(len(re.findall(r"(?<!\w)#\w+", t)) for t in thread)
        if tags > 2:
            warnings.append(f"x: {tags} hashtags; 0-2 reads more human")

    li = posts.get("linkedin")
    if li:
        t = li.get("text", "")
        scan("linkedin", t)
        broetry("linkedin", t)
        triples("linkedin", t)
        if len(t) > 3000:
            errors.append(f"linkedin: {len(t)} chars (max 3000)")
        if len(t) < 600:
            warnings.append(f"linkedin: only {len(t)} chars; 900-1600 usually performs best")
        first = t.split("\n\n")[0]
        if len(first) > 210:
            warnings.append("linkedin: first paragraph runs past the ~210-char 'see more' fold")
        tags = len(re.findall(r"(?<!\w)#\w+", t))
        if tags > 5:
            warnings.append(f"linkedin: {tags} hashtags; use 3-5")

    yt = posts.get("youtube")
    if yt:
        title, desc, tags = yt.get("title", ""), yt.get("description", ""), yt.get("tags", [])
        scan("youtube.title", title)
        scan("youtube.description", desc)
        broetry("youtube.description", desc)
        if not 1 <= len(title) <= 100:
            errors.append(f"youtube.title: {len(title)} chars (1-100)")
        elif len(title) > 70:
            warnings.append(f"youtube.title: {len(title)} chars; over ~70 gets cut in search")
        if len(desc) > 5000:
            errors.append(f"youtube.description: {len(desc)} chars (max 5000)")
        if "<" in title + desc or ">" in title + desc:
            errors.append("youtube: '<' or '>' is not allowed in title/description")
        total = sum(len(x) + (2 if " " in x else 0) for x in tags) + max(len(tags) - 1, 0)
        if total > 500:
            errors.append(f"youtube.tags: {total} chars (max 500)")
        if not yt.get("categoryId"):
            errors.append("youtube.categoryId missing (28 Science & Technology, 27 Education, 22 People & Blogs)")

    blog = posts.get("blog")
    if blog:
        t = blog.get("text", "")
        scan("blog", t)
        broetry("blog", t)
    for i, line in enumerate((posts.get("video") or {}).get("voiceover", []), 1):
        scan(f"video.vo[{i}]", line)
    for i, line in enumerate((posts.get("video") or {}).get("overlays", []), 1):
        scan(f"video.overlay[{i}]", line)
        if len(line.split()) > 10:
            warnings.append(f"video.overlay[{i}]: {len(line.split())} words; 2 lines x 3-5 words max")

    if posts.get("hooks"):
        import titles  # same folder; it scans with its own copy of this module
        e, w = titles.check_hooks(posts["hooks"])
        errors.extend(e)
        warnings.extend(w)

    for w in warnings:
        print("WARN ", w)
    for e in errors:
        print("ERROR", e)
    print("OK" if not errors else f"{len(errors)} error(s)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
