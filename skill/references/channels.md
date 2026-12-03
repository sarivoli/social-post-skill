# Channel specs and Buffer payloads

Always `saveToDraft: true`, `schedulingType: "automatic"`. Never set `mode`.
Image URLs and video URLs must be public direct links (see SKILL.md step 5).

## X (Twitter)

- 280 characters per tweet; any URL counts as 23. Up to 4 images or 1 video
  per tweet. Put the card on tweet 1: always the 1:1 `social.png`.
- Thread: 3-6 tweets. Tweet 1 = hook + why it matters. Middle = specifics.
  Last = links (repo, docs, blog) + 0-2 hashtags. Links may also appear
  in middle tweets where they are referenced.
- Line breaks are fine; keep each tweet scannable.

```json
{
  "channelId": "<twitter id>", "schedulingType": "automatic", "saveToDraft": true,
  "text": "<tweet 1>",
  "assets": [{"image": {"url": "<card url>", "metadata": {"altText": "<describe the card>"}}}],
  "metadata": {"twitter": {"thread": [
    {"text": "<tweet 1>", "assets": [{"image": {"url": "<card url>", "metadata": {"altText": "..."}}}]},
    {"text": "<tweet 2>"},
    {"text": "<last tweet with link>"}
  ]}}
}
```
Outer `text` must equal the first thread item's text.

## LinkedIn

- Up to 3000 characters; aim for 900-1600. Only ~210 characters show before
  "see more": the hook must land there.
- Blank line between short paragraphs. Hyphen lists are fine.
- Every link and reference is written out in the body (never a first comment).
  3-5 hashtags on the last line.
- One image asset: the 1:1 `social.png` (carousel slides are 1:1 too). For a
  video post, attach the video instead.

```json
{
  "channelId": "<linkedin id>", "schedulingType": "automatic", "saveToDraft": true,
  "text": "<post>",
  "assets": [{"image": {"url": "<card url>", "metadata": {"altText": "..."}}}]
}
```

## YouTube

Fields to produce (all saved in posts.json and posts.md even when no draft is made):

- **title**: 1-100 chars, aim for 50-70. Lead with the searchable phrase,
  then the angle. No clickbait the video does not deliver. No ALL CAPS
  beyond one word.
- **description**:
  1. First 2 lines (about 150 chars) = what the viewer gets. This shows in search.
  2. A short paragraph of context.
  3. `Chapters` with `00:00` timestamps if you know them (first must be 00:00,
     at least 3 chapters, each 10 s or longer).
  4. Links: project/repo, docs.
  5. The creator footer from the brand config (`~/.config/social-post/brand.json`) -> `youtube_footer`.
  6. Last line: 3 hashtags.
- **tags**: 8-15, total under 500 chars; mix exact search phrases
  ("jira automation", "github copilot agents") with the product name.
- **categoryId**: 28 Science & Technology (default for software), 27 Education
  (tutorials), 22 People & Blogs, 24 Entertainment.
- **type**: `regularVideo` for landscape or longer than 3 min; `short` for
  vertical/square and 3 min or less.
- **privacy**: `public` unless the user says otherwise. **madeForKids**: false.
- **thumbnail**: `thumbnail.jpg`, 1280x720 (16:9) with the rounded frame, in the
  style the user picked (SKILL.md step 3a). The user uploads it in YouTube
  Studio; Buffer cannot set it.

```json
{
  "channelId": "<youtube id>", "schedulingType": "automatic", "saveToDraft": true,
  "text": "<description>",
  "assets": [{"video": {"url": "<video url>", "metadata": {"title": "<title>"}}}],
  "metadata": {"youtube": {"type": "regularVideo", "title": "<title>", "categoryId": "28",
                           "privacy": "public", "madeForKids": false, "notifySubscribers": true}}
}
```
Buffer has no tags field for YouTube: give the tags to the user in posts.md
to paste into YouTube Studio.
