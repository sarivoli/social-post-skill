# Carousel frameworks (LinkedIn document posts)

A carousel is 5-10 slides at 1080x1080 (1:1), exported as one PDF and attached to a
LinkedIn draft as a `document` asset. Pick the framework **before** writing
slides. Render with:

```bash
python3 ~/.claude/skills/social-post/scripts/render_card.py carousel.json --carousel
```

(writes `slide-01.png ... slide-NN.png` and `carousel.pdf` next to carousel.json).

## Pick the framework

| Framework | Use when | Slides |
|---|---|---|
| Value-Stack | You have a set of useful items (tips, tools, rules) | 7-10 |
| Problem-Proof | You solved a specific painful problem and can show evidence | 6-8 |
| Hack List | Quick wins the reader can apply today | 6-9 |
| Rant Callout | A contrarian take with a better alternative | 5-7 |
| Demo Walkthrough | Showing a tool or feature step by step | 6-10 |

## Slide slots

**Value-Stack**
1. Cover: promise ("7 Jira habits that keep sprints honest") + character
2. Why this matters (one sentence, one stat if real)
3-8. One item per slide: name, one-line how, one-line why
9. Summary list of all items
10. CTA: link written out, "save this", who made it

**Problem-Proof**
1. Cover: the painful problem in the reader's words
2. What it costs (time, bugs, missed releases), real numbers only
3. Why the usual fix fails
4. What I did instead
5. Proof: screenshot description, command output, before/after
6. How to try it (steps)
7. CTA + link

**Hack List**
1. Cover: "[n] [things] that [outcome] in [short time]"
2-8. One hack per slide: the action in 5-8 words, then one line of detail
9. CTA + link

**Rant Callout**
1. Cover: the contrarian claim
2. The common advice, stated fairly
3. Where it breaks (your evidence)
4. What to do instead
5. The tradeoff, honestly
6. Question to the reader + link

**Demo Walkthrough**
1. Cover: the end result first
2. The setup in one line
3-8. One step per slide with the real command/screen as a `window` hero
9. Result
10. CTA + link

## carousel.json

```json
{
  "product": "Ticket360", "color": "blue",
  "slides": [
    {"lead": "7 habits", "title": "Sprints that stay honest.", "highlight": "honest.", "hero": {"type": "photo", "src": ".../maya-female-pointing-presenting-look.png"}, "composition": "center"},
    {"title": "Close the day with a 2-minute review.", "tag": "Blockers surface before stand-up, not during it.", "composition": "side",
     "hero": {"type": "window", "title": "ticket360", "lines": ["..."]}},
    {"title": "Save this for your next retro.", "tag": "github.com/... written out", "hero": {"type": "photo", "src": ".../dev-male-thumbs-up-wink-approve.png"}}
  ]
}
```

Top-level keys apply to every slide; each slide overrides. A page counter
("2/9") is added automatically. Use a character on the cover and the last slide;
use real windows/numbers in the middle.

## Platform notes and checklist

- LinkedIn shows the first slide as the preview: the cover must work alone.
- Max ~25 words per slide body; headline 3-8 words.
- Same colour for the whole deck; one character pose per slide, never repeated.
- The LinkedIn post text is a short version of the hook + why to swipe + link.
- Check every slide image, then the PDF page count, before attaching.
- Buffer: `assets: [{"document": {"url": <pdf url>, "title": <deck title>, "thumbnailUrl": <slide-01 url>}}]`.
