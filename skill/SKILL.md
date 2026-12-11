---
name: social-post
description: Makes social media posts, images and videos, saved as drafts and never published. Use it whenever the user wants a post, thread, caption or announcement for LinkedIn, X/Twitter, Instagram, Threads, YouTube, TikTok, WhatsApp status or a blog; a social image, poster, banner, carousel, cover or YouTube thumbnail; or a video: Short, Reel, TikTok, trailer, teaser, promo, explainer, demo or release video, captions or voice-over. Triggers include "create/make/write a post", "post about", "announce", "ship post", "social post for this release", "LinkedIn post", "tweet", "carousel", "thumbnail", "make a reel/short/trailer", "generate a video/image for social", or sharing a video to publish. Use this skill even when it is not named. Writes human copy with no AI tells, renders branded 1:1, 9:16 and 16:9 posters with the house comic characters, animates comic videos in every aspect ratio, and asks the user at each decision with a choice card.
---

# Social content package

One request in, one complete package out, all saved as **drafts**. The user
publishes manually. You never publish, schedule or queue.

## Hard rules

1. **Drafts only.** Buffer `create_post` always has `saveToDraft: true` and
   `schedulingType: "automatic"`; never `mode: "shareNow"`/`"shareNext"`, never
   `addPostToQueue`; never edit or delete a post you did not create in this
   session. Wix blog posts are unpublished draft posts. If a draft cannot be
   made, say so; never fall back to scheduling or publishing.
2. **Human voice.** Follow `references/writing-style.md`: hook formulas filled
   with real facts, none of the listed AI tells, no emojis or icon characters,
   no unicode bold, no em dashes. `scripts/check_post.py` must print `OK`.
3. **Fixed sizes per platform**, all from one `card.json`: `social.png`
   **1:1** 1080x1080 for X, LinkedIn (posts and carousel slides) and the blog
   cover; `status.png` 1080x1920 (WhatsApp status); `thumbnail.jpg` **16:9**
   1280x720 for YouTube, with the artwork inset in a rounded-corner frame, never
   edge to edge. Never post a 4:5 or 16:9 image to X, LinkedIn or the blog.
   **The YouTube thumbnail style is the user's choice**: before rendering it,
   ask with a choice card (step 3a). The hero is a house comic character (Dev or
   Maya) **every time**, unless the user says in this request to use their
   photo. **Every video carries the logo.**
4. **All links and references in the body.** Never a first comment, "link in
   comments" or "link in bio".
5. **The user decides at every review point.** The intake brief, hook, every
   title (the titles board), visuals,
   thumbnail style, video format, sizes, script, voice and music, video cut and
   the drafts are each a **choice card**: show the options, ask with the
   **AskUserQuestion** tool (recommended option first), and wait for the
   answer. How, and the list of points: `references/decisions.md`.
6. **Facts only from context.** Numbers, features and versions come from the
   project, the commits, the user or a source you read. No invented stats,
   users, testimonials, results, or claims about user behaviour nobody reported.

## Workflow

Decision cards (`references/decisions.md`) are marked **[card N]** below.

Prerequisites: `python3 ~/.claude/skills/social-post/scripts/doctor.py` reports
what is missing (Chrome, ffmpeg, Pillow, numpy, Playwright, characters, config)
and how to fix it. Run it once when a render fails.

### 0. Strategy: pillar and format

Read `references/strategy.md` and `~/social-posts/pillars.json`.
- Assign the post to a pillar (record `"pillar"` in posts.json). If that
  pillar's development answers are still `"open"`, ask the user the open ones
  once, in one short message, and continue with what you have.
- Pick the format: single post, **ship post** (release/merged PR/deploy ->
  `references/ship-post.md`), **carousel** (framework/checklist/how-to ->
  `references/carousel-frameworks.md`), **video** (demo/tutorial/launch ->
  `references/video.md`), or **repurpose** an existing long piece into atoms.
  The user's words win; otherwise choose from the table in strategy.md.

