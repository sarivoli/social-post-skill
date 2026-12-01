# Security policy

## Supported versions

Only the latest release of social-post receives fixes. Update with `git pull`
(installed with `--link`) or by re-running `python3 install.py`.

## Reporting a vulnerability

Please **do not open a public issue** for security problems.

Report privately through GitHub:
[Security > Report a vulnerability](https://github.com/sarivoli/social-post-skill/security/advisories/new).

Include what you found, how to reproduce it and the version (`VERSION` file).
You will get an answer within 7 days, and a fix or a plan within 30 days for
confirmed issues. Credit is given in the release notes unless you prefer not.

## What the skill touches

- It runs locally inside Claude Code and **never publishes**: Buffer posts are
  drafts and Wix blog posts are unpublished drafts.
- Personal settings (names, handles, logo path, Wix and Buffer IDs) live in
  `~/.config/social-post/brand.json`, outside the repo. Never commit that file.
- Connectors (Buffer, Wix, Picsart, Figma) use your own sign-in in Claude; the
  skill stores no tokens or passwords.
- Rendering runs a local headless Chrome on files in your package folder.
