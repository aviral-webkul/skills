---
name: bagisto-blog
description: Use when asked to write or draft a blog post for bagisto.com — a feature guide, release post, comparison, or thought piece about Bagisto or a Bagisto extension — or to propose blog topics, make a post's featured image, or produce its WordPress HTML. Triggers include "write the blog", "blog for feature X", "blog topics", "featured image", "/bagisto-blog", "WordPress HTML", "blog like the last one".
license: MIT
metadata:
  author: webkul
---

# Bagisto Blog Pipeline

Turn a topic into a bagisto.com post: researched md → SEO header → screenshots and featured images → local HTML preview → classic-editor HTML. The user gives only the topic; everything else is decided here.

The user publishes on WordPress manually. The skill ends by handing over the files, and never logs in to, uploads to or creates anything on WordPress.

`<skill>` below means this skill's own directory.

## What the Skill Carries

Everything a post needs is inside the skill, so nothing depends on a folder outside it:

```
<skill>/
├── SKILL.md                         this file: the pipeline
├── references/
│   ├── writing-style.md             how a bagisto.com post reads, with before/after pairs
│   ├── featured-images.md           what stays fixed in a featured image, the layouts used, the layout menu
│   ├── wordpress-html.md            the HTML format bagisto.com stores, which md2wp.py writes
│   ├── registry.md                  shape, opener and featured layout of every live post, newest first
│   └── posts/
│       ├── index.md                 what each reference post is worth reading for, and what it gets wrong
│       └── <live-slug>/             live.md, featured-card.*, and source/ for posts this pipeline produced
├── assets/
│   └── featured-image-example.html  the brand source for featured images: logo SVG, palettes, type
└── scripts/                         new_post.py, validate.py, md2preview.py, md2wp.py, blogmd.py,
                                     frame_shots.py, shoot.cjs, capture_post.py
```

## Where a Post Lives

Every post is written to `artifacts/blogs/<blog-title>/` under the **current working directory**, the folder the session runs in. `<blog-title>` is the post's short kebab-case name, such as `eu-omnibus-directive`, and every file inside starts with it.

Create the folder before writing anything, from the working directory:

```
python3 <skill>/scripts/new_post.py <blog-title>
```

When `artifacts/` is missing, the script creates it with a `.gitignore` holding `*`, so git never sees the drafts. It then creates the post folder with `images/`, `featured-images/` and `raw/`, never overwrites a file, and prints the folder's absolute path. Run every other script from that folder.

```
artifacts/
├── .gitignore                            *
└── blogs/<blog-title>/
    ├── <blog-title>-bagisto.md               source of truth: SEO header and body, kept in step with the live post
    ├── <blog-title>-bagisto.html             browser preview, images inlined (md2preview.py)
    ├── <blog-title>-bagisto-wordpress.html   classic-editor HTML for the user to paste (md2wp.py)
    ├── <blog-title>-bagisto-details.md       focus keyphrase, SEO title, slug, meta description, code explanations
    ├── media-urls.json                       Media Library URL of each in-post image, once the user shares them
    ├── images/                               framed in-post images, the files the user uploads
    ├── featured-images/                      <blog-title>-bagisto-featured-light.png and -dark.png, 2544x1600; the light one is also the post's hero
    └── raw/                                  unframed shot-*.png, and the HTML source of the featured image
```

`artifacts/` is a plain folder on disk. It has nothing to do with Claude artifacts, and nothing in it is ever published as one. Never write a post anywhere else, including the shared `documentations/bagisto/blogs/` folder earlier posts used.

The worked examples are in `references/posts/`: `announcing-eu-omnibus-compliance-in-bagisto/source/` shows a full md header, and `how-we-protect-generative-ai-from-prompt-injection/source/` shows a post that passed every check.

## Prerequisites

- A running Bagisto instance for screenshots (any local/Docker install; the browser base URL must match its `APP_URL`, or admin redirects/session guards bounce the page).
- Playwright on the host, for screenshots and featured images. Any installed copy works: `export PW=$(readlink -f <bagisto>/packages/Webkul/Shop/node_modules/playwright)`.
- Network access while rendering: the featured image loads Inter from Google Fonts.
- Python 3 with Pillow (`pip install Pillow`).

## Step 0: Topic, References and Structure

**Proposing topics.** Read the CHANGELOG sections for the release and propose one feature per post, titled the Medusa way: the feature by name, then what it gives the reader. Live examples: "Bagisto Command Palette: A Faster Way to Navigate", "S3 Storage in Bagisto: Develop Locally, Deploy with Confidence". Leave out fixes a merchant or developer would never notice.

