<p align="center">
  <img src="docs/assets/banner.jpg" alt="social-post: one prompt, every channel. Thread, LinkedIn post, posters, video and blog from one prompt, saved as drafts" width="100%">
</p>

<h1 align="center">social-post</h1>

<p align="center">
  <a href="https://www.linkedin.com/in/sarivoli/"><img src="https://img.shields.io/badge/LinkedIn-sarivoli-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn"></a>
  <a href="https://www.youtube.com/@arivoliin"><img src="https://img.shields.io/badge/YouTube-%40arivoliin-FF0000?style=for-the-badge&logo=youtube&logoColor=white" alt="YouTube"></a>
  <a href="https://www.arivoli.in/post/socialpostskill"><img src="https://img.shields.io/badge/Blog-arivoli.in-F57C00?style=for-the-badge&logo=rss&logoColor=white" alt="Blog"></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-1.3.0-7C3AED" alt="Version 1.3.0">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-16A34A" alt="License: MIT"></a>
  <img src="https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/Claude%20Code-skill-D97757?logo=claude&logoColor=white" alt="Claude Code skill">
  <img src="https://img.shields.io/badge/X%20%2B%20LinkedIn-threads%20%26%20posts-000000?logo=x&logoColor=white" alt="X and LinkedIn">
  <img src="https://img.shields.io/badge/YouTube-Shorts%20%26%20videos-FF0000?logo=youtube&logoColor=white" alt="YouTube">
  <img src="https://img.shields.io/badge/Buffer%20%2B%20Wix-drafts%20only-231F20?logo=buffer&logoColor=white" alt="Buffer and Wix drafts only">
  <a href="https://github.com/sarivoli/social-post-skill/stargazers"><img src="https://img.shields.io/github/stars/sarivoli/social-post-skill?style=social" alt="GitHub stars"></a>
</p>

A Claude Code skill that turns a topic, a project or a release into a
complete content package for **every channel at once**, written in your voice
and saved as **drafts** you publish yourself.

Say *"create a post about our v2 release"*. It reads the project, picks a
hook, writes an X thread and a LinkedIn post, renders three posters with the
house comic characters, plans the YouTube Short or video, animates a comic trailer
with voice-over, drafts a Wix blog article, and saves everything to Buffer and Wix as drafts. A checker rejects
emojis, em dashes and the usual AI tells before anything is saved. **Nothing
is ever published, scheduled or queued by the skill.**

## Watch the trailer

<p align="center">
  <a href="https://youtube.com/shorts/4v3MD96O6Lk?feature=share" title="Watch the social-post trailer on YouTube">
    <img src="docs/assets/trailer-thumbnail.jpg" alt="Watch the social-post trailer on YouTube" width="720">
  </a>
  <br>
  <sub>▶ <a href="https://youtube.com/shorts/4v3MD96O6Lk?feature=share">Watch on YouTube</a> · 📝 <a href="https://www.arivoli.in/post/socialpostskill">Read the blog post</a></sub>
</p>

## Contents

