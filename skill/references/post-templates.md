# Post templates and extra hooks

Templates are shapes, not scripts. Every bracket is filled with something
specific from the context; if a slot cannot be filled truthfully, use another
template. All of them obey `writing-style.md` (no AI tells) and the house rules
(links in the body, no emojis).

## Extra hooks (beyond the four families in writing-style.md)

- "The bug that took me [time] was [one line]."
- "[Tool/practice] saved our team [real number] last [period]."
- "Every [role] I know does [habit]. I stopped."
- "I shipped [thing] [n] times before it worked. Here's what changed."
- "[Number] tickets, [number] repos, one afternoon."
- "Here is the [artifact] I use for [task]." (template, checklist, prompt)
- "What [audience] get wrong about [topic] is [specific thing]."

## 1. Release / launch (pillar: tools I build)

```
[Hook: the user-visible change in one line, or the problem it removes]

[2-3 sentences: who hit the problem and what it cost them, from issues,
commits or the developer's own words]

[What changed, as 2-5 hyphen lines, each a user outcome, not a code change]

[One honest limit or what is next]

[Link written out] [version] [how to get it]
```

## 2. Lesson / postmortem (story)

```
[Hook: "I almost..." / "Last week..."]

[The situation in one short paragraph, concrete]

[What went wrong, with the real detail (file, number, decision)]

[What I changed and why, one paragraph]

[The lesson in one sentence a reader can reuse]
```

## 3. How-to (value)

```
[Hook: "How to [outcome] (without [pain]):"]

[One line of context: when you need this]

[Steps 1-5, each one line, imperative]

[Where it breaks / when not to use it]

[Link to the repo, doc or blog post with the full version]
```

## 4. Contrarian take

```
[Hook: "Unpopular opinion: ..." / "[Common advice] cost us ..."]

[Why people believe the common advice, fairly stated]

[The evidence from your own work that changed your mind]

[What you do instead, specific]

[A real question to the reader, specific to the take]
```

## 5. Build in public (progress, not a release)

```
[Hook: what I'm building this week and the one hard part]

[What works now / what doesn't yet, honest]

[A small concrete detail: a screenshot description, a command, a number]

[What feedback you want, as a specific question]
```

## 6. Thread shape for X (3-6 tweets)

1. Hook + why it matters (image attached)
2-4. One idea per tweet, each standing alone if quoted
5. The honest limit or the lesson
6. Link(s) + 0-2 hashtags