**Reading the references (mandatory, before drawing).** Read [references/posts/index.md](references/posts/index.md), then the `live.md` of the top two posts in [references/registry.md](references/registry.md), and of one live post in the shape you are about to draw. Look at their `featured-card.*` too. They show what the site publishes, and the index lists what each one got wrong, so the new post does not repeat it.

**Drawing the structure (mandatory, first).** Blogs that all share one skeleton (hook → "What is X" → why → Step 1..N → use cases → checklist → conclusion) read as AI-written. Structure is **drawn, not defaulted**:

1. Read [references/registry.md](references/registry.md): shapes and openers already used.
2. Pick a **shape** and an **opener** that differ from the top two registry rows. Shapes:
   - **Feature announcement (Medusa-style)** — bold dek, what changed and since which release, descriptive headings through how it works, what users see and how to enable it, a developer section with real code, a short get-started list
   - **Tutorial** — numbered steps (earned a rest; use sparingly)
   - **Problem-led** — 3–4 real pain scenarios, each resolved by the feature; how-to woven inside
   - **Narrative walkthrough** — one fictional-but-plausible merchant implements it end to end
   - **Q&A / FAQ-led** — headings are literal merchant/developer questions
   - **Comparison / decision** — old way vs new way, or Bagisto vs a proprietary SaaS / manual approach
   - **Deep-dive** — one aspect (e.g. the indexer, the ACL model) explored thoroughly, the feature tour hangs off it
   Openers: stat/market hook, provocative question, mini-story, pain enumeration, release/news peg, contrarian claim, evolution story.
