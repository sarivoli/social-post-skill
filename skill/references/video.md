# Video: Shorts (9:16) and 1-3 minute YouTube videos (16:9)

Short-form is the highest-reach format; a 1-3 minute 16:9 video is where a
demo or explainer gets searched and kept. For every video idea, decide which of
the two (or both) and write the script before anything is produced.

## Platform specs

| Platform | Optimal length | Aspect | Key difference |
|---|---|---|---|
| YouTube Shorts | 30-60 s | 9:16 (1080x1920) | YouTube SEO applies: searchable title |
| Instagram Reels | 15-30 s | 9:16 | Polished; rewards saves and shares |
| TikTok | 15-60 s | 9:16 | Trending sounds, raw feel |
| WhatsApp status | up to 60 s | 9:16 | Same file as the Short |
| YouTube video | 120-180 s | 16:9 (1920x1080) | YouTube SEO, chapters, end screen, custom thumbnail |

Connected here: YouTube (Buffer, `type: "short"` or `"regularVideo"`), X and
LinkedIn (native video upload as an asset). TikTok/Reels: hand the file to the user.

## The 3-second rule

Three hooks hit together in the first second:

```
[VISUAL HOOK] + [VERBAL HOOK] + [TEXT OVERLAY]
```

- Visual: motion or a striking frame: the end result, a house character
  (Dev/Maya) mid-reaction, a terminal doing something fast. Never a logo card.
- Verbal: the hook line from `writing-style.md`, spoken in the first breath.
- Text overlay: 3-6 words that restate the hook for sound-off viewers.

## Short structures (9:16)

**Problem-Solution (15-30 s)**
```
[0-3s]   Hook: state the problem
[3-10s]  Agitate: why it matters (a real cost)
[10-25s] Solution: the method, tool or tip, shown
[25-30s] CTA: what to do next
```

**List (30-60 s)**
```
[0-3s]   Hook: "[n] things that [outcome]"
[3-50s]  Items: one every 5-8 s, each with its own overlay
[50-60s] CTA
```

**Tutorial (30-60 s)**
```
[0-3s]   Hook: show the end result first
[3-8s]   "Here's how..."
[8-50s]  Steps: quick, clear, on screen
[50-60s] Result + CTA
```

## YouTube video structures (16:9, 120-180 s)

**Explainer (an idea or opinion)**
```
[0-5s]     Cold open: the hook line over the strongest visual
[5-15s]    Promise: what the viewer will know or be able to do by the end
[15-40s]   Context: the problem, a real example
[40-130s]  3 beats, 25-30 s each: claim -> example -> takeaway (overlay per beat)
[130-160s] Recap in one sentence + the honest limit
[160-180s] CTA + end screen (subscribe, related video)
```

**Demo / tutorial (a tool or feature)**
```
[0-5s]     The finished result on screen
[5-15s]    Who it is for and what it replaces
[15-25s]   Setup (install command on screen, link in description)
[25-140s]  4-6 steps, each: action on screen -> voice says why -> overlay names the step
[140-160s] Result + one limit
[160-180s] CTA + end screen
```

**Story / case study (a release or a postmortem)**
```
[0-8s]     "I almost..." / "Last week..." hook
[8-40s]    Setup: the situation and stakes
[40-110s]  Conflict: what went wrong, with real detail
[110-150s] Resolution: what changed, shown
[150-180s] Lesson + CTA + end screen
```

Long-form rules: change the picture every 3-6 s (cut, zoom, overlay, character
cutaway); chapters in the description (00:00 first, at least 3, each 10 s+);
end screen in the last 5-20 s; the custom thumbnail is `thumbnail.jpg` from the
poster set (16:9, rounded frame, style chosen by the user), with the same hook
as the title.

## Script deliverable (`script.md`)

Every video starts as a table the user approves before production:

| Time | Visual | Voice-over | On-screen text | Notes |
|---|---|---|---|---|
| 0:00-0:03 | Maya surprised pose, slam zoom; terminal output behind | "Five repos changed for one ticket." | 5 REPOS. 1 TICKET. | hook |

Plus: target length, format (Short / 16:9 / both), music mood, which house
character poses appear, and the CTA.

## Captions and subtitles

Most social video is watched without sound, and captions keep people watching.

- At most **2 lines** on screen, **3-5 words per line**.
- Bold sans-serif (Inter Display Black / Inter Bold) with a black outline or a
  black box, white text.
- **Highlight the key word** in the poster's accent colour.
- Timing matches the speech exactly (word timings from transcription).
- Keep captions out of the bottom 20% (platform UI) and the top 10% on 9:16.
- Burn captions into Shorts; for 16:9 YouTube also upload an `.srt`.

## Branding in every video

- Creator logo as a small corner bug the whole time (`video_tools.py brand`),
  product logo on the first product shot.
- House characters for reactions and cutaways (cut-outs from
  `~/social-posts/library/characters/`, the pose matching the line).
- Colours from the post's `color` palette for overlays and caption highlights.
- Last frame: link written out + handle, held 2 s.

## Producing the video

Formats, sizes and the commands are in `video-formats.md`; the choice cards
for format, sizes, script, sound and cut are in `decisions.md`.

- No footage: an animated comic video (`animation.md`, `scripts/animate.py`),
  every size rendered natively from one scene list.
- The user records or shares footage: `scripts/video_tools.py` reframes it,
  burns the captions and adds the logo bug and end card.
- A carousel or posters already exist: `video_tools.py slideshow`.
- The user asks for a style: use the matching video skill (`editor-v1`,
  `vox-director`, `huashu-art-motion`, `anidoodle`, a `mythology-*` skill) with
  `script.md`, then add the house branding and captions with `video_tools.py`.
- Transcription for captions and chapters: Picsart `picsart_media_transcribe`
  (gives the `.srt` for `video_tools.py captions`).
- Credits: TTS, transcription, Picsart reframing and any AI generation spend
  the user's credits: name the cost on the card and get a go-ahead.

## Metadata for each video

- **Short:** title under 60 characters with the searchable phrase first, 1-2
  lines of description with the link, `#Shorts` plus 2 topic hashtags.
- **16:9:** everything in `channels.md` (title 50-70 chars, description with
  chapters, tags, category 28 or 27).
- X and LinkedIn: a post written for the platform (not the YouTube description),
  with the native video attached or the YouTube link in the body.