### 1. Gather context (automatically, before writing a word)

- **Inside a project folder:** `README*`, `CHANGELOG*`/`RELEASE*`, docs index,
  package metadata for name, version, description, homepage. For a release:
  follow `ship-post.md` (git log + diff stat + one question to the developer).
  Public URL from `gh repo view --json url,visibility` (link only if PUBLIC) or
  the homepage field.
- **Product logo:** the library (`logos/products/<slug>/`), then the repo
  (`logo*`, `icon*`, `assets/`, `media/`, `images/`, `.github/`); copy a repo
  logo into the library for next time.
- **A topic with no project:** the user's message and any links they give. Ask
  one short question only if the core point is unclear.
- **Past posts:** `~/social-posts/<project>/` for the hooks, hook families,
  colours, compositions and poses already used.

Then decide in one line each: the *audience*, the *one thing* they should
remember, and the *proof* (a concrete detail, number or before/after).

### 1a. Intake and brief, before any work **[card 0]**

Ask the intake cards (`references/decisions.md` -> Intake): the channels, the
poster style (comic, real face, product, bold, geometric, illustration, or the
user's own), video on which platforms, video length (15 s to 5 min), the kind
of video, the hero, the goal and tone. Recommend from the context and the last
brief; skip what the request already says. Save `brief.json`, run
`scripts/brief.py brief.json`, show `brief.md` and ask "Start with this
brief?". Start only on approval; the brief decides the channels, the poster
look and the video for every later step.

### 2. Write the copy

Read `references/writing-style.md` (hooks, AI tells), `references/post-templates.md`
and `references/channels.md`. Write 2-3 opening lines from hook families not used in the
project's last post, each filled with a real fact, and let the user pick
**[card 1]**. Then write from the chosen hook:

- **X:** thread of 3-6 tweets (or one tweet for small news); tweet 1 = hook +
  image; links in the last tweet (or where referenced).
- **LinkedIn:** ~900-1600 characters, paragraphs (not broetry), hook before the
  fold, links in the body, 3-5 hashtags on the last line. For a carousel: a short
  post (hook + why to swipe + link) plus the deck.
- **YouTube:** title, description (chapters if known), tags, category, privacy,
  made-for-kids, video type (`channels.md`, `video.md`).
- **Blog** (step 5) and **video script** (step 4) when part of the package.

**Titles board [card 1b]:** before anything is rendered, every title the
package needs (feed opener, poster punchline, thumbnail text, YouTube and Short
titles, first spoken line, on-screen text, carousel cover, blog headline) gets
3-4 options in different hook styles. Read `references/hooks.md`, write
`titles.json`, run `scripts/titles.py titles.json`, show `titles-board.md`, ask
one question per title, and record the picks with `titles.py --pick ... --into
posts.json`. The picks are the titles every later step uses.

Save to `posts.json` (shape in `scripts/check_post.py`; include `pillar`,
`hook_family`, and `blog`/`video` sections when present) and run
`python3 ~/.claude/skills/social-post/scripts/check_post.py posts.json`.
Fix every ERROR; rewrite to clear warnings where sensible; re-run until `OK`.

### 3. Make the posters

Read `references/card-design.md` and `references/characters.md`. The poster
title is the `poster` pick from the titles board (a punchline, not a
description); the thumbnail headline is the `thumbnail` pick. Write `card.json` and render:

```bash
python3 ~/.claude/skills/social-post/scripts/render_card.py card.json --all
```

It writes `social.png` (1:1), `status.png` (9:16) and `thumbnail.png/.jpg`
(16:9, framed, in `thumbnail_style`). **Look at all three**
(Read them): nothing overflows, collides, hides behind the character or disc,
or leaves one word alone on a line. Fix copy or composition, not the design.

**Composition** (per format, chosen from the content):

| `composition` | Use when | Formats |
|---|---|---|
| `side` | default; headline + details next to the character | thumbnail (char right), social/status (char right, chips left) |
| `left` | the project's previous post used `side`; mirror for variety | thumbnail; add `"flip": true` to the hero for pointing poses |
| `behind` | one punchy word or version carries the post ("SHIP IT", "v2.0", "100K"): set `big_word` | all (great for releases) |
| `center` | a celebration, milestone or character-led message | all (default for social/status) |

Top-level keys apply to all formats; `thumbnail` / `social` / `status` objects
override per format, e.g. `{"composition": "side", "status": {"composition": "behind", "big_word": "v2.0"}}`.
Rotate colours, compositions and poses across a project's posts. Render
`social.png` in 2-3 compositions or heroes and let the user pick **[card 2]**
before rendering the rest.

**Carousel:** write `carousel.json` per `carousel-frameworks.md` and run
`render_card.py carousel.json --carousel` (1:1 slides + `carousel.pdf`). Check every slide.

### 3a. YouTube thumbnail: the user picks the style **[card 3]**

Whenever the package has a YouTube part (a video, a Short, or the user asks for
a thumbnail), the user chooses the thumbnail style **before** the final render.
Details and the style list: `references/card-design.md` -> "YouTube thumbnail".

1. Render every style with the real copy and hero:
   `render_card.py card.json --thumbnail-options` -> `thumbnail-options/<style>.jpg`
   and a labelled sheet `thumbnail-options.png`. Look at the sheet and drop any
   option that breaks (overflow, collisions).
2. Show the sheet to the user (send the file where the client can show it,
   otherwise give its path).
3. Ask with the **AskUserQuestion** tool: one question, "Which style for the
   YouTube thumbnail?", up to 4 options from the rendered styles (label = style
   name, description = its one-line `about` from `--list-thumbnail-styles`),
   the best fit for this post first with "(Recommended)". "Other" covers the
   rest (e.g. `left`, `number`). Without that tool, ask the same as a numbered
   list. Wait for the answer; do not pick for the user.
