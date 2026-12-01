# House characters: Dev and Maya

Two fixed comic characters are the default hero on posters. Never redesign them:
same face, hair, outfit, accessories and art style every time.

Files: `~/social-posts/library/characters/<name>-<pose>.png` (transparent cut-outs),
masters in `characters/_source/` (`dev-sheet.png`, `maya-sheet.png`, the 3x3
expression sheets they were cut from). They ship with this skill in
`assets/characters/` and the installer copies them into the library. To use
your own characters instead, generate sheets with the prompt below (any image
model), cut them with `cut_sheet.py`, and give them new names.

## Character bible (paste verbatim into any new generation)

**Dev (male):** a friendly Indian software tech lead in his early 40s, warm
medium-brown skin, short neat salt-and-pepper hair swept to one side, thick black
mustache, clean-shaven chin, expressive dark eyes, navy-blue blazer over a light
sky-blue collared shirt with the top button open, no tie, slim silver watch on
his left wrist.

**Maya (female):** a confident Indian software engineer in her late 20s,
medium-brown skin, long straight black hair tied in a high ponytail with a few
loose strands framing her face, small round black-rimmed glasses, small gold stud
earrings, deep teal denim jacket over a plain white t-shirt, thin black
smartwatch on her left wrist.

**Style (both):** modern American comic-book cartoon illustration, bold clean
black ink outlines, flat cel shading with one shadow tone, vibrant saturated
colors, light halftone dots only inside shadows, crisp edges, expressive face,
no background scenery, no cast shadow on the white background.

## Poses available (same nine for both)

| Pose file suffix | Use when the hook is... |
|---|---|
| `smile-happy-friendly` | a welcome, a thank-you, a friendly announcement |
| `celebrate-excited-win` | a release, a milestone, a number worth celebrating |
| `thinking-curious-question` | an opinion, a question, a "why I built this" |
| `surprised-wow-shock` | a surprising stat, "I didn't expect this" |
| `pointing-presenting-look` | "look at this", a feature reveal (points at the headline on the left) |
| `frustrated-facepalm-problem` | the pain before the fix, a mistake, a bug story |
| `confident-arms-crossed-pro` | a strong stance, best practices, "the right way" |
| `laptop-working-coding` | how-to, tutorial, behind the scenes, building |
| `thumbs-up-wink-approve` | a tip, a recommendation, "try this" |

Pick with `library.py pick --kind character --tags <male|female>,<mood word>`.
Alternate Dev and Maya across consecutive posts (pick rotates by last use);
use the one whose role fits better when it matters (Dev: lead, architect,
process, decisions; Maya: hands-on engineering, tools, tutorials).

## Adding poses later

Never generate one pose alone (single images drift from the design). Generate a
new 3x3 sheet with the bible above and nine new poses, same prompt structure as
the originals:

"Character expression model sheet: a 3x3 grid of nine equal square panels
separated by wide pure white gutters, on a solid flat pure white background
(#FFFFFF). No panel borders, no text, no captions, no numbers, no logos, no props
except where stated. The SAME character in every panel with an identical design,
same scale, waist-up framing, centered in the panel, body facing slightly toward
the viewer, nothing touching the panel edges except the cut-off waist at the
bottom. Character "<Name>": <bible>. Style: <style>. Panels left to right, top to
bottom: 1) ... 9) ..."

Then cut it:
`python3 ~/.claude/skills/social-post/scripts/cut_sheet.py SHEET --out ~/social-posts/library/characters --name <dev-male|maya-female> --poses p1,p2,...`
(pose names: 2-4 dash-separated mood words), check the cut-outs on a coloured
background, set `license=own (AI-generated ...)` and tags with `library.py`.
Image generation spends the user's AI credits: say so and get a go-ahead first.
