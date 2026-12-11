# Working on the social-post skill

This repo is the source of the `social-post` Claude Code skill. Users install it
with `python3 install.py --link`, which symlinks `~/.claude/skills/social-post`
to `skill/` here, so **every edit in `skill/` is live** in the next Claude
session on this machine. Others get changes with `git pull`.

## Layout

- `skill/SKILL.md` - the workflow Claude follows (keep the frontmatter `name`
  and a description that lists the trigger phrases).
- `skill/references/*.md` - loaded on demand from SKILL.md; every file SKILL.md
  names must exist.
- `skill/scripts/` - `render_card.py` (posters, carousels), `check_post.py`
  (AI-tell linter), `library.py` (asset library), `cut_sheet.py` (character
  sheets), `animate.py` (animated comic videos, all sizes, teaser, contact
  sheet, subtitles), `video_tools.py` (captions, reframe, brand, slideshow, cut), `brief.py` (intake brief), `titles.py` (titles board), `doctor.py` (prerequisite
  check), `sp_config.py` (where the personal config lives).
- `skill/hooks/social_post_hint.py` - the UserPromptSubmit hook that reminds
  Claude to use the skill; `hooks/hooks.json` and `.claude-plugin/` package the
  repo as a Claude Code plugin and marketplace.
- `skill/assets/` - `brand.example.json` and the starter characters.
- `examples/` - card specs and post samples used by the tests and the preview.
- `tests/` - `python3 -m unittest discover -s tests -v`.
- `dev/preview.py` - renders every example into `build/preview/sheet.png`,
  including a row of the thumbnail style options.
- `launch/` - the skill's own launch kit (poster, trailer scenes, post copy);
  `python3 launch/build_launch.py` renders it into `build/launch/`.

## Rules

1. **No personal data in the repo.** Names, handles, site/member IDs, logo
   paths, Wix or Buffer IDs belong in `~/.config/social-post/brand.json` (read
   through `sp_config.load_config()`), never in `skill/`. The test
   `NoPersonalData` and a grep for the owner's IDs must stay clean.
2. **Run the tests** after any script change, and **look at the preview** after
   any design change (`python3 dev/preview.py --example`, then Read the sheet).
3. A new AI-tell rule goes into `references/writing-style.md` **and**
   `scripts/check_post.py`, with a case added to `examples/posts-bad.json` and
   the test list in `tests/test_skill.py`.
4. A new poster layout or format: add an example card in `examples/` and make
   the preview render it.
5. **Platform sizes are fixed**: X, LinkedIn (posts and carousel slides) and
   the blog cover are 1:1 (`social.png`, 1080x1080); the YouTube thumbnail is
   16:9 (1280x720) with the artwork inset in a rounded-corner frame; WhatsApp
   status is 9:16. Do not reintroduce 4:5 or edge-to-edge thumbnails; the
   `Render` tests check these sizes and the frame.
6. **The user decides at every review point.** `references/decisions.md`
   lists the intake questions (channels, poster style, video platforms,
   length, kind, hero, goal; summarised by `scripts/brief.py` into the brief)
   and the points (brief, hook, titles board, visuals, thumbnail style, video format, sizes,
   script, sound, cut, drafts); SKILL.md marks each with **[card N]** and asks
   with AskUserQuestion, recommended option first. A new decision goes into
   both, and the `Decisions` test. For the thumbnail, step 3a renders
   `--thumbnail-options` before the card. A new thumbnail style goes into `THUMB_STYLES` in
   `render_card.py`, the table in `references/card-design.md`, and an example
   key so the preview shows it. A new hook style or title slot goes into
   `FAMILIES`/`SLOTS` in `scripts/titles.py` and the tables in
   `references/hooks.md` (the `Hooks` test checks they match).
7. **Triggering.** The SKILL.md description lists the trigger phrases and
   says to use the skill even when it is not named; keep it under 1024
   characters (the `Triggering` test). `install.py` adds a marked standing-rule
   block to `~/.claude/CLAUDE.md` (backup first, idempotent) and `--hook` adds
   the prompt hook; both are removed by `--uninstall`.
8. The skill must never publish: keep "drafts only" in SKILL.md hard rules and
   in every channel payload in `references/channels.md`.
9. Keep `SKILL.md` lean: detail goes into a reference file that SKILL.md points to.
10. Commit with Conventional Commits (`feat:`, `fix:`, `docs:`), push a branch,
   open a PR. Development happens in the private `social-post-skill-dev` repo;
   users pull the public `social-post-skill`, which only receives releases
   (see `docs/RELEASING.md`, not published).