4. Set `"thumbnail_style": "<choice>"` in `card.json`, re-render
   (`render_card.py card.json --all`, or `--format thumbnail`), look at it, and
   record the style in posts.json so the next YouTube post can lead with a
   different one.

### 3b. Pick the visuals (every post looks different)

Library `~/social-posts/library`, indexed by `scripts/library.py` (`scan` first
if files were added):

1. **Creator logo** (always): `library.py pick --kind logo` -> `brand.logo`.
2. **Product logo** (post about a tool): `pick --kind product --project <slug>`
   -> `brand.product_logo`.
3. **Hero:** a house character by default, pose matched to the hook
   (`pick --kind character --tags <male|female>,<mood>`), alternating Dev and
   Maya. A `window` hero (real commands/output) or `number` hero only when the
   angle is a demo or a number; the creator's photo **only when the user asks in
   the request** (`pick --kind photo --transparent`). Characters and photos render
   as `"hero": {"type": "photo", "src": ...}`.
4. **Product posters** (`posters/`): a second image on X/LinkedIn and in the
   blog body for that product; style reference for new art. Never crop their text.
5. Record usage: `library.py use <path> --post <package-dir>`.

Outside images only with a clear free commercial licence (CC0, Unsplash,
Pexels, unDraw, Open Peeps) or generated for the post; never franchise
characters, celebrities, other companies' logos or watermarked stock. Ask before
downloading (file, source, licence) unless the request said to use stock; record
licence and source with `library.py meta`.

### 4. Video (Shorts, Reels, trailers, explainers, teasers, slideshows)

Read `references/video.md` (structures, script table, captions rules) and
`references/video-formats.md` (formats, sizes, the finishing pipeline).
1. **Format and sizes [cards 4 and 5]**: offer the matching rows of the format
   picker (Short/Reel, teaser, trailer, explainer, release video, slideshow,
   captioned footage) and the sizes (9:16, 16:9, 1:1), recommended first.
