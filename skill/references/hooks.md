# Hooks and the titles board

Every title in a package is a hook: the feed opener, the poster punchline, the
thumbnail text, the YouTube and Short titles, the first spoken line, the
on-screen text, the carousel cover and the blog headline. The user picks each
one on the **titles board** (card 1b) before anything is rendered.

The rules from `writing-style.md` apply to every title: fill each slot with a
real fact, number or story from the context, no AI tells, no emojis, no em
dashes. A style you cannot fill truthfully is the wrong style for this post:
pick another. A title the post does not deliver on is clickbait: never offer it.

## The title slots

`scripts/titles.py --slots` prints these with their limits; the board and
`check_post.py` enforce them.

| Slot | Where it goes | Limit (error / aim) |
|---|---|---|
| `feed` | X tweet 1, LinkedIn line 1, Threads | 210 chars / 140 (before the "see more" fold) |
| `poster` | social.png and status.png title | 9 words / 7 |
| `thumbnail` | YouTube thumbnail text | 5 words / 4, 32 chars / 24 |
| `youtube_title` | long-form video title | 100 chars / 60 (search cuts the rest) |
| `short_title` | Short, Reel or TikTok title | 100 chars / 60, plus `#Shorts` on YouTube |
| `verbal` | the first spoken line, first 3 seconds | 14 words / 10 |
| `overlay` | first-frame text for sound-off viewers | 8 words / 6, at least 2 |
| `carousel_cover` | carousel slide 1 | 10 words / 8 |
| `blog_headline` | Wix article title | 100 chars / 70 |

Only the slots the package needs go on the board: no video, no `verbal`,
`overlay` or video titles; no YouTube, no `thumbnail` or `youtube_title`.

## Hook styles

`scripts/titles.py --families` prints the ids. Record the id of every pick as
its `family`.

| Style (id) | Shape | Best slots | Suits |
|---|---|---|---|
| Curiosity (`curiosity`) | "[Outcome] usually comes down to [surprising cause]." / "[Result] in [short time]." | feed, youtube_title, blog_headline | releases, tool news |
| Story (`story`) | "Last week, [unexpected thing]." / "I almost [mistake]." / "3 years ago [then]. Today [now]." | feed, verbal, blog_headline | lessons, postmortems |
| Value (`value`) | "How to [outcome] without [pain]:" / "[n] [things] that [outcome]:" | feed, carousel_cover, youtube_title | how-tos, checklists |
| Contrarian (`contrarian`) | "Unpopular opinion: [claim]." / "[Common advice] cost us [result]." | feed, poster | opinions on process or AI |
| POV (`pov`) | "POV: you just [real situation the audience knows]" | overlay, short_title, verbal | Shorts and Reels, relatable pain |
| Before / After (`before-after`) | "Before: [x]. After: [y]." / "[2 days] to [1 hour]" | poster, thumbnail, overlay | releases with a measured change |
| Proof first (`proof-first`) | the number or result first, then what did it: "0 failed builds since [change]." | thumbnail, verbal, feed | results, benchmarks, demos |
| Build in public (`build-in-public`) | "Day [n] of building [x]." / "Watch me [do x] in [time]." | short_title, verbal, feed | series, weekly updates |
| I tested it (`tested`) | "I tested [x] for [period]. [Result]." | youtube_title, feed | reviews, comparisons you ran |
| Versus (`versus`) | "[x] vs [y]: [verdict]" | youtube_title, thumbnail, carousel_cover | tool choices, approaches |
| Ranked (`ranked`) | "Ranked: [n] [things] for [goal]" | carousel_cover, youtube_title | lists with a real order |
| Myth vs fact (`myth-fact`) | "[Myth]. Actually, [fact]." | feed, poster, carousel_cover | correcting a common belief |
| Nobody tells you (`nobody-tells`) | "What nobody says about [topic]: [specific fact]." | feed, verbal | insider detail, hidden cost |
| Pattern break (`pattern-break`) | one or two hard words, then the point: "Stop. [Do this instead.]" | overlay, thumbnail, poster | short-form first frames |
| Question (`question`) | a real question this audience asks, answered in the post | feed, youtube_title, blog_headline | FAQs, how-tos, discussion goal |

Not allowed in any style (the checker catches most): "here's the thing", "the
result?" reveals, "agree?" endings, "it's not X, it's Y", made-up numbers,
"you won't believe", "this changes everything", all-caps sentences longer than
two words, and a question the post never answers.

## Writing the board

1. Card 1 picked the **angle** (the one thing and its proof). Every slot on the
   board tells that same story.
2. For each slot the package needs, write **3-4 options in different styles**,
   led by the style that fits the slot best (table above) and that the project
   did not use last time (`~/social-posts/<project>/`, `posts.json` -> `hooks`).
3. Keep the slots consistent: the thumbnail text and the YouTube title are seen
   together, so they complement each other (title says what, thumbnail shows
   the result) and never repeat the same words. The overlay restates the verbal
   hook in fewer words.
4. Save `titles.json` in the package folder and run
   `python3 scripts/titles.py titles.json`. It writes `titles-board.md` with an
   OK / WARN / ERROR mark per option. Rewrite or drop every ERROR option.
5. Show `titles-board.md` and ask **card 1b** (`decisions.md`): one
   AskUserQuestion question per slot (up to 4 per call, so two calls for a full
   video package), the options as written, recommended first. "Other" takes a
   typed title, which gets checked the same way.
6. Record the picks: `python3 scripts/titles.py titles.json --pick poster=2
   thumbnail=1 ... --into posts.json`. Typed titles go into `posts.json` ->
   `hooks` by hand, with the closest `family`. Then `check_post.py` checks them
   with the rest of the copy.

The picks feed the rest of the package: `feed` opens the X thread and the
LinkedIn post, `poster` is the `card.json` title, `thumbnail` the thumbnail
headline, `verbal` and `overlay` the first script row, `youtube_title` and
`short_title` the YouTube fields, `carousel_cover` slide 1, `blog_headline` the
article title.

## Trend watch

Last reviewed: 2026-12. What tends to work per platform right now. Formats
drift: when the user asks what is trending, or this section is more than 90
days old, search the web for current hook formats on the platforms in the
brief, then **suggest** updates to this section to the user; never change it
silently, and never cite numbers you did not read in a source.

- **Shorts, Reels, TikTok:** the first frame carries the hook as text
  (`overlay`) and as speech (`verbal`) at the same time; POV, pattern break and
  proof-first openers; series titles ("Day 12 of...") build return viewers.
- **YouTube long-form:** a title that names the outcome plus a thumbnail that
  shows it; "I tested", versus and ranked titles for comparisons; question
  titles that match what people type into search.
- **LinkedIn:** a first line that reads like a person, not an ad: story,
  myth-fact and contrarian openers backed by one concrete detail; carousels with
  a value or ranked cover.
- **X:** proof first or curiosity in tweet 1 with the image; short, specific,
  no hashtag walls.
- **Threads, Instagram captions:** conversational question or POV openers.
