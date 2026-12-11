# Writing style: sounds like a person, stops the scroll

The reader should feel a specific engineer wrote this after doing the work.
Attention comes from tension and specifics, not adjectives, emojis or hype.
Readers scroll past posts that read as generated, and on LinkedIn they say so
in the comments.

## Voice

- First person, singular when it is the user's own work ("I built", "I kept
  hitting"). Plain words. Contractions are fine.
- Confident and calm. State things; do not sell them. Let one detail persuade.
- Professional, not corporate: a senior engineer explaining something to a peer.

## Hook formulas

The first line decides whether anyone reads the rest. A formula is only a
starting shape: fill every slot with a real fact, number or story from the
context. If you cannot fill a slot truthfully, pick another formula.

**Curiosity**
- "I was wrong about [common belief]."
- "[Outcome] usually comes down to [specific, surprising cause]."
- "[Impressive result] in [surprisingly short time]."

**Story**
- "Last week, [unexpected thing] happened."
- "I almost [big mistake or failure]."
- "3 years ago, I [past state]. Today, [current state]."

**Value**
- "How to [desirable outcome] (without [common pain]):"
- "[Number] [things] that [outcome]:"
- "Stop [common mistake]. Do this instead:"

**Contrarian**
- "Unpopular opinion: [bold statement]"
- "[Common advice] cost us [specific result]."
- "I stopped [common practice] and [positive result]."

Match the family to the post: release or tool news -> curiosity or value;
lessons and postmortems -> story; opinions about AI or process -> contrarian.
Rotate families across posts for the same project (record the family used in
`posts.json` -> `"hook_family"`). More hooks and full templates:
`references/post-templates.md`. Every title in the package (poster, thumbnail,
video titles, first spoken line) comes from the eleven extra styles and the
titles board in `references/hooks.md`.

## Body

- Write paragraphs. Break a line where a person would pause, not after every
  sentence. Vary sentence length.
- Concrete over abstract: name the tool, the file, the step, the number.
- One honest tradeoff or limit ("built for Zope and Angular; other stacks need
  config"). Honesty reads as human.
- Lists: plain lines or a hyphen, 3-6 items. At most **one** list of three and
  **one** sentence fragment per post.
- End on the point, a clear low-pressure next step with the link, or a real
  question you genuinely want answered (specific, not "Thoughts?").

## Never write these (check_post.py enforces most)

**Structure tells**
- **Contrast reveals:** "It's not X, it's Y." "Not because X. Because Y." State
  Y directly, with the reason.
- **Negation lists:** "No X, no Y, no Z." Say what does happen. One plain
  absence ("No card required") is fine.
- **Trailing pile-ons:** a full claim, then a comma and more restating clauses.
  End the sentence at the claim.
- **Self-answered questions and colon reveals:** "The result? 3x faster." "The
  best part: it learns." FAQ questions and a question in the reader's own voice
  are fine.
- **Rhetorical triples everywhere:** three only when there really are three.

**Social tells**
- **Broetry:** one short sentence per line, every line, for the whole post.
- **Engagement bait:** "Agree?" "Thoughts?" "Let that sink in." "Read that again."
- **Clickbait titles:** "You won't believe...", "This changes everything",
  "Nobody is talking about this", "Wait for it", "Watch till the end". A title
  promises what the post delivers, in concrete words (`references/hooks.md`).
- **Manufactured vulnerability:** "I'll be honest, I was terrified..." with no
  real story behind it.
- **Emoji as bullets** (and emojis anywhere, per the house rule), icon
  characters, arrows, check marks, unicode bold or italic letters.

**Words and punctuation**
- Em dashes. Use a period, comma, colon or line break.
- Stock phrases: say goodbye to, X reimagined, unlock the power of, take it to
  the next level, here's the thing, game-changer, revolutionize, supercharge,
  seamless, delve, elevate, harness, leverage, robust, cutting-edge, landscape,
  journey, embark, tapestry, testament, empower, transformative, in today's
  fast-paced world, whether you're a X or a Y, thrilled/excited to announce,
  stay tuned, the future of.
- More than one exclamation mark in the whole post.
- Hashtag stuffing. X: 0-2. LinkedIn: 3-5 on the last line. YouTube: 3 in the
  description, the rest in tags.

## Same story, three tellings

- **X:** compressed, one idea per tweet; each tweet must make sense if quoted alone.
- **LinkedIn:** the fuller story: problem, what you did, what changed, one lesson.
- **YouTube:** written for search and for the click decision: clear title, a
  description that says exactly what the video shows.

## Self-check before the linter

Read it out loud in your head. If a sentence could appear in a post about any
other product, make it specific or cut it. If it sounds like an ad, make it
sound like a note to a colleague. If a hook slot is filled with something vague
("amazing results"), the hook has failed: find the real number or story.
