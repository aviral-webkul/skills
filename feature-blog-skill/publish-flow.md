# bagisto.com WordPress Publish Flow

Loading a post into bagisto.com as a draft. Referenced by Step 5 of SKILL.md. **Draft only — the user clicks Publish.**

## What the Site Expects

Checked against the live Omnibus, S3 Storage and Command Palette posts on 13 Nov 2026.

- **Classic-editor HTML, pasted in the Text tab.** Post content carries no block markup. `<slug>.html` uses plain tags only, as `post-template.html` shows: `<p class="">`, `<h2>`/`<h3>`, `<ul>`/`<ol>`/`<li>`, `<strong>`, `<a target="_blank" rel="noopener">`, `<em><strong><small>` for inline code (never inline `<code>`), `<pre class="lang:default decode:true">` for code blocks, `<img>`, and no inline styles.
- **No `<!--more-->` tags.** The classic editor shows each one as an empty "More" image.
- **Yoast readability**: at most 10% of sentences in the passive voice. `validate.py` checks it.
- **No H1 in the content.** The theme prints the title, and builds a sidebar table of contents from the H2s and H3s. A heading whose text is wrapped in `<strong>` is left out of it, so headings stay plain text.
- **Code blocks** are `<pre class="lang:default decode:true">`, with no `<code>` inside, rendered by the Crayon/Urvanov highlighter. Escape `&`, `<` and `>` inside them (`->` is written `-&gt;`, `=>` is `=&gt;`), as the editor's Text tab expects. Never replace them with arrows such as `→`.
- **Explain Code**: the site's `wkcb` plugin adds an **Explain Code** button under every highlighted block. It types out the post's stored explanations, read from the page's `wkcb-explanation-data` JSON as `{"result":[["…"],["…"]]}`, and matches them to blocks **by position**. A block without an explanation has nothing to show. Inside one, `/b` starts bold and `/n` breaks the line.
- **Images** are Media Library uploads: `<img class="alignnone size-full wp-image-ID" src="<media URL>" alt="…" width="…" height="…" />`, with `wp-image-ID` replaced by the media ID after upload. Descriptive kebab-case file names starting with the slug. Never a `data:` URI.
- **Featured image**: the light 2544×1600 variant. The blog listing shows it as a 768×483 card, and Yoast serves it as og:image.
- **SEO plugin**: Yoast SEO. Focus keyphrase, SEO title and meta description live in its box below the editor.
- **Links**: at least three internal (bagisto.com, subdomains included, one of them a previous post) and two outbound, every one with `target="_blank" rel="noopener"`.
- **Never leave attributes copied from other sites or editors:** `style="animation: …"`, `data-pm-slice`, `id="object-object"`, or Tailwind classes such as `text-ui-fg-base`.
- **Category** `bagisto`. Reuse existing tags (bagisto, Laravel, bagisto ecommerce platform, Open Source, open source ecommerce platform) before creating new ones.
- **URLs that exist**: `https://demo.bagisto.com/`, `https://devdocs.bagisto.com/`, `https://docs.bagisto.com/`, `https://forums.bagisto.com/`, `https://github.com/bagisto/bagisto`. Verify any deep link resolves (200) before shipping it.

## Manual Path

How the Omnibus post went live. Give the user these steps with the post's own values, which `validate.py` prints from the md.

1. **Media → Add New Media File**: upload every file in `images/` and the light featured image. Set each alt text from the md, and copy each URL and media ID.
2. Put each uploaded URL in the `src` of its `<img>` in `<slug>.html`, replace each `wp-image-ID` with its media ID, then run `validate.py`. Paste nothing until it passes, and run it again on the file after any hand edit.
3. **Posts → Add New Post**: enter the post title, switch the editor to the **Text** tab (not Visual), and paste the whole `<slug>.html`.
4. Sidebar: category, tags, **Featured image** (the light variant), and the slug.
5. Yoast box: focus keyphrase, SEO title, meta description.
6. **Explain Code**: enter the Explain Code lines `validate.py` printed, one per code block, in the same order as the blocks.
7. **Save Draft → Preview**, check the images load from `bagisto.com/wp-content/uploads/`, and click **Explain Code** under each block.

## Automated Path (Not Used)

Playwright runs headless only, so the skill never opens a browser for the user to log in to wp-admin, and never uses the Playwright MCP tools. Use the manual path above. The notes below are kept only as a reference for a future headless flow; do not follow them.

### Serving local files to the page

The wp-admin page (https) cannot read local files directly; serve them over HTTP:

```
python3 cors_server.py <post-folder> 8765
```

Plain `http.server` fails twice: no CORS header, and Chrome's Private Network Access blocks https → `http://127.0.0.1` fetches unless the OPTIONS response carries `Access-Control-Allow-Private-Network: true`. The bundled server sends both. Never pipe image bytes through the model's context — in page JS: `fetch('http://127.0.0.1:8765/...')` → Blob → FormData → POST `/wp-json/wp/v2/media`.

### Steps

1. The user logs in to wp-admin in the Playwright MCP browser. Every REST call sends `X-WP-Nonce: window.wpApiSettings.nonce`.
2. Upload each image to `/wp/v2/media` with its `alt_text`; put the returned `source_url` values in the `<img>` tags of `<slug>.html`; note the featured image's media id.
3. Run `validate.py`, then create the draft: POST `/wp/v2/posts` with `title`, `slug`, `content` (the file's contents), `status: 'draft'`, `categories`, `tags` and `featured_media`. Resolve ids by name (`/wp/v2/categories?search=bagisto`, `/wp/v2/tags?search=`), creating missing tags.
4. Yoast is not writable through core REST. Open `post.php?post=<id>&action=edit`, fill its focus keyphrase, SEO title and meta description in the Yoast box, then **Save Draft**. Learn the field ids on the first run rather than assuming them.

### If the editor turns out to be Gutenberg

- Run REST writes from `post-new.php`: the safety classifier has blocked identical flows from other pages, and raw `fetch POST /wp-json/wp/v2/posts/<id>` updates can be blocked even there. Prefer `wp.data.dispatch('core/editor').editPost({...})` + `savePost()`.
- An open editor tab does not see a REST content change, and its next save reverts it. After any external change: `resetEditorBlocks(wp.blocks.parse(freshRaw))`, then `savePost()`.
- Yoast through the store: `wp.data.dispatch('yoast-seo/editor').setFocusKeyword(kp)` and `.updateData({description: metaDesc})`, then save again.

## Done Means Verified

**Draft only — the user clicks Publish.** Before reporting done: a REST readback of the post (title, slug, `status: draft`, category, `featured_media`), its `content.raw` saved to a file and passed through `validate.py`, plus a frontend preview screenshot.
