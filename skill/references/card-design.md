# Poster design

Every post renders **three posters** from one `card.json` (`render_card.py --all`):

| File | Size | Style | Used for |
|---|---|---|---|
| `thumbnail.jpg` | 1280x720 | `pop`: saturated colour field, white/ink headline, script word, black tag bar | YouTube thumbnail, blog cover |
| `social.png` | 1080x1350 | `social`: warm paper background, dot texture, black headline with a colour marker highlight, colour disc behind the character, floating stat stickers, black footer band with handles | X, LinkedIn |
| `status.png` | 1080x1920 | `social`, taller; top and bottom kept clear for WhatsApp's own UI | WhatsApp status, stories |

Both styles share the palette chosen by `color`, the logos, the character and the copy,
so the three read as one campaign. `aurora`, `brutal` and `noir` remain available
for a one-off request only.

## The single-poster styles (legacy)

Every poster uses the house style named in the brand config (`~/.config/social-post/brand.json`) -> `style`, so the
feed reads as one brand. The creator logo (`brand.logo`) appears top-left on
every poster; a product's own logo can sit next to it (`product_logo`).
1280x720 (16:9) rendered at 2x: works for X, LinkedIn and YouTube thumbnails.

Do not invent colours, fonts or layouts per post. Change the house look only in
`brand.json` (`style`, `overrides` for colour swaps such as
`{"noir": {"#FF6A3D": "#00E0B8"}}`).

## Styles

| Style | Look | Feels like |
|---|---|---|
| `pop` (default) | one saturated colour per post (red, yellow, orange, magenta, blue, teal), big lighter disc and diagonal light slash, huge tight lowercase headline, handwritten script word, black tagline bar, white chips with numbers, hero on the right (app window, photo cut-out or giant number), optional play button, social handles row | YouTube-creator thumbnail, high energy |
| `aurora` | near-black canvas, blurred violet/pink/cyan light, film grain, glass panel, gradient headline phrase, mono labels | modern SaaS launch, Linear/Vercel era |
| `brutal` | cream dot-grid, thick black outlines, hard offset shadows, acid lime and orange blocks, condensed uppercase headline, rotated sticker | loud, playful, indie maker |
| `noir` | editorial black, warm spotlight, grain, grotesk headline with an italic serif phrase in coral, mono index numbers, giant outlined ghost word | magazine cover, premium |

## Spec (`card.json`)

```json
{
  "product": "Product name shown next to the logo",
  "brand": {"product_logo": "/abs/path/product-logo.svg"},
  "pill": "v2.3 | Open source | New | Field notes",
  "kicker": "Short catchy line above the title",
  "title": "The headline.",
  "highlight": "exact phrase from the title to accent",
  "subtitle": "One sentence; recommended for features/compare layouts.",
  "layout": "flow | stats | features | compare",
  "items": [{"label": "...", "detail": "...", "value": "..."}],
  "before": {"label": "Before", "points": ["..."]},
  "after":  {"label": "After",  "points": ["..."]},
  "sticker": "brutal only, flow/stats only: 2-4 words",
  "ghost": "noir only: one short word or version, e.g. SHIP, V2",
  "footer_left": "the link (repo, site, blog post)",
  "footer_right": "defaults to the X handle"
}
```

## Pop spec (style `pop`)

```json
{
  "product": "Name next to the logo",
  "color": "red | yellow | orange | magenta | blue | teal",
  "pill": "Subscribe | New release | Watch the demo | Free & open source",
  "lead": "small line above the title, lowercase reads best",
  "title": "2-5 words, the punch",
  "highlight": "word(s) in the contrast colour",
  "script": "2-3 handwritten words",
  "script_pos": "below (default) | above",
  "tag": "black bar: one short sentence",
  "subtitle": "optional spaced-caps line",
  "items": [{"value": "7", "label": "agents"}],
  "play": true,
  "hero": {"type": "window", "title": "terminal", "lines": ["> cmd", "[ok]✓[/ok] done", "[acc]?[/acc] approve? [acc]yes[/acc]", "[dim]muted[/dim]", "[bad]x[/bad] failed"]},
  "footer_left": "site or repo"
}
```

Hero types: `photo` with a house character cut-out (default; see
`references/characters.md`) or a creator photo, `window` (an app/terminal window with real commands or output from
the project; best for software), `photo` (`"src": "/path/cutout.png"`, a
transparent PNG of the creator or product, from `assets/` or the user),
`number` (`"text": "100K"`). Use `play: true` when the post has a video.

Rotate `color` across posts (never the same colour twice in a row for a project;
record it in the package). Up to 3 chips.

## Picking the layout (aurora, brutal, noir)

| Layout | Use for | Items |
|---|---|---|
| `flow` | a process, pipeline, how it works | 3-6 steps: `label` 1-2 words, `detail` under 35 chars |
| `stats` | results, scale, a release in numbers | 2-4: `value` ("5", "3x", "40 ms"), `label` under 35 chars |
| `features` | a release with several additions | 4 or 6: `label` 1-3 words, `detail` under 35 chars |
| `compare` | before/after, old way vs new | 3-4 points each, under 32 chars |

Rotate layouts across posts for the same project.

## Headline craft (poster title, kicker, YouTube title)

The poster must stop the scroll in under a second. The title is a punchline,
not a product description.

- 3-8 words. Short words. A full stop at the end makes it land.
- Pick one pattern:
  - **Contrarian truth:** "Code was never the slow part."
  - **Two-beat contrast:** "Seven agents. Zero rogue commits."
  - **Number + payoff:** "Five repos. One approval."
  - **Command:** "Stop babysitting your tickets."
  - **Before/after:** "Four hours of MR admin. Gone."
  - **Named enemy:** "Your Jira backlog has a new nemesis."
- Highlight the payoff phrase (the second beat, the result, the twist).
- Kicker sets context in 3-6 words and can rhyme or contrast with the title:
  "Ticket in. Merge request out." / "What shipped this week".
- Never reuse a title or kicker from an earlier package for the same project
  (check `~/social-posts/<project>/`).
- No emojis, no question titles, no "Introducing X".

## Check

Read the rendered PNG. Nothing may overflow, collide, or leave one word alone
on a line. Shorten copy rather than change the design.
