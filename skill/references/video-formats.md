# Video formats and the finishing pipeline

Pick the format with the user (decision card, `decisions.md` point 4), then the
sizes (point 5). Structures and the script table are in `video.md`; the comic
animation spec is in `animation.md`. Everything below runs locally with ffmpeg
(`scripts/video_tools.py`) or Chrome (`scripts/animate.py`) and spends no credits.

## Format picker

| Format | Length | Sizes | Built from | Use when |
|---|---|---|---|---|
| **Short / Reel / TikTok** | 15-60 s | 9:16 | `animate.py` or footage | one idea, the highest reach; default for any "video for social" |
| **Teaser cut** | 6-15 s | 9:16, 1:1 | `animate.py --teaser` or `video_tools.py cut` | a countdown, the day before a launch, a hook for the full video |
| **Trailer / launch** | 25-45 s | 16:9 + 9:16 | `animate.py --sizes 16:9,9:16` | a product or feature launch (the launch kit trailer is the model) |
| **Explainer** | 60-180 s | 16:9 (+ a 9:16 Short cut) | script beats -> scenes, voice-over | an idea, a how-it-works, an opinion |
| **Release / ship video** | 20-40 s | 16:9 + 9:16 | `ship-post.md` facts -> scenes | a version, merged PR or deploy; one scene per real change |
| **Carousel / poster slideshow** | 10-30 s | 1:1, 9:16 | `video_tools.py slideshow` | the post already has a carousel or posters; LinkedIn and Reels |
| **Captioned clip from footage** | any | any | user footage + `captions` + `brand` | the user recorded a demo, talk or screen capture |

Every video, whatever the format: the 3-second rule (`video.md`), captions
burned in, the logo bug, the last frame holds the link and handle for 2 s.

## Sizes per platform

| Size | Pixels | Where it goes |
|---|---|---|
| 9:16 | 1080x1920 | YouTube Shorts, Instagram Reels, TikTok, WhatsApp status, Stories |
| 16:9 | 1920x1080 | YouTube video, X and LinkedIn when the video is wide |
| 1:1 | 1080x1080 | X and LinkedIn feed (square takes more of the feed than 16:9) |

Animated videos render each size natively from one scene list
(`animate.py --sizes 16:9,9:16,1:1`): the layout reflows, nothing is cropped.
Footage changes size with `video_tools.py reframe` (never letterbox).

## Pipeline

The order matters: **size first, captions after, brand last**. Captions burned
into a 16:9 video are cut off by a 9:16 crop, and a logo bug burned in before
a reframe lands in the wrong corner.

```bash
S=~/.claude/skills/social-post/scripts

# animated (no footage)
python3 $S/animate.py scenes.json --contact-sheet --out review-sheet.png      # review card: one still per scene
python3 $S/animate.py scenes.json --sizes 16:9,9:16 --srt --out video.mp4      # video-16x9.mp4 + .srt, video-9x16.mp4 + .srt
python3 $S/animate.py scenes.json --teaser --size 9:16 --out teaser.mp4        # scenes marked "teaser": true

# footage or a finished cut
python3 $S/video_tools.py reframe in.mp4 --to 9:16,1:1 --focus 0.6 --out clip.mp4   # crop around the subject
python3 $S/video_tools.py reframe in.mp4 --to 9:16 --mode fill --out clip.mp4       # whole picture on a blurred copy
python3 $S/video_tools.py captions clip-9x16.mp4 --cues lines.srt --accent red --out captioned.mp4
python3 $S/video_tools.py brand captioned.mp4 --end-card example.com/tool --handle @me --out final.mp4
python3 $S/video_tools.py cut final.mp4 --lengths 15,30 --out final.mp4             # final-15s.mp4, final-30s.mp4

# slides or posters
python3 $S/video_tools.py slideshow slide-*.png --size 9:16 --sec 3 --out carousel-9x16.mp4
```

- **Captions** (`captions`): the cues come from the animate.py scene list (its
  `vo_text`, bubble or caption per scene) or an `.srt`. For footage, get the
  `.srt` from a transcription (Picsart `picsart_media_transcribe`, or the
  user's editor); say it spends credits first. `*word*` in a cue is drawn in the
  accent colour. It also writes the `.srt` next to the video: upload it to
  YouTube with the 16:9 version. animate.py videos already show their bubbles,
  so burn extra captions there only when the bubbles are not the spoken line.
- **Reframe** (`reframe`): `crop` with `--focus` where the subject is (0 left,
  1 right); `fill` when a crop would cut the subject or on-screen text. Look at a
  frame of each result.
- **Brand** (`brand`): the logo is `brand.logo` from the config (PNG/JPG), or
  `--logo`. The end card uses the post's link and the creator handle.
- **Cut** (`cut`): shorter versions from the start (`--start` to begin later).
  Fades out the picture and the sound.

## Checking before you show it

1. `animate.py --contact-sheet` (or a frame from each reframed file: `ffmpeg -ss 2 -i f.mp4 -frames:v 1 f.png`)
   and Read it: nothing cut off, nothing behind a character, captions inside the safe zone.
2. `ffprobe` the result: the size you meant, an audio stream, the length you expected.
3. Then the video-cut decision card (`decisions.md` point 8).

## Credits

Nothing in this file spends credits. These steps do, and each needs a
go-ahead on a card that names the cost first: TTS voice-over (ElevenLabs),
transcription and reframing in Picsart, AI video or image generation, any
video skill that calls a paid model.
