# Decision cards: the user decides, Claude recommends

At every review point the user chooses from a card. Claude prepares the options,
shows what they look like, recommends one, and **waits**. Never pick for the
user, and never go past a decision point because an option "seems obvious".

## How to ask

1. **Show first.** Render or write the options, then show them: send the image
   or file where the client can display it (otherwise give its path), or quote
   the copy. A card about something the user has not seen is a guess.
2. **Ask with the AskUserQuestion tool**: one question per decision, 2-4
   options. Each label is short (the option's name); each description is one
   line on what the option is or what happens next. The best fit goes first and
   its label ends with "(Recommended)". "Other" is added by the tool and covers
   free answers.
3. Related decisions may share one AskUserQuestion call (it takes up to 4
   questions), e.g. the video format and its sizes. Never more than one card
   round between two pieces of work.
4. **Without that tool** (another client, a remote session): ask the same as a
   numbered list in one message, mark the recommended option, and stop until
   the user answers.
5. Record each answer in `posts.json` under `"decisions"` (point -> choice), so
   the next post can rotate away from it and the report can list it.

If the user said up front what they want ("a 9:16 Short, Maya, no voice"),
that answers the matching points: do not ask them again. If the user says
"you decide" or "just do it", choose the recommended option at every point,
say which you chose in the report, and still stop at point 9.

## Intake: the questions before any work

Every new package starts with the intake. Read the context first (SKILL.md
step 1) so each card can recommend from the real content and the last package
(`~/social-posts/<project>/last-brief.json`), then ask in **two rounds** of
AskUserQuestion (up to 4 questions each). Skip a question the request already
answered, and skip the video questions when the user picked no video.

AskUserQuestion shows at most 4 options per question and always adds "Other"
for a typed answer. When the full list is longer, put the 3-4 best fits on the
card, name the rest in the question text ("... or type: geometric,
illustration"), and accept any of them typed under "Other". Without the tool,
show every option as a numbered list.

**Round 1: where and what**

| Q | Question | Kind | Options (full list) |
|---|---|---|---|
| I1 | "Which feed channels?" | multi-select | X, LinkedIn, Threads, Blog (Wix); Facebook under Other |
| I2 | "Which visual and video channels?" | multi-select | Instagram, YouTube, TikTok, WhatsApp status |
| I3 | "Which poster style?" | single | Comic characters (Dev/Maya), Real face (your photo), Product / demo (app or terminal window), Bold typographic (one giant word or number), Geometric / minimal (shapes and type, no character), Illustration / generated art (spends credits); or describe your own under Other |
| I4 | "Video on which platforms?" | single | Every selected channel that takes video / Only short-form (Reels, Shorts, TikTok, status) / Only YouTube / No video; "Specific ones" under Other, then a multi-select of the picked channels |

Show a sample of each poster style before I3 when one exists (the example
posters, or `render_card.py --thumbnail-options` for the comic, product and
bold looks); otherwise describe each in its option line.

**Round 2: how** (only what still applies)

| Q | Question | Kind | Options (full list) |
|---|---|---|---|
| I5 | "How long should the video be?" | single | 15 s, 30 s, 1 min, 2 min, 3 min, 4 min, 5 min (or type a length). Short-form platforms get a cut of 60 s or less whatever is picked |
| I6 | "Which kind of video?" | single | Short / Reel, Trailer / launch, Explainer, Release video, Slideshow of the posters, Captioned clip from your footage |
| I7 | "Who is the hero?" | single | Maya / Dev / both / none (only for comic posters or videos) |
| I8 | "What should the post do?" | single | Clicks to the link / Sign-ups or installs / Comments and discussion / Reach. Tone (casual, professional, playful, technical) goes in the same round when it is not clear from past posts |

The option lists are also in `scripts/brief.py --options` (keys for brief.json).

**The brief.** Save the answers to `brief.json` in the package folder (shape
in `scripts/brief.py`) and run `python3 scripts/brief.py brief.json`. It writes
`brief.md`: every choice, and per channel the copy, images, video size and
length, and whether it becomes a Buffer or Wix draft or is handed over, plus
what spends credits and any warning. Fix every "Fix before starting" line,
show `brief.md`, and ask **card 0** below. Work starts only when the user
approves the brief. Copy it to `~/social-posts/<project>/last-brief.json`
so the next intake can recommend from it.

## The decision points

| # | Point | Question on the card | Show first | Options (recommended first) |
|---|---|---|---|---|
| 0 | **Brief** | "Start with this brief?" | `brief.md` from the intake (above) | Start / change channels / change the look / change the video |
| 1 | **Hook and copy** | "Which hook should lead?" | 2-3 opening lines from different hook families, each filled with a real fact | one option per hook; then the full copy is written from the pick |
| 1b | **Titles board** | one question per title: "Which poster punchline?", "Which thumbnail text?", ... | `titles-board.md` from `scripts/titles.py` (3-4 options per title, OK / WARN marks; `references/hooks.md`) | one option per hook style, recommended first; up to 4 titles per call |
| 2 | **Visuals** | "Which poster look?" | `social.png` in 2-3 compositions or heroes (Dev / Maya, pose) | one option per render |
| 3 | **Thumbnail style** | "Which style for the YouTube thumbnail?" | `thumbnail-options.png` (SKILL.md step 3a) | up to 4 rendered styles |
| 4 | **Video format** | "Which video?" | the matching rows of the format table (`video-formats.md`) | Short / trailer / explainer / teaser / slideshow / none |
| 5 | **Sizes** | "Which sizes?" | where each size goes (`video-formats.md` -> Sizes) | 9:16 + 16:9 / 9:16 only / 9:16 + 1:1 / all three |
| 6 | **Script** | "Use this script?" | `script.md` (the time / visual / voice / text table) | Approve / shorter / change the hook / rewrite a beat |
| 7 | **Voice and music** | "What sound?" | the voice line count and the credit cost of TTS | generated bed, no voice (free) / TTS voice-over (cost) / the user's own track / silent |
| 8 | **Video cut** | "Which cut do we keep?" | the contact sheet (`animate.py --contact-sheet`) and the teaser or cut lengths | full / 30 s / 15 s teaser / revise scenes N |
| 9 | **Drafts** | "Create the drafts now?" | the final package: copy per channel, files per channel, YouTube fields | Create Buffer and Wix drafts / change something first / save locally only |

Rules that stay true whatever the user picks:

- Point 7 and any other step that spends credits (TTS, transcription, AI
  generation, Picsart reframing) names the cost on the card before it runs.
- Point 9 creates **drafts only**. There is no "publish" or "schedule"
  option on any card, even if asked: tell the user to publish from Buffer.
- A pick that breaks a hard rule (a 4:5 image, an invented number, a franchise
  character) is not offered; if the user types it under "Other", say why it
  is not possible and offer the nearest option.

## Writing good options

- Labels are the thing itself: "Maya, pointing", "Problem-solution Short",
  "9:16 + 16:9". Not "Option A".
- Descriptions say the consequence: "45 s, 16:9 and a 9:16 cut, ElevenLabs
  voice (about 600 characters)".
- The recommendation follows the content and the past posts in
  `~/social-posts/<project>/` (rotate hook families, heroes and styles), and the
  reason fits in the description.
