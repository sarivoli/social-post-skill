# Screen showcase: product screens that look designed, not captured

Use `showcase` scenes whenever a video shows a product: a screen, a command, a
choice, a result. A flat screenshot zoomed into reads as a screen recording;
rebuilt UI in a glass window reads as a launch film. Comic character scenes stay
for the hook, reactions and the ending; showcase scenes carry the product.

## One look across the whole video

A video with any showcase scene uses the **glass** look everywhere, so character
scenes and product screens share one background, one headline font and one
accent. Comic scenes keep their characters, bubbles, chips and SFX, drawn as
soft surfaces on the same backdrop; their `bg` and `accent` colours are ignored.

| Top-level key | Values | Default |
|---|---|---|
| `look` | `glass`, `comic` | `glass` if any scene has `showcase`, else `comic` |
| `theme` | `light`, `dark` | `light` |
| `showcase_accent` | a hex colour | `#D81B60` |

## Art direction (apply to every showcase scene, and paste into any prompt)

- **Rebuild the UI, do not paste a screenshot.** Show only the 3-6 elements that
  matter, with large text. A real image (poster, thumbnail, actual app capture)
  goes in `image`, `gallery` or `phone` at its true aspect ratio, never stretched
  or cropped.
- **One idea per shot**, one headline of 2-5 words, one focus element.
- **Type:** Inter / Inter Display, sentence case, tight tracking, no outlines or
  hard shadows. Accent gradient on the one word that matters.
- **Surfaces:** glass windows (blur, soft white edge, large rounded corners),
  deep soft shadows with an accent glow, plenty of empty space.
- **Backgrounds:** soft drifting gradient light. Pick `light` or `dark` once and
  keep it for the whole video, character scenes included. Change a single
  scene's theme only when the user asks.
- **Motion:** every shot enters at an angle and keeps drifting; change the motion
  from shot to shot; ease out, never bounce; the camera pushes toward the focus
  without cropping it.
- **Continuity:** the old window leaves as the new one arrives over the same
  background; no hard wipes between product shots.
- **Show the action:** a cursor moves and clicks, text types, rows build in,
  the chosen item lifts while the rest dim.
- **Readable on a phone:** if a line cannot be read at a glance, cut it.
- **Honest:** rebuilt UI is an illustration. Say "(sample)" in the window title,
  and use only text and numbers the product really shows.

Style references the look was drawn from (watch, do not copy):
youtube.com/watch?v=SgmuplXU2iY (3D windows, cursor, word-by-word type),
youtube.com/watch?v=awUYikrGsKk (soft gradients, glass panels, big type),
youtube.com/watch?v=P2s2Eu1jz2g (dark glow, typing bar, cards in depth).

### Prompt block (for another video tool or an image model)

> Premium SaaS launch film. Clean rebuilt product UI in frosted-glass windows,
> large rounded corners, soft deep shadows with a magenta-to-blue glow, on a
> slowly drifting gradient background. Windows enter in 3D at an angle and
> settle, camera pushes gently toward the one highlighted element, a cursor
> clicks it. Inter typeface, short headline building word by word with a blur-in,
> accent gradient on the key word. One idea per shot, 2.5-3.5 s each, smooth
> hand-over between shots, no hard cuts, no flat screenshots, no tiny text.

## Spec

A scene with `showcase` ignores the comic keys (`bg`, `chars`, `caption`...).

```json
{"dur": 3.0, "showcase": {
  "title": "Pick a platform.", "highlight": "platform.", "kicker": "optional pill",
  "theme": "light", "motion": "tilt-left", "cursor": true,
  "ui": {"type": "choices", "app": "Setup (sample)", "heading": "Where should it go?",
         "options": ["Web and mobile", "Web only"], "pick": 0}}}
```

Set `accent` inside a scene only when the user asks for a different colour.

| `motion` | Look |
|---|---|
| `tilt-left` / `tilt-right` | swings in from a side in 3D, settles almost flat |
| `rise` | tips up from below |
| `push` | arrives flat, camera pushes toward the focus |
| `swing` | keeps rotating through the shot |

Without `motion` the five rotate.

| `ui.type` | Keys | Shows |
|---|---|---|
| `prompt` | `app`, `text`, `lines`, `result` | a command typing, then result lines |
| `terminal` | `app`, `commands`, `lines`, `result` | commands typing, a large result |
| `choices` | `app`, `heading`, `options`, `pick` | cursor selects an option |
| `table` | `app`, `heading`, `rows` `[[k,v]]`, `focus`, `button` | a summary and a click |
| `list` | `app`, `heading`, `items` `[[label,badge]]`, `focus`, `button` | a queue of items |
| `post` | `app`, `author`, `text` (paragraphs), `focus` | a social post |
| `thread` | `app`, `items`, `focus` | numbered posts |
| `image` | `app`, `src`, `focus` `[x,y,w,h]` 0-1 | a real image in a window, optional spotlight |
| `gallery` | `items` `[{src,label}]`, `pick` | 2-4 images in depth, one comes forward |
| `phone` | `src`, `caption` | a 9:16 image in a phone, optional caption |

`*word*` inside UI text takes the accent colour. Image paths are relative to the
scene file.

## Writing a showcase run

- 2.4-3.5 s per shot; under 3 s needs 4 UI lines or fewer.
- Order like a walkthrough: ask, choose, check, result, deliver.
- Look at a still from the middle of each shot in every size
  (`animate.py spec.json --contact-sheet --size 9:16`).
- Render one still in `light` and one in `dark` and let the user pick the theme
  on the script card (card 6).

Working example: `examples/showcase.json`.