3. Vary the furniture too — each of these appears in some posts and not others: comparison table, checklist, FAQ block, pull-quote, code block, mid-post CTA vs end CTA, H2-only vs H2+H3 depth.
4. Draw the **featured image layout** the same way: one that differs from the top two rows' `Featured layout`, from the menu in [references/featured-images.md](references/featured-images.md).
5. When the post is live, append a row to `references/registry.md` and add the post to `references/posts/`, as [the index](references/posts/index.md#adding-a-post-once-it-is-live) describes.

## Step 1: Research (never from memory)

Grep the actual implementation in the repo (`packages/Webkul/...`) — read config, routes, controllers, migrations. Verify **every** URL, route path, artisan command, config key and field name against the code (`php artisan route:list`, `php artisan list`, the `Config/` files, the migration columns). A wrong route or command in a public blog is a defect. For an extension post, research the extension package the same way.

Verify them again after every rewrite, by anyone. Rewording the Omnibus post dropped characters from two commands, and both went live.

Bagisto specifics worth grounding in code, not assumption: a package lives under `packages/Webkul/<Name>`, admin routes and shop routes are separate files, settings come from `Config/system.php`, ACL from `Config/acl.php`, and anything searchable touches Elasticsearch — state the real behaviour, not the marketing version.

## Step 2: Markdown File

`<blog-title>-bagisto.md` in the post folder, with an HTML-comment header first:

- Post title (the H1), SEO title, slug, meta description (≤156 chars), focus keyphrase (unique per post — check `references/registry.md` and existing bagisto.com posts), featured image and its alt text, tags, category `bagisto`.
- **Link plan**: hyperlinks distributed **evenly top-to-bottom**, ONE contextual link per section, never clustered at the end. **At least two are internal: distinct pages on `bagisto.com` itself**, chosen as [writing-style.md](references/writing-style.md#internal-links) describes and marked `(internal, bagisto.com)` in the plan. Subdomains (`docs.`, `devdocs.`, `demo.`, `forums.bagisto.com`) and `github.com/bagisto` are welcome, but do not count toward the two. Mix in authority outbound links (Laravel docs, RFCs, official vendor/regulator docs).
- **Image plan**: the light featured image as the hero, then each `raw/shot-*.png` → its framed `images/<name>-bagisto.png`.
- **Code explanations**: one sentence per code block, in block order, for the site's **Explain Code** plugin, as [writing-style.md](references/writing-style.md#code-explanations) describes. List them under a `Code explanations` line as `1.`, `2.`, … They reach the user through the details file and the handover reply, never through the post's HTML.
- Once live: a `Live:` line with the URL and date, and anything the live post still gets wrong.

Keyphrase must appear in: H1, first paragraph, meta description, ≥2 headings, featured alt. Body: real detail over marketing fluff — name actual settings, commands and edge behaviour found in Step 1.

**Write it to [writing-style.md](references/writing-style.md):** plain sentences, no contractions or taglines, Title Case headings that name their subject, every Bagisto version with its `v` prefix (Bagisto v2.5.1, since v2.5.1), and identifiers, paths and commands in backticks, which the HTML renders bold and italic.

**Draft so the publishing checks pass the first time**, rather than trimming afterwards:

1. **Plan the links before writing.** Pick the two (or more) `bagisto.com` pages, confirm each returns 200 (`curl -s -o /dev/null -w '%{http_code}' <url>`), and put them in the link plan with the sentence each will sit in. The Command Palette post went live with a 404 release-note link.
2. **Write every paragraph and list item to fit 150 characters, spaces included.** Budget one or two short sentences per paragraph as you write; [writing-style.md](references/writing-style.md#paragraphs) has the budget and where it usually breaks.
3. **Check the draft straight away:** `python3 <skill>/scripts/validate.py <blog-title>-bagisto.md`. Split every long paragraph at a sentence break, add any missing internal link where it reads naturally, and rerun until it passes. Do this before the images and the preview.
4. **Rerun it after every revision**, including wording the user sends back. A reworded paragraph is the usual way one goes over the limit.
5. **Write a code explanation as you write each code block.** `validate.py` fails while the count of explanations and code blocks differs.
6. **Keep the focus keyphrase inside Yoast's range.** It belongs in 0.5% to 3% of the words, code blocks included, and Yoast splits `buy_now` into "buy now". It also belongs in 30% to 75% of the H2 and H3 subheadings. Something the post names over and over takes a name without the keyphrase: the Buy Now post went to Yoast with 53 uses against a maximum of 39 until "the Buy Now cart" became "the separate cart". [writing-style.md](references/writing-style.md#keyphrase) has the rest.
7. **Wrap every code line at 60 characters**, so the site's code box never scrolls sideways. Put a chained call on its own line, four spaces deeper, as [writing-style.md](references/writing-style.md#code-blocks) shows.

## Step 3: Images

- **App shots**: a Playwright script against the running Bagisto admin/shop, viewport 1600×900, `deviceScaleFactor: 2`, authenticated via a saved storage state (log in once via a Playwright script and save `context.storageState()` if the state file is missing). Point the base URL at the running instance (must equal its `APP_URL`). Groom ugly demo data in the DB before shooting (junk product names, Faker customers, test orders), and restore anything you changed for a shot afterwards. Save to `raw/shot-<name>.png`.
  - **An expired admin session:** reuse the Admin e2e suite's `.state/admin-auth.json`, and when it has expired, refresh it by running one read-only admin spec (`tests/appearance/themes.spec.ts`). Never type admin credentials yourself.
  - **Crop out what is local to this install**, such as an installed extension in the admin sidebar (B2B Suite, Marketplace), unless the post is about it.
- **Featured images (required, both variants)**: write `raw/featured.html` for this post in the layout drawn at Step 0, following [featured-images.md](references/featured-images.md), and shoot it:
  ```
  node <skill>/scripts/shoot.cjs raw/featured.html featured-images/<blog-title>-bagisto-featured-light.png
  node <skill>/scripts/shoot.cjs "raw/featured.html#dark" featured-images/<blog-title>-bagisto-featured-dark.png
  ```
  Both come out 2544×1600 (1272×800 at 2x), the size of the Omnibus, S3 Storage and prompt-injection featured images. The light one is the WordPress featured image: the blog listing shows it as a 768×483 card, and Yoast serves it as og:image. **The brand is fixed, the composition is new every time:** `assets/featured-image-example.html` supplies the logo, palettes and type, not a layout to fill in. Open both PNGs and check them before moving on.
- **The featured image is the post's hero.** The light variant goes in the post right after the opening, with the featured alt: `![<Featured image alt>](featured-images/<blog-title>-bagisto-featured-light.png)`. Never design a separate banner for the post. The user uploads the image once and uses it for both, so the reader sees the same image on the listing card and at the top of the post. `validate.py` fails the md when the first image is anything else.
- **Third-party consoles** (payment dashboards, etc.): navigate via Playwright MCP, the user logs in themselves; never enter credentials.
- Frame app shots with `scripts/frame_shots.py` (window chrome + shadow on a light backdrop, so shots read as cards): it reads `raw/` and writes `images/`. Blur any account email / PII / API-key region before framing.
- **Name files for what they show**, in kebab-case. Live posts upload names like `file-management-page-in-the-bagisto-admin-showing-the-default-storage-driver-set-to-amazon-s3.webp`; never upload `download.png` or `Screenshot-from-…`.

## Step 4: Preview

`python3 <skill>/scripts/md2preview.py` → `<blog-title>-bagisto.html`, one self-contained page with the images inlined. Give the user its absolute path to open in a browser. **Never publish it, or anything else, as a Claude artifact.** The script reports the publishing checks without blocking; fix every failure before handing over. Fix on feedback before touching WordPress.

## Handing Over

The script also writes `<blog-title>-bagisto-details.md`: the focus keyphrase, SEO title, slug, meta description and every code block's explanation, ready to paste. `md2wp.py` rewrites it too, so it always matches the md.

**End every reply that hands the post over, the preview or the WordPress HTML, with those same five details**, copied from that file:

```
Focus keyphrase: …
SEO title: …
Slug: …
Meta description: …
Code blocks explanation:
1. …
```

Give the file's absolute path above them, so the user can open it rather than scroll back.

## Step 5: WordPress HTML

bagisto.com stores posts as **classic-editor HTML**, not blocks; [wordpress-html.md](references/wordpress-html.md) describes the format. The user pastes it and publishes the post manually.

1. `python3 <skill>/scripts/md2wp.py` → `<blog-title>-bagisto-wordpress.html`, plus the title, slug, tags, featured image and Yoast fields. It writes nothing while a publishing check fails, and will not overwrite an existing file, which may hold hand edits, without `--force`. It writes the format the user pastes, which [wordpress-html.md](references/wordpress-html.md) describes:
   - every image centred in a `<figure>`, with no caption: `<figure><img class="aligncenter" src="…" alt="…" /></figure>`;
   - each code block as `<pre class="lang:php decode:true">`, its language taken from the code fence (`bash` becomes `lang:sh`), and nothing after it: the user enters the explanations in the site's Explain Code plugin from the details file, so the content carries no Explain Code box;
   - inline code in bold and italic, `<em><strong>image_url()</strong></em>`, never `<code>` or backticks; a heading keeps it as plain text;
   - tables inside `<div class="tw">`, and bare paragraphs split by blank lines with block elements on their own lines.
2. Each in-post image stays a `{{IMG:<file>}}` placeholder until its URL is known. When the user shares the Media Library URLs, put them in `media-urls.json` and rerun with `--force`. The hero's URL is the featured image's own upload.
3. **`python3 <skill>/scripts/validate.py` must pass on the final WordPress HTML before it is handed over, and again after any hand edit.** It fails on:
   - a paragraph or list item over 150 characters, spaces included;
   - fewer than two internal links to distinct `bagisto.com` pages (subdomains do not count);
   - a `data:` image URI (the Omnibus post went live with three, 1.2 MB of page HTML);
   - a leftover `{{IMG:…}}` placeholder;
   - on the md, a code block without its one-line explanation, or one over 150 characters;
   - passive voice in more than 10% of sentences, Yoast's readability limit, listing each passive sentence;
   - the focus keyphrase outside 0.5% to 3% of the words, or in fewer than 30% or more than 75% of the H2 and H3 subheadings, Yoast's two keyphrase checks (on the HTML it reads the keyphrase from the md beside it);
   - a code line over 60 characters;
   - a Bagisto version without its `v` prefix, such as "Bagisto 2.5" or "since 2.5.1" (code is not checked, and another product's version, such as TLS 1.3, is left alone);
   - on the md, a first image that is not the light featured image with the featured alt;
   - on the HTML, an image without `class="aligncenter"`, or one with a caption;
   - on the HTML, an inline `<code>` element or an Explain Code box.
4. When the user says the post is live: bring the md in line with the live wording, add the `Live:` line, append the `references/registry.md` row, add the post to `references/posts/`, and rerun `md2preview.py` so the details file matches.

## Fixing a Published Post

When the user hands over a live post's HTML to bring up to the checks, change only what fails them and keep every other byte. Work in `artifacts/blogs/<blog-title>/` like any other post; `references/posts/how-to-optimize-core-web-vitals-for-bagisto/source/` is a finished example.

1. Keep their file as `published.html`, and write the fix to `<blog-title>-bagisto-wordpress.html` beside it, through exact string replacements that each must match once. Published HTML often holds non-breaking spaces, so let a space in the search text match `[  ]+`.
2. **Paragraphs over 150 characters**: split at a sentence break, fixing grammar only inside the sentences you touch. Links and bold stay where they were.
3. **Headings**: plain text in Title Case that names the section. A heading wrapped in `<strong>` drops out of the sidebar table of contents, and one that repeats the post title or says "Let's Get Started" tells the reader nothing.
4. **Alt text**: open every image and describe what it shows, including real numbers such as a score. Slug-style alts like `bagisto-laravel-eCommerce-…` count as missing.
5. Drop editor markers such as `class="wk-highlight-error"`, which wp-admin adds to a paragraph that fails its check, and every `<!--more-->` tag, which the editor shows as an empty "More" image. Remove a `<p>` that only wrapped one.
6. **Passive voice over 10%**: rewrite each sentence `validate.py` lists in the active voice, keeping its meaning, links and bold.
7. `validate.py` must pass on the result. Write `<blog-title>-bagisto-details.md` from the live page's title, slug and meta description, and say what you could not see, such as the saved focus keyphrase.

## Scripts (`<skill>/scripts/`)

Run `new_post.py` from the working directory and the rest from the post folder; with no argument the md scripts pick the `*-bagisto.md` there. `frame_shots.py` takes its shot map as `raw.png=framed.png` arguments, and refuses to run without one.

- `new_post.py <blog-title>` — creates `artifacts/blogs/<blog-title>/` under the working directory, and `artifacts/.gitignore` holding `*` when it is missing
- `validate.py [file]` — the publishing gate, on the md or the WordPress HTML (default: the `*-bagisto-wordpress.html` here); prints the keyphrase count against Yoast's maximum; exits 1 on any failure
- `md2preview.py [post.md] [out.html]` — md → self-contained preview HTML and `<post>-details.md`; reports the publishing checks
- `md2wp.py [post.md] [out.html] [--force]` — md → classic-editor HTML in the format the user pastes (centred images without captions, `lang:` code blocks without Explain Code boxes, inline code in `<em><strong>`, tables in `div.tw`), with Media Library URLs from `media-urls.json`; refuses while a check fails; prints the sidebar and Yoast fields and rewrites `<post>-details.md`
- `blogmd.py` — the parsing and checks the three scripts share
- `shoot.cjs <page.html>[#dark] <out.png> [width] [height]` — screenshots an HTML page at 2x after its fonts load (default 1272×800, the featured image)
- `frame_shots.py [post-dir] [raw.png=framed.png ...]` — window-chrome framing + PII blur, `raw/` → `images/` (add a blur box if a shot shows emails/tokens)
- `capture_post.py <live-url> [out-dir]` — saves a live bagisto.com post into `references/posts/<live-slug>/` as `live.md` and its listing card

## Red Flags

- A post folder anywhere but `artifacts/blogs/<blog-title>/` under the working directory, or an `artifacts/` without its `*` `.gitignore`
- Drafting before reading `references/posts/index.md` and the top two registry posts
- Skeleton matches either of the top two registry rows → redraw before writing
- "What Is X?" as the second heading again → you defaulted to the tutorial shape
- All links piled into the last two sections → violates the even-distribution rule
- A URL / route / artisan command you did not verify against the code this session, or did not re-check after the text was reworded
- A paragraph or list item over 150 characters
- Fewer than two internal links to distinct `bagisto.com` pages; `docs.`, `devdocs.`, `demo.` and other subdomains do not count
- A code block without its Explain Code sentence, or explanations entered in a different order from the blocks
- An Explain Code box or an inline `<code>` element in the WordPress HTML
- A Bagisto version without its `v` prefix: "Bagisto 2.5.1", "since 2.5", "Before 2.5.1"
- A hero image that is not the light featured image, or a separate banner designed for the post
- Passive voice in more than 10% of sentences
- The focus keyphrase in more than 3% of the words, or in more than 75% of the subheadings, as the Buy Now post first was: a thing the post names often should not carry the keyphrase in its name
- A code line over 60 characters, which scrolls sideways in the site's code box
- An image that is not centred, or that carries a caption
- A `<!--more-->` tag left in the post
- WordPress HTML handed over without a passing `validate.py` run on that exact file
- "Today we're releasing" or "Until now" about a feature that shipped in an earlier release
- A contraction, a slogan, or a tagline as the closing line
- A missing featured image, or one that is not 2544×1600 in both light and dark
- A featured image in the same layout as either of the last two posts, with only the words and the visual swapped
- A handover reply that does not end with the five details from `<blog-title>-bagisto-details.md`
- An image file named `download.png`, `Screenshot-from-…` or anything else that does not say what it shows
- Secrets, real customer emails, or unmasked tokens / API keys visible in a screenshot
- The word PIM, CRM, Krayin or UnoPIM anywhere in the post, the featured image or the alt text — this is a Bagisto blog; wording carried over from another Webkul product is a defect
- The preview shared as a Claude artifact instead of handed over as a local file
- Logging in to, uploading to or creating a post on WordPress — the user publishes manually
