# Wix blog drafts

Target: the brand config -> `wix` (`site_id`, `site_url`, `author_member_id`,
`author_name`, `categories` name->id map, `default_category`).

**First-time setup** (when `wix.site_id` is empty): `ListWixSites`, ask the user
which site holds the blog, `GetSiteContext` to confirm Wix Blog is installed
(ask before installing it), then read the newest published posts
(`GET https://www.wixapis.com/blog/v3/posts?paging.limit=10`) for the author
`memberId` the user already writes as, and `GET .../blog/v3/categories` for the
category ids. Show the user what you found and, with their OK, save it into the
brand config. Never create site members.

Set `categoryIds` on every draft (default category unless the topic clearly fits
another). Use a short slug in the style of the site's existing post URLs if the
API allows.

## Rules

- **Draft only.** `POST https://www.wixapis.com/blog/v3/draft-posts` with
  `"publish": false` (or omit `publish`). Never call Publish Draft Post. Never
  set `publish: true`. The user publishes from the Wix dashboard.
- The site needs the **Wix Blog** app. If a call fails because Blog is not
  installed, tell the user and ask before installing it (installing changes
  their site).
- Load the Wix tools first (`WixREADME` once per conversation), then use
  `ExecuteWixAPI` (or `CallWixSiteAPI`) with the docs URL as source:
  https://dev.wix.com/docs/api-reference/business-solutions/blog/skills/how-to-create-blog-posts

## Steps

1. **Author:** `wix.author_member_id` from the brand config. Never create members.
2. **Cover image:** upload `social.png` (1:1) with `UploadImageToWixSite` (base64 of the
   whole file, `siteId` from brand.json). Use the returned media id (without the
   `wix:image://v1/` prefix).
3. **Body:** convert the article to Ricos JSON: `HEADING` (headingData.level 2/3),
   `PARAGRAPH`, `BULLETED_LIST`/`ORDERED_LIST` > `LIST_ITEM` > `PARAGRAPH` > `TEXT`,
   `BLOCKQUOTE` > `PARAGRAPH`, `CODE_BLOCK` for commands, links as a `LINK`
   decoration on TEXT. Every TEXT node sits inside a PARAGRAPH.
4. **Create the draft:**
   ```json
   {"draftPost": {"title": "...", "memberId": "<author>", "excerpt": "<1-2 sentences>",
     "richContent": {"nodes": [...]},
     "media": {"wixMedia": {"image": {"id": "<media id>"}}, "displayed": true, "custom": true}},
    "publish": false}
   ```
5. **Verify:** read it back from the draft posts API and confirm it is not
   published (no `firstPublishedDate`). Give the user the dashboard link to the
   blog's Drafts tab.

## Article shape

- Title: the poster headline or a sharper long-form version (under 70 chars).
- Opening: the same hook as LinkedIn, expanded into a short scene or problem.
- 3-5 `##` sections with concrete detail: what, why, how, a real example
  (commands, screenshots described, file names), limits and what is next.
- Close with the links (repo, docs, video) written out, and one line inviting
  replies or issues.
- 900-1800 words. Same banned list as the social posts.