2. **Script [card 6]**: a video that shows a product uses **showcase**
   scenes for the screens (`references/screen-showcase.md`: art direction, UI
   types, motion), never zoomed flat screenshots; the card also settles light or
   dark. Write `script.md` (time / visual / voice-over /
   on-screen text) with the 3-second rule in the first row, house character
   poses for reactions, and the CTA. Put voice-over lines and overlays in
   posts.json `video` and run the checker. Show it and ask.
3. **Sound [card 7]**: generated bed (free), TTS voice-over (name the
   characters and credits), the user's track, or silent.
4. **Produce**: no footage -> an animated comic video (`references/animation.md`,
   `scripts/animate.py --sizes 16:9,9:16`, one scene list, every size native);
   footage -> `scripts/video_tools.py reframe` (never letterbox); slides ->
   `video_tools.py slideshow`; a requested style -> that video skill. Then
   `video_tools.py captions` (2 lines max, key word in the accent colour, `.srt`
   for YouTube) and `video_tools.py brand` (logo bug + end card). Size first,
   captions after, brand last.
5. **Cut [card 8]**: `animate.py --contact-sheet` (or frames from the files),
   Read it, show it with the teaser (`--teaser` or `video_tools.py cut`), and
   ask which cut to keep.
6. Metadata: Short title under 60 chars + `#Shorts`; 16:9 per `channels.md`
   with chapters and `thumbnail.jpg` (style picked on card 3).

Video sources: a file path or direct .mp4 URL is used as-is; a link to an
already-published YouTube video cannot be re-uploaded or edited (give the
metadata for YouTube Studio instead); no video yet -> deliver the script and the
other drafts, and ask for the footage.

### 5. Blog article on Wix (when the brand config has `wix.site_id`, or the user asks)

Read `references/blog-wix.md`. A 900-1800 word article in the same voice with
`social.png` (1:1) as cover, saved as an **unpublished draft** on the user's Wix site (site, author and
category from the brand config; first-time setup in blog-wix.md). Put its text in posts.json `blog` and run the checker.
Link the article from social posts only once it is live.

### 6. Host media and create Buffer drafts

Buffer needs public direct URLs: upload local files with Picsart
`picsart_upload_local_files` (run the returned command; URL in the printed JSON).
If hosting fails, create the drafts without media and tell the user which file
to attach.

Which file goes where: X and LinkedIn get `social.png` (1:1; LinkedIn carousel:
the `carousel.pdf` as a `document` asset instead); YouTube gets the video
(`thumbnail.jpg`, 16:9 framed, goes in YouTube Studio); the Wix blog gets
`social.png` (1:1) as its cover;
`status.png` (and a 9:16 Short) is for WhatsApp status, which has no API: hand it
to the user.

0. **[card 9]** Show the final package (copy per channel, file per channel,
   YouTube fields) and ask "Create the drafts now?". Only on yes:
1. `get_account` -> organization id; `list_channels` -> channel id per `service`
   (`twitter`, `linkedin`, `youtube`); skip and report missing or disconnected ones.
2. One draft per channel (payloads in `references/channels.md`).
3. `list_posts` with `status: ["draft"]`: every new post shows `status: "draft"`
   and `dueAt: null`. Report anything else immediately.

### 7. Save the package and report

Save to `~/social-posts/<project-or-topic-slug>/<YYYY-MM-DD>-<slug>/`:
`posts.json`, `posts.md` (every channel's copy, YouTube fields, pillar and hook
family, thumbnail style), `card.json` + `social.png`, `status.png`,
`thumbnail.jpg`, and when made:
`blog.md`, `carousel.json` + slides + `carousel.pdf`, `script.md`, `video-*`,
`reddit.md`.

Report briefly: which drafts exist where, the posters (SendUserFile), the
YouTube metadata, anything skipped and why, and that nothing was published.

## Buffer free-plan limits (seen on this account)

- Never use LinkedIn `firstComment` (paid-only; links go in the body anyway).
- 3 channels; 10 scheduled posts per channel at a time.
- YouTube needs a video asset plus `metadata.youtube` type/title/categoryId.