- [Watch the trailer](#watch-the-trailer)
- [What's new in 1.3.0](#whats-new-in-130)
- [Samples](#samples)
- [Features](#features)
- [How the workflow runs](#how-the-workflow-runs)
- [Install](#install)
- [Configure](#configure)
- [Use](#use)
- [Posters and styles](#posters-and-styles)
- [Animated comic videos](#animated-comic-videos)
- [Characters](#characters)
- [Asset library](#asset-library)
- [Writing rules and the AI-tell checker](#writing-rules-and-the-ai-tell-checker)
- [Repository layout](#repository-layout)
- [Documentation](#documentation)
- [Requirements](#requirements)
- [Development](#development)

## What's new in 1.3.0

| Area | Change |
|------|--------|
| Titles board | Before anything is rendered, every title in the package gets 3-4 options in different hook styles: feed opener, poster punchline, thumbnail text, YouTube and Short titles, first spoken line, on-screen text, carousel cover and blog headline. You pick each one on a choice card (card 1b) |
| 15 hook styles | 11 new: POV, before/after, proof first, build in public, I tested it, versus, ranked, myth vs fact, nobody tells you, pattern break, question. Each with formulas and the titles it fits best (`skill/references/hooks.md`) |
| Checked titles | `titles.py` marks every option OK, WARN or ERROR against its length limit and the AI-tell rules; `check_post.py` checks the picks and now rejects clickbait ("you won't believe", "this changes everything") |
| Trend watch | A dated section of what works per platform now; Claude suggests updates after a web search, never silently |

**Upgrading:** `git pull`. Packages made before 1.3.0 still pass the checker;
the `hooks` section in `posts.json` is optional.

## Samples

Rendered from the specs in [`examples/`](examples) with placeholder branding.

<p align="center">
  <img src="docs/assets/sample-posters.jpg" alt="Sample 1:1 social post, 9:16 status and framed 16:9 YouTube thumbnail" width="100%">
</p>

**Thumbnail styles you choose from**

<p align="center">
  <img src="docs/assets/sample-thumbnail-styles.jpg" alt="YouTube thumbnail style options on one sheet" width="90%">
</p>

**Animated comic video scenes**

<p align="center">
  <img src="docs/assets/sample-video-scenes.jpg" alt="Two scenes of an animated comic video" width="90%">
</p>

## Features

- **Picked up in any session**: ask for a post, a social image, a carousel, a
  thumbnail, a Reel, a Short or a trailer and Claude uses the skill, even if
  you never name it (skill description, a standing rule in
  `~/.claude/CLAUDE.md`, and an optional prompt hook).
- **You decide, it recommends**: an intake round of choice cards (channels,
  poster style, which platforms get a video, video length from 15 s to 5 min,
  kind of video, hero, goal) becomes a brief you approve before any work.
  After that, every review point (hook, titles board, poster look, thumbnail style, video
  format and sizes, script, sound, cut, drafts) is a card with the
  recommended option first.
- **One prompt, every channel**: X thread, LinkedIn post or carousel,
  YouTube metadata, video script, Wix blog article and three posters from a
  single request.
- **Sounds like you**: proven hook formulas filled with real facts from your
  project, never invented numbers. Each post uses a hook family the last one
  did not.
- **You pick every title**: a titles board gives 3-4 options in different hook
  styles (POV, before/after, proof first, versus, ranked, myth vs fact, build in
  public and more) for the feed opener, poster, thumbnail, YouTube and Short
  titles, first spoken line and on-screen text, each checked against its length
  limit, before anything is rendered.
- **Three posters, no designer**: a square (1:1) image for X, LinkedIn and the
  blog, a WhatsApp status (9:16) and a YouTube thumbnail (16:9, inset in a
  rounded-corner frame) from one `card.json`, in four house styles and four
  compositions.
- **You pick the thumbnail style**: before the YouTube thumbnail is made, the
  skill renders it in every style with your real copy and asks you to choose
  on a selectable card.
- **LinkedIn carousels**: swipeable slides plus the PDF document, built from
  proven frameworks (checklists, how-tos, before/after).
- **Videos for every platform**: Shorts, Reels and TikToks, teaser cuts,
  trailers, explainers up to 5 minutes, release videos, poster slideshows and
  captioned clips of your own footage, each in 9:16, 16:9 and 1:1. A script
  table to approve first, then title, description, chapters and tags.
- **Video finishing without an editor**: burned-in captions with the key word
  highlighted (plus the `.srt` for YouTube), reframing between sizes without
  black bars, logo bug and end card, 15/30/60 s cuts.
- **Product screen showcases**: your UI rebuilt in glass windows that tilt in
  3D, with a cursor, typing, focus lift and smooth hand-overs, in every size.
- **Animated comic videos**: trailers, explainers and Shorts where Dev and
  Maya act out the message, with speech bubbles, slammed captions, posters
  flying in, a typing terminal, voice-over, a music bed ducked under the
  voice and your logo, in 16:9 and 9:16 from one scene list.
- **Comic characters**: Dev and Maya come with nine poses each and act out
  your launch. Make your own from one 3x3 expression sheet.
- **Release posts from git**: inside a project repo, "ship post for v1.9"
  reads the commit log and diff stat and only uses numbers the commits prove.
- **AI-tell checker**: `check_post.py` rejects emojis, icon characters,
  unicode bold, em dashes, broetry, stacked triples and stock hype phrases.
- **Blog drafts on Wix**: a long-form article saved as an unpublished draft
  post.
- **Content strategy**: content pillars with a weekly rotation, so "create
  this week's post" knows what to write about.
- **Asset library**: logos, photos, characters and product posters, picked
  least-recently-used so consecutive posts look different.
- **Drafts only, always**: Buffer drafts and unpublished Wix posts. If a
  draft cannot be made, the skill says so; it never falls back to scheduling.
- **Prerequisite doctor**: `doctor.py` checks Chrome, ffmpeg, Python
  packages, the character library and your config, and prints the fix.
- **Your data stays yours**: names, handles, logo and site IDs live in
  `~/.config/social-post/brand.json`, never in the skill.

## How the workflow runs

| Step | What happens | Output |
|------|--------------|--------|
| 0. Strategy | Assigns a content pillar and picks the format (single post, ship post, carousel, video, repurpose) | pillar + format |
| 1. Gather context | Reads the README, changelog, package metadata, git log and past posts; finds the product logo | audience, one thing to remember, proof |
| 1a. Intake and brief | Choice cards for channels, poster style, video platforms and length, kind of video, hero, goal; **you approve the brief** before anything is made | `brief.json`, `brief.md` |
| 2. Write | 2-3 hooks for **you to pick**, then a titles board for every title, then X thread, LinkedIn post, YouTube metadata, blog and script; runs the AI-tell checker until `OK` | `posts.json` |
| 3. Posters | Renders 2-3 looks of the 1:1 social image for **you to pick**, then the 9:16 status (or 1:1 carousel slides + PDF); for YouTube, shows every thumbnail style and **asks you to pick one**, then renders the framed 16:9 thumbnail | `social.png`, `status.png`, `thumbnail.jpg` |
| 4. Video | Format and sizes, script, sound and final cut, each **picked by you** on a card; animated comic render or your footage, then captions, reframe, logo and end card | `script.md`, `.mp4`, `.srt` |
| 5. Blog | Long-form article on Wix as an unpublished draft | Wix draft post |
| 6. Drafts | Shows the final package and **asks before** hosting media and creating Buffer drafts | Buffer drafts |
| 7. Report | Saves the package folder and lists what to review and publish | `~/social-posts/<project>/<date>-<slug>/` |

Each step can also be asked for on its own ("just the posters", "only a
LinkedIn post").

## Install

### From a clone (macOS, Linux)

Needs Git, Python 3.9+ and [Claude Code](https://claude.com/claude-code).

```bash
git clone https://github.com/sarivoli/social-post-skill.git
cd social-post-skill
python3 install.py --link
```

`--link` symlinks the skill, so `git pull` updates it in place. Without it
the skill is copied (re-run the installer to update).

```powershell
# Windows (copy mode)
git clone https://github.com/sarivoli/social-post-skill.git
cd social-post-skill
py -3 install.py
```

Or just tell Claude Code: *"Clone https://github.com/sarivoli/social-post-skill
and install it with install.py --link"*.

The installer creates:

| Path | What |
|---|---|
| `~/.claude/skills/social-post/` | the skill, global: every Claude Code session on this machine sees it |
| `~/.claude/CLAUDE.md` | a short standing rule in a marked block, so Claude uses the skill for any social post, image or video request even when you do not name it (backed up first; skip with `--no-claude-md`) |
| `~/.config/social-post/brand.json` | **your** settings: name, handles, logo, Wix site, library path. Never part of the repo. |
| `~/social-posts/library/` | your asset library (logos, photos, characters, posters), with Dev and Maya pre-installed |
| `~/social-posts/<project>/<date>-<slug>/` | one folder per generated package (created when you use it) |

Check the prerequisites (and install missing Python packages with `--fix`):

```bash
python3 skill/scripts/doctor.py
```

Other installer options:

```bash
python3 install.py --help           # all options; installs nothing
python3 install.py --target DIR     # install the skill somewhere else
python3 install.py --hook           # also add a prompt hook that reminds Claude to use the skill
python3 install.py --no-claude-md   # do not add the standing rule to ~/.claude/CLAUDE.md
python3 install.py --uninstall      # remove the skill, the rule block and the hook (keeps your config and library)
```

### As a Claude Code plugin

```
/plugin marketplace add sarivoli/social-post-skill
/plugin install social-post@social-post-skill
```

The plugin bundles the skill and the prompt hook. Run `python3 install.py`
from a clone as well if you want the starter characters copied into your
library and the brand config created. Use either the plugin or the
`~/.claude/skills` install, not both, or the skill shows up twice.

### Choice cards

Before any work, an intake round of cards asks which channels to cover, the
poster style (comic characters, your real face, product/demo window, bold
typographic, geometric, generated illustration, or your own idea), which
platforms get a video and how long it should be (15 s to 5 min), the kind of
video, the hero and the goal. `brief.py` turns the answers into a brief that
lists every post, image and video cut; work starts when you approve it.

After that, at each review point (the hook, every title on the titles board, the poster look, the
thumbnail style, the video format and sizes, the script, the sound, the video
cut, and creating the drafts) the skill shows the options and asks you on a
choice card with its recommendation first, then waits for your pick.

## Configure

Edit `~/.config/social-post/brand.json` (a copy of
[`skill/assets/brand.example.json`](skill/assets/brand.example.json)):

| Key | Controls |
|-----|----------|
| `author`, `website`, `monogram` | Who the posts are from |
| `handles` | X, LinkedIn and YouTube handles |
| `youtube_footer` | Links appended to every YouTube description |
| `logo` | Path to your logo PNG/SVG, shown on every poster and video |
| `style` | Poster style: `pop` (default), `aurora`, `brutal`, `noir` |
| `wix` | Blog site, author and categories; filled in the first time you ask for a blog post |
| `library` | Where your assets live (put it in a synced drive to share across machines) |
| `overrides` | Per-key tweaks for the house style |

Content pillars and the weekly rotation live in `~/social-posts/pillars.json`;
the skill asks you the pillar questions the first time.

### Connectors (MCP)

All optional. Add them in Claude under **Settings > Connectors**; the skill
uses whichever are connected and skips the rest.

| Connector | Used for |
|-----------|----------|
| [Buffer](https://buffer.com) | X, LinkedIn and YouTube **drafts** (never published) |
| [ElevenLabs](https://elevenlabs.io) | Voice-over for the comic trailers (`vo` lines in a video spec). Custom connector URL: `https://api.elevenlabs.io/v1/mcp` |
| [Wix](https://www.wix.com) | Blog **draft** posts, and hosting images for Buffer |
| [Picsart](https://picsart.com) | Hosting media for Buffer, photo and video edits |
| [Canva](https://www.canva.com) | Resizing and editing posters as Canva designs |
| [Figma](https://www.figma.com) | Generating new characters and poster layouts |

Without connectors the skill still writes everything into the package
folder for you to post by hand.

## Use

In Claude Code, anywhere:

- "create a post about why AI demos fail in enterprise"
- "create this week's post" (follows your pillar rotation)
- "ship post for the v1.9 release" (inside the project repo)
- "make a carousel: 5 Jira habits for honest sprints"
- "plan a 2-minute YouTube video and a Short for the new feature"
- "make a 30-second animated trailer for the launch with Dev and Maya"
- "announce the new installer on LinkedIn and X"
- "make a reel and a YouTube Short for the v2 release"
- "turn this carousel into a 20-second video for Instagram"
- "caption and brand my demo recording at ~/Videos/demo.mp4 for LinkedIn and TikTok"

The scripts can also be run on their own:

```bash
cd ~/.claude/skills/social-post/scripts
python3 render_card.py card.json --all             # social (1:1), status (9:16), thumbnail (16:9, framed)
python3 render_card.py card.json --thumbnail-options   # every thumbnail style + a sheet to choose from
python3 render_card.py card.json --all --thumbnail-style behind   # render the chosen style
python3 render_card.py card.json --style brutal    # preview another style
python3 render_card.py carousel.json --carousel    # slide-NN.png + carousel.pdf
python3 animate.py trailer.json --out trailer.mp4  # animated comic video (16:9)
python3 animate.py trailer.json --size 9:16 --out short.mp4
python3 animate.py trailer.json --still 4.2 --out frame.png   # check one frame
python3 animate.py trailer.json --sizes 16:9,9:16,1:1 --srt --out v.mp4   # every size + subtitles
python3 animate.py trailer.json --teaser --size 9:16 --out teaser.mp4    # scenes marked "teaser"
python3 animate.py trailer.json --contact-sheet --out sheet.png           # one still per scene
python3 video_tools.py captions in.mp4 --cues lines.srt --accent red      # burned-in captions + .srt
python3 video_tools.py reframe in.mp4 --to 9:16,1:1 --focus 0.6           # no letterbox
python3 video_tools.py brand in.mp4 --end-card example.com/tool --handle @me
python3 video_tools.py slideshow slide-*.png --size 9:16 --sec 3 --out carousel.mp4
python3 video_tools.py cut final.mp4 --lengths 15,30,60
python3 brief.py brief.json                        # intake answers -> brief.md
python3 titles.py titles.json                      # titles board: every title option, checked
python3 doctor.py                                  # prerequisites, with fixes
python3 check_post.py posts.json                   # AI-tell linter, prints OK when clean
python3 library.py scan                            # register new assets
python3 library.py pick --kind character --tags female,celebrate
python3 cut_sheet.py sheet.png --out DIR --name dev --poses smile,celebrate,...   # sheet -> poses
```

## Posters and styles

Every post gets three posters from one `card.json`:

| Format | Size | Where |
|--------|------|-------|
| `social` | 1:1 (1080x1080) | X, LinkedIn (posts and carousel slides), blog cover |
| `status` | 9:16 (1080x1920) | WhatsApp status |
| `thumbnail` | 16:9 (1280x720), rounded-corner frame | YouTube thumbnail |

The YouTube thumbnail style (`side`, `left`, `behind`, `center`, `window`,
`number`) is chosen by you from a sheet of previews each time; the frame is
set with `frame` in `card.json` or `thumbnail_frame` in your brand config.

| Composition | Use when |
|-------------|----------|
| `side` | Default: headline and details next to the character |
| `left` | Mirror of `side`, for variety after a `side` post |
| `behind` | One punchy word or version carries the post ("SHIP IT", "v2.0") |
| `center` | A celebration, milestone or character-led message |

Styles: `pop`, `aurora`, `brutal`, `noir`. Heroes can be a house character,
a terminal `window` with real commands, a big `number`, or your own photo.
Spec and rules: [skill/references/card-design.md](skill/references/card-design.md).

## Animated comic videos

`animate.py` renders a scene list (JSON) into an MP4, 16:9 or 9:16 from the
same scenes:

- comic wipes, Dev and Maya popping in and talking, speech bubbles
- slammed captions, SFX bursts, posters flying in, a typing terminal
- X, LinkedIn and YouTube icons inline in text and as big pops
- per-scene voice-over files (scenes stretch to fit the line)
- a music file looped and ducked under the voice, or a generated music bed
- a corner watermark and your logo; the mix is normalized to -14 LUFS

The video step always starts with a script table you approve. Spec and
keys: [skill/references/animation.md](skill/references/animation.md).

| Tool | Used for |
|------|----------|
| `skill/scripts/render_card.py` | Posters in 1:1, 9:16 and framed 16:9, thumbnail style options, carousels |
| `skill/scripts/animate.py` | Animated comic videos with voice-over, music and logo, in every size |
| `skill/scripts/video_tools.py` | Captions, reframe, logo and end card, slideshows, cuts |
| `skill/scripts/cut_sheet.py` | Character sheets into transparent poses |
| [canvas-design](https://github.com/anthropics/skills/tree/main/skills/canvas-design) skill | One-off poster art |
| image-generation skill (in Claude, under **Settings > Capabilities**) | Prompting image models for new characters and backgrounds |
| [Kevin MacLeod, incompetech.com](https://incompetech.com/music/royalty-free/music.html) | Royalty-free trailer music (CC BY 4.0: credit it in every description) |


### More video formats

Shorts and Reels, teaser cuts, trailers, explainers, release videos, carousel
slideshows and captioned clips from your own footage. `animate.py --sizes
16:9,9:16,1:1` renders every size from one scene list, `--teaser` the short
cut and `--contact-sheet` one still per scene for review. `video_tools.py`
burns captions (and writes the `.srt`), reframes without letterboxing, adds
the logo bug and end card, turns slides into a video and cuts 15/30/60 s
versions. Details: [skill/references/video-formats.md](skill/references/video-formats.md).

| Format | Length | Sizes |
|---|---|---|
| Short / Reel / TikTok | 15-60 s | 9:16 |
| Teaser cut | 6-15 s | 9:16, 1:1 |
| Trailer / launch | 25-45 s | 16:9 + 9:16 |
| Explainer | 1-5 min | 16:9 (+ a 9:16 cut) |
| Release video | 20-40 s | 16:9 + 9:16 |
| Poster / carousel slideshow | 10-30 s | 1:1, 9:16 |
| Captioned clip from your footage | any | any |

Order matters: change the size first, then burn captions, then add the logo.

## Screen showcase scenes

Give a scene a `showcase` key to show a product as a launch film does, not as a
zoomed screenshot. Ten UI types (prompt, terminal, choices, table, list, post,
thread, image, gallery, phone), five motions and a light or dark theme. A video
with showcase scenes keeps one look throughout: character scenes use the same
background, headline font and accent. See
[examples/showcase.json](examples/showcase.json) and
[skill/references/screen-showcase.md](skill/references/screen-showcase.md).

<p align="center">
  <img src="docs/assets/sample-showcase.jpg" alt="A typing terminal, a summary with a cursor, and a character scene in the same look" width="100%">
</p>

## Characters

Dev and Maya come with nine poses each: smile, celebrate, thinking,
surprised, pointing, facepalm, arms crossed, laptop and thumbs up. The skill
matches the pose to the hook and alternates the two across posts.

To make your own, follow
[skill/references/characters.md](skill/references/characters.md): generate
one 3x3 expression sheet per character, then cut it into transparent poses
with `skill/scripts/cut_sheet.py`.

## Asset library

`~/social-posts/library/` holds `logos/creator`, `logos/products/<project>`,
`photos/`, `characters/`, `backgrounds/` and product `posters/`. Drop files in,
run `library.py scan`, and the skill picks the least recently used asset that
matches, so consecutive posts look different. Outside images are only used
with a clear free commercial licence (CC0, Unsplash, Pexels, unDraw, Open
Peeps), recorded with `library.py meta`.

## Writing rules and the AI-tell checker

The copy follows [skill/references/writing-style.md](skill/references/writing-style.md):
hook formulas filled with real facts, links in the body (never "link in
the first comment"), and none of the listed AI tells. `check_post.py`
enforces it and must print `OK` before any draft is saved:

- no emojis, icon characters or unicode bold
- no em dashes
- no broetry (one-sentence paragraphs stacked down the page)
- no stacked triples, contrast reveals ("it's not X, it's Y") or stock AI phrases
- platform limits, such as X tweet length

## Repository layout

| Path | What |
|------|------|
| `install.py` | Installer, upgrade and uninstall |
| `skill/SKILL.md` | The workflow Claude follows |
| `skill/references/` | Decision cards and intake, video formats, animation, writing style, hooks, post templates, channels, video, carousel, blog, card design, characters, strategy, ship posts |
| `skill/scripts/brief.py` | Turns the intake answers into the brief you approve |
| `skill/scripts/render_card.py` | Posters, carousels and the carousel PDF |
| `skill/scripts/animate.py` | Animated comic videos (MP4, 16:9, 9:16 and 1:1; teaser, contact sheet, subtitles) |
| `skill/scripts/showcase.py` | Glass product-UI scenes for the animator |
| `skill/scripts/video_tools.py` | Captions, reframe, logo and end card, slideshow, cuts (ffmpeg) |
| `skill/hooks/social_post_hint.py` | Prompt hook that reminds Claude to use the skill |
| `.claude-plugin/`, `hooks/hooks.json` | Plugin and marketplace manifests |
| `skill/scripts/check_post.py` | AI-tell linter |
| `skill/scripts/library.py` | Asset library |
| `skill/scripts/cut_sheet.py` | Cuts character expression sheets into poses |
| `skill/scripts/doctor.py` | Prerequisite check with fixes |
| `skill/scripts/sp_config.py` | Where the personal config lives |
| `skill/assets/` | `brand.example.json`, the starter characters and platform icons |
| `examples/` | Sample card specs and posts (tests and preview) |
| `tests/` | Unit and render tests |
| `dev/preview.py` | Renders every example into `build/preview/sheet.png` |
| `CLAUDE.md` | Rules for Claude when editing this repo |

## Documentation

- [skill/SKILL.md](skill/SKILL.md): the full workflow and hard rules.
- [skill/references/](skill/references): one guide per topic, loaded on demand.
- [skill/references/decisions.md](skill/references/decisions.md): the intake questions and every choice card.
- [skill/references/video-formats.md](skill/references/video-formats.md): video formats, sizes and the finishing pipeline.
- [CLAUDE.md](CLAUDE.md): how to change the skill safely.
- [SECURITY.md](SECURITY.md): how to report a vulnerability.
- [Blog: social-post skill](https://www.arivoli.in/post/socialpostskill): the story behind it.

## Requirements

- [Claude Code](https://claude.com/claude-code) (the skill lives in `~/.claude/skills/`)
- Python 3.9+ with [Pillow](https://pypi.org/project/pillow/)
- Google Chrome or Chromium on `PATH` (renders the posters)
- For videos: [ffmpeg](https://ffmpeg.org/download.html) (with libass for
  captions, included in the usual builds), and for animated videos the
  Python packages [numpy](https://pypi.org/project/numpy/) and
  [playwright](https://pypi.org/project/playwright/) (Playwright drives your
  installed Chrome; no browser download)
- Optional: Buffer, ElevenLabs, Wix, Picsart, Canva and Figma connectors in Claude
- Optional fonts: Inter / Inter Display (the posters fall back to system sans-serif)

## Development

```bash
python3 -m unittest discover -s tests -v
python3 dev/preview.py --example     # then open build/preview/sheet.png
```

With `--link` the installed skill *is* this repo's `skill/` folder, so edits
are live in the next Claude Code session. Open the repo in Claude Code and
`CLAUDE.md` tells it the rules. CI runs the same tests on every push and pull
request.

## License

Released under the [MIT License](LICENSE). Copyright (c) 2026 Arivoli
Sithananthan. The starter characters are included under the same licence.
