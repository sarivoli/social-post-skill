# Strategy: pillars, formats and repurposing

## Content pillars

Every post belongs to one pillar. Pillars live in `~/social-posts/pillars.json`
(the user owns it; read it each time, never rewrite it without asking). Record
the pillar in `posts.json` -> `"pillar"`.

**Which pillar next:** when the user names a topic, use its pillar. When they ask
for "this week's post" or leave the topic open, follow `cadence.rotation` in
pillars.json: find the pillar of the most recent package in `~/social-posts/*/`
(by date), and suggest the next one in the rotation with 2-3 concrete angles
drawn from that pillar's `audience_questions` and `unique_perspective`. A release
takes the week's slot as a ship post (`cadence.release_rule`). Fit the angle to
`goals`: AI pieces aim at authority and opportunities, tool posts at installs
and feedback.

**Learning what works:** after a post has been live a week, the user may ask how
it did; read the metrics with Buffer `list_posts` (`includeMetrics: true`) and,
with their OK, update that pillar's `performed_well` in pillars.json.

### Pillar development questions

When a pillar is new, or its answers in pillars.json are still `"open"`, ask
the user these (one short message, only the open ones):

1. What unique perspective do you have?
2. What questions does your audience ask?
3. What content has performed well before?
4. What can you create consistently?
5. What aligns with business goals?

Use the answers when choosing angles: the "unique perspective" feeds hooks, the
"audience questions" feed value posts and carousels, "performed well" picks the
hook family and format to reuse.

## Pick the format before writing

| Situation | Format | Reference |
|---|---|---|
| A release, merged PR or deploy in a repo | Ship post (build in public) | `ship-post.md` |
| An idea, opinion, lesson or story | Single post: X thread + LinkedIn + posters | `post-templates.md` |
| A framework, checklist, comparison or how-to with 4+ steps | Carousel (LinkedIn document PDF) + short X thread | `carousel-frameworks.md` |
| A demo, tutorial, launch with something to show | Video: Short (9:16) and/or 1-3 min (16:9) + posts that point to it | `video.md` |
| A long piece (blog post, talk, long video) | Repurpose into atoms (below) | this file |

## Repurposing system

Do not start from scratch when long-form exists. Extract and adapt.

### Blog post -> social

| Platform | Format |
|---|---|
| LinkedIn | Key insight post with the blog link in the body (house rule: never "link in comments") |
| LinkedIn | Carousel of the main points (document PDF) |
| X | Thread of the key takeaways, link in the last tweet |
| YouTube | Short (30-60 s) summarising the one idea, link in description |
| WhatsApp | `status.png` poster with the headline |

### Video / talk / podcast -> content atoms

Find self-contained moments that work on their own:

| Atom | What to look for | Best platform |
|---|---|---|
| Quotable moment | A bold claim, hot take or memorable line (15-60 s) | X, LinkedIn, Shorts |
| Story arc | A complete mini-story: setup, conflict, resolution (60-90 s) | Shorts, LinkedIn video |
| Tactical tip | One how-to or framework explained clearly (30-60 s) | LinkedIn, Shorts |
| Controversial take | A contrarian opinion that sparks real debate | X, LinkedIn |
| Data or stat callout | A surprising number (sourced) | LinkedIn carousel, X |
| Behind the scenes | Unpolished, real moments of building | WhatsApp status, Shorts |

When repurposing a video, transcribe it first (Picsart `picsart_media_transcribe`
or the user's transcript), list the atoms with timestamps, and let the user pick
before producing clips. One long piece usually gives 3-6 atoms; spread them over
days, not one burst.
