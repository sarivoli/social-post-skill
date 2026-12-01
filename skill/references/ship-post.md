# Ship post: build in public from the commit log

Use after a release, a merged PR or a deploy, when the post should come from
what actually shipped.

## Steps

1. **Read what shipped.**
   - Release: `git describe --tags --abbrev=0` for the previous tag, then
     `git log <prev>..<new> --no-merges --format='%h %s%n%b'` and
     `git diff --stat <prev>..<new>`.
   - Merged PR/MR: `gh pr view <n> --json title,body,commits,files` (or the
     GitLab MR) plus its diff stat.
   - Deploy without tags: `git log --since=<date> --no-merges`.
   - Read CHANGELOG / release notes if present.
2. **Ask the developer one question** before writing (skip only if they already
   said it in the request): "What changed for users in this release, in your
   words, and is there anything you saw or heard from a user about it?"
   Their answer is the main source for the user-facing angle.
3. **Group commits into user outcomes.** Drop refactors, CI, deps and typo fixes
   unless they matter to users (speed, security, compatibility).
4. **Draft** (all drafts, nothing posted):
   - X: one post or a short thread (release template in `post-templates.md`).
   - LinkedIn: the fuller story, links in the body.
   - Optional subreddit draft (saved to the package as `reddit.md` for the user
     to post by hand; there is no Reddit connection): plain title, body that
     leads with the problem it solves, no marketing words, follows the
     subreddit's self-promotion rules (ask which subreddit).
   - Posters: `big_word` = the version ("v1.9") with composition `behind` works
     well for releases.

## Hard rules

- **No number that is not in the commits, the diff, the changelog or the
  developer's answer.** "12 commits", "3 new commands" are fine if counted;
  "2x faster" only if someone measured it and said so.
- **No claims about user behaviour nobody reported.** Not "users love", "teams
  are adopting", "the most requested feature" unless the developer said it.
- **Drafts only**, like everything else in this skill.
- Credit contributors by handle only if they are in the commits and the
  developer agrees.
