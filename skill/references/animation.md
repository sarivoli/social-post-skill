# Animated comic videos (trailers, explainers, Shorts)

`scripts/animate.py` turns a list of scenes into an MP4 where the house
characters act out the message: comic-panel wipes, characters that pop in and
bob while they talk, speech bubbles, slammed captions, SFX bursts, posters that
fly in, chips, a terminal that types, a synthesized music bed with whooshes and
pops, and the creator logo bug in the corner the whole time. One spec renders
16:9 and 9:16.

Use it when the user asks for a trailer, a launch video, an animated explainer
or a Short and has no footage. The script (`script.md`, see `video.md`) is still
approved first; the scene list is that script turned into JSON.

## Prerequisites

`python3 scripts/doctor.py` checks them all (`--fix` pip-installs the Python ones):
Chrome or Chromium, ffmpeg, Python packages `pillow`, `numpy`, `playwright`
(Playwright drives the installed Chrome: no `playwright install` needed).

## Commands

```bash
python3 animate.py scenes.json --still 4.2 --out check.png   # one frame: look at it first
python3 animate.py scenes.json --out video-16x9.mp4           # spec size (default 16:9)
python3 animate.py scenes.json --size 9:16 --out video-9x16.mp4
python3 animate.py scenes.json --no-music                      # silent (add your own track)
python3 animate.py scenes.json --sizes 16:9,9:16,1:1 --out v.mp4  # v-16x9.mp4, v-9x16.mp4, v-1x1.mp4
python3 animate.py scenes.json --teaser --size 9:16 --out t.mp4  # scenes with "teaser": true (else first two + last)
python3 animate.py scenes.json --contact-sheet --out sheet.png   # one still per scene, labelled: the review card
python3 animate.py scenes.json --srt subs.srt                    # subtitles only; plain --srt writes one per video
```

Render the contact sheet (`--contact-sheet`, one still per scene about 1.5 s
in) and Read it before the full render: nothing may hide behind a character, wrap into a lonely word, or
run off the frame. Fix with per-scene `layout_wide` / `layout_tall` overrides.

## Spec

```json
{
  "size": "16:9", "fps": 30, "bpm": 118, "accent": "red",
  "logo_mark": "/sp", "logo_text": "product name",
  "scenes": [
    {"dur": 3.0, "bg": "red", "accent": "yellow",
     "caption": {"text": "Shipped it.", "hl": "it.", "sub": "optional small line"},
     "chars": [{"who": "maya", "pose": "facepalm", "side": "left", "flip": false, "enter": "pop|slide"}],
     "bubble": {"from": "left|right|center", "text": "Now I write about it. On *every* channel.", "at": 0.45},
     "sfx": "UGH!", "sfx_side": "right",
     "images": ["poster.png", "social.png"],
     "chips": ["X *threads*", "LinkedIn *posts*"],
     "terminal": ["> the command", "+ a result line", "# a muted line"],
     "icons": ["x", "linkedin", "youtube"],
     "vo": "media/vo-01.mp3", "vo_at": 0.35,
     "layout_wide": {"st": "30%"}, "layout_tall": {"ih": "calc(var(--u)*30)"}}
  ],
  "music_file": "media/track.mp3", "music_volume": 0.22, "sfx_volume": 0.45,
  "watermark": {"src": "brand", "opacity": 0.25, "corner": "top-right"}
}
```

- `bg` / `accent`: `yellow red blue teal pink orange purple green ink` or any hex.
  `ink` gives a dark panel. Change the colour every scene.
- `chars`: `who` + `pose` find `<who>-*<pose>*.png` in the library
  (`characters/`), then in the skill's starter set; or give `src`. The side that
  has the `bubble` gets a talking squash. The pointing poses point left: use
  `"flip": true` on the left side so they point into the frame.
- `*word*` in bubbles and chips takes the accent colour (`accent_text` overrides
  it for text, e.g. a red word on a white bubble when the accent is yellow).
- `{x}` `{linkedin}` `{youtube}` in captions, bubbles and chips become platform
  icons (`assets/icons/`); `"icons": [...]` pops them in large on the stage.
- `vo`: a voice-over file for the scene, starting `vo_at` seconds in; the scene
  stretches so the whole line fits. Keep the bubble text the same as the line:
  it doubles as the subtitle.
- `teaser`: `true` puts the scene in the `--teaser` cut (6-15 s: the hook, the
  promise and the ending work best).
- `vo_text`: the spoken line; subtitles (`--srt`, `video_tools.py captions`)
  use it before the bubble text.
- `music_file`: a licensed track that replaces the generated bed. It loops,
  sits at `music_volume` (0.1-0.2 under a voice) and ducks further while
  anyone speaks (sidechain compression). Credit it as its licence asks (CC BY
  tracks: in every description). A missing file falls back to the generated bed,
  which then ducks the same way.
- `vo_volume` (default 1.0; 1.3-1.6 for a clear voice over music) and
  `sfx_volume` set the other two layers. The final mix is normalized to -14
  LUFS, the level YouTube and most feeds play at.
- `watermark`: a logo at a corner (`top-right` default) at `opacity`
  ("75% transparent" = 0.25); `"src": "brand"` uses `brand.logo`.
- The logo bug is `brand.logo` from the config; without one, `logo_mark` +
  `logo_text` (or the monogram) on a white tag.
- Layout keys (CSS lengths): caption `capy caps`; characters `ch cx`; bubble
  `by bw bx bs`; sfx `sy`; content stage `st sb sl sr`, image height `ih`, chip
  size `chs`, terminal width/size `tw ts`.

## Product screens: showcase scenes

Any scene that shows a product uses a `showcase` key instead of the comic keys:
rebuilt UI in a glass window, 3D entrance, cursor, focus lift and a soft
hand-over. Comic and showcase scenes mix in one list and share one look (same
background, headline font and accent; `look`, `theme`). Spec and art direction:
`screen-showcase.md`.

## Writing the scenes

- 8-12 scenes, 2.5-4.5 s each, 25-40 s total for a trailer (Shorts under 60 s).
- Scene 1 is the 3-second rule: the pain, a character mid-reaction, a 2-3 word
  caption. No logo card first.
- One idea per scene: caption 2-4 words (a punchline, per `card-design.md`), one
  bubble line under 60 characters, at most 5 chips or 3 images.
- Alternate Dev and Maya and the side they stand on; both together for the
  promise and the ending.
- Last scene holds the product name, the link and both characters celebrating
  for 4+ seconds.
- Captions and bubbles are the subtitles: the video must work with sound off.
- Same facts rule as the posts: every feature or number on screen must be true.

## Voice-over

Write the lines first (a table: scene, who, line; energetic and short, under 12
words per scene) and get the user's OK. Then make one audio file per scene with
the TTS the user picks (ElevenLabs: `POST /v1/text-to-speech/{voice_id}` with
`xi-api-key`, an expressive setting such as stability 0.3, style 0.6). TTS
spends the user's credits: say how many characters before generating. A
two-voice line ("both") is the two takes overlaid with ffmpeg `amix`.

Without `music_file` the bed is generated (no licence issues).
