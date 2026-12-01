---
name: bagisto-blog
description: Use when asked to write, draft, or publish a blog post for bagisto.com — a feature guide, release post, comparison, or thought piece about Bagisto or a Bagisto extension — or to propose blog topics or make a post's featured image. Triggers include "write the blog", "blog for feature X", "blog topics", "featured image", "/bagisto-blog", "publish to bagisto.com", "blog like the last one".
license: MIT
metadata:
  author: webkul
---

# Bagisto Blog Pipeline

Turn a topic into a bagisto.com post: research → the article in classic-editor HTML → the SEO fields and Code part explanations in a md → hero banner, images and featured images → WordPress draft. The user gives only the topic; everything else is decided here.

The post's job is to explain **one idea** from real Bagisto work, show the **logic** that makes it work, and pass Yoast without writing for the robot. Write for any developer or merchant who uses Bagisto, not for our team, and feature the idea and its uses rather than selling Bagisto.

## Where a Post Lives

Each post gets its own folder, `blogs/<topic>/`, under the Bagisto project root: the directory the session started in, or the Bagisto project the user names. Create `blogs/` there if it does not exist yet. Run `validate.py` from the post folder. A post is **two files named after the slug**, and nothing else is generated:

```
<topic>/
├── <slug>.html                the article: the WordPress post body, written directly in the house HTML and pasted into the Text tab
├── <slug>.md                  the post title, the SEO fields table, and the Code part explanations, nothing else
├── images/                    the in-post images uploaded to WordPress: <slug>-banner.png, diagrams, framed shots
├── featured-images/           <slug>-featured-light.png and -dark.png, 2544x1600
└── raw/                       banner.html, diagram SVG sources, featured.html, unframed shot-*.png
```

## Prerequisites

- A running Bagisto instance for screenshots (any local/Docker install; the browser base URL must match its `APP_URL`, or admin redirects/session guards bounce the page).
- Playwright on the host, for screenshots, the hero banner and featured images. Any installed copy works: `export PW=$(readlink -f <bagisto>/packages/Webkul/Shop/node_modules/playwright)`.
  - **When `packages/Webkul/Shop/node_modules/playwright` does not exist**, install it from the Shop package: `cd <bagisto>/packages/Webkul/Shop && npm install && npm run install:browsers`. Then set `PW` as above and continue. The Admin package works the same way (`packages/Webkul/Admin`).
  - Run Playwright headless only.
- Network access while rendering: the banner and the featured image load Inter from Google Fonts.
- Python 3 with Pillow (`pip install Pillow`).
- For WordPress, **the user logs in themselves**. Never enter or ask for credentials.

## Step 0: Topic and Keyphrase

**Proposing topics.** Read the CHANGELOG sections for the release and propose one feature per post, titled the Medusa way: the feature by name, then what it gives the reader. Live examples: "Bagisto Command Palette: A Faster Way to Navigate", "S3 Storage in Bagisto: Develop Locally, Deploy with Confidence". Leave out fixes a merchant or developer would never notice. One idea per post; a second idea is the next post.

**The focus keyphrase** is up to four content words that read naturally in a sentence. A brand-led product name reads best: `Bagisto Agent Skills`, `Bagisto Database Support`. Check `registry.md` and never reuse one.

**The featured image layout** is drawn from the menu in [featured-images.md](featured-images.md), different from the last two rows' `Featured layout` in `registry.md`.

## Step 1: Research (never from memory)

Grep the actual implementation in the repo (`packages/Webkul/...`) — read config, routes, controllers, migrations. Verify **every** URL, route path, artisan command, config key and field name against the code (`php artisan route:list`, `php artisan list`, the `Config/` files, the migration columns). A wrong route or command in a public blog is a defect. For an extension post, research the extension package the same way.

Verify them again after every rewrite, by anyone. Rewording the Omnibus post dropped characters from two commands, and both went live.

Bagisto specifics worth grounding in code, not assumption: a package lives under `packages/Webkul/<Name>`, admin routes and shop routes are separate files, settings come from `Config/system.php`, ACL from `Config/acl.php`, and anything searchable touches Elasticsearch — state the real behaviour, not the marketing version.

## Step 2: The Article (`<slug>.html`)

Write the article directly in the house HTML, starting from `post-template.html`. The user edits this file by hand, so it is the source of truth: never regenerate it, change it with exact string replacements. Every post has this shape, in this order, and `validate.py` checks each part.

1. **No H1.** The title goes in the WordPress title field and in the md's `#` line, carrying the keyphrase.
2. **Intro:** one `<p class="">` of one or two sentences that opens with an action, not a definition, and holds the exact keyphrase in `<strong>`. Bold the keyphrase and two to four benefit words, no more:
   > Add **Bagisto Agent Skills** to your Bagisto project and let AI build **structured**, **deployment-ready** features following **Bagisto's architecture**.
3. **Hero image** straight after the intro (Step 4).
4. **Four to six H2s** in Title Case, three to five words each, written as a promise or a reason. Never "Overview" or "Final Thought". At least two carry the keyphrase. The approved pattern:

   | Job | Example heading |
   |---|---|
   | Introduce the subject | `Meet Bagisto Agent Skills` |
   | Name the problem | `Why AI Needs Bagisto Context` |
   | Show the uses or the solution (keyphrase) | `What Bagisto Agent Skills Unlock` |
   | Practical guidance | `Build Better with Bagisto` |
   | Close with a call to action | `Go Ahead with Bagisto` |

   The solution H2 may carry H3s, one per use case or mechanism, also in Title Case. The first H2 says plainly what the feature is and what the reader gets, not how hard it was to build.
5. **Closing H2 `Go Ahead with Bagisto`:** one or two paragraphs restating the keyphrase and the benefit, then the last paragraph `<strong>Get started today:</strong> Follow the <a …>guide</a>.`

**Lists where the content is a list:** use cases → `<ul>` with a `<strong>Label:</strong>` lead-in per item; the reader's questions or steps → `<ol>`.

### HTML Rules

Only plain tags, exactly as `post-template.html` shows them:

- `<p class="">` for every paragraph; `<h2>`, `<h3>`, `<ul>`, `<ol>`, `<li>`, `<strong>`.
- `<a href="…" target="_blank" rel="noopener">` on every link.
- **Inline code** as `<em><strong><small>db_grammar()</small></strong></em>`, **never `<code>`**.
- **Code blocks** as `<pre class="lang:default decode:true">`, no `<code>` inside, with `&`, `<` and `>` escaped: `->` is written `-&gt;`, `=>` is `=&gt;`, `&&` is `&amp;&amp;`. Never an arrow glyph such as `→`.
- **Images** as `<img class="alignnone size-full wp-image-ID" src="<Media Library URL>" alt="…" width="…" height="…" />`, with the real pixel size, and `wp-image-ID` replaced by the media ID once known.
- No inline styles.
- No `<h1>`, no `<!--more-->`, no attributes copied from other editors (`data-pm-slice`, `style="animation: …"`, Tailwind classes, `wk-highlight-error`).

### Keyphrase Placement

Hit all of these; `validate.py` measures them:

- SEO title (at the beginning), slug, meta description (first words), post title, featured image alt;
- the first paragraph, in `<strong>`;
- at least two H2s;
- every image `alt`;
- once in a `//` or `#` comment inside a code block;
- spread evenly: intro → solution H2 → mid-body → a later H2 → the close. Five hits clustered at the end score the same density and still fail Yoast's distribution;
- density **0.8–1.5%**, measured, never guessed; at least **300 prose words**.

### Links

One contextual link per section, spread top to bottom, never clustered at the end. At least **three internal links** to distinct `bagisto.com` pages (`devdocs.` and `docs.` count): the homepage in the intro or first section, the relevant product page or release note, and **one previous Bagisto post**. At least **two outbound links** to authoritative docs: `php.net`, `laravel.com`, vendor docs, RFCs, GitHub. Confirm each returns 200 (`curl -s -o /dev/null -w '%{http_code}' -L <url>`); a shallow URL that resolves beats a plausible-looking 404.

### Code

**Show the logic, never the plumbing.**

- **3–5 code blocks, each 2–8 lines.** The most important idea gets its own two-line block so it cannot be missed.
- Allowed: the expression, the formula, the branch, the data shape, commands (`php artisan …`, `vendor/bin/pint`), and `//` comments that carry meaning.
- Not allowed: `class …` bodies, `public function` / `protected function` signatures, `extends`, `return view(…)`, controllers, service providers, imports, docblocks.
- Show a concrete before and after: a generic two-line snippet that fails, then the same lines done right.
- Keep inline code to what the reader must copy or recognise. It gets no Code part explanation.

**Write it to [writing-style.md](writing-style.md):** plain sentences, active voice, no contractions or taglines, the reader as "you". Write every paragraph and list item to fit 160 characters, spaces included: one or two sentences.

## Step 3: The SEO and Code File (`<slug>.md`)

The md holds **only** the post title, the SEO fields and the Code part explanations. The article never goes in it.

~~~~
# <Post title, carrying the keyphrase>

## SEO fields

| Field | Value |
|---|---|
| **Focus keyphrase** | Bagisto Database Support |
| **SEO title** | Bagisto Database Support: MySQL, MariaDB, and PostgreSQL |
| **Slug** | bagisto-database-support |
| **Meta description** | Bagisto Database Support runs one codebase on … |
| **Featured image** | featured-images/<slug>-featured-light.png |
| **Featured image alt** | Bagisto Database Support with … |
| **Tags** | Bagisto, PostgreSQL, … |
| **Category** | bagisto |

## Code part explanations

| # | Where it appears |
|---|---|
| 1 | Why Portable SQL Breaks Quietly — code block |

### 1. The hardcoded LIKE query

```php
// Passes on MySQL, misses matches on PostgreSQL.
$query->where('name', 'like', '%'.$search.'%');
```

**Explain Code:** One sentence of at most 150 characters for the site's Explain Code button.

One to three paragraphs on what it does and why it is right. Explain the decision, not the syntax.
~~~~

| Field | Rule |
|---|---|
| **Focus keyphrase** | Up to four content words, never used before |
| **SEO title** | **Begins with the exact keyphrase**, 40–60 characters |
| **Slug** | The keyphrase lowercased and hyphenated, a full match |
| **Meta description** | 120–140 characters, keyphrase in the first few words, ends with the benefit. Yoast shows the post date in front of it ("Nov 16, 2026 – ", about 15 characters) and warns past 156 in total |
| **Featured image alt** | Describes the featured image and carries the keyphrase |

**Code part explanations:** one entry per `<pre>` code block in the HTML, in document order, and none for inline code. Each entry is `### N. <short name>`, the snippet byte-identical to the block as it reads on the page (the HTML unescaped, comments included), its `**Explain Code:**` line, then one to three paragraphs. Write each entry as you write its block.

**Check straight away:** `python3 <skill>/validate.py`, and rerun after every revision, including wording or HTML the user sends back.

## Step 4: Images

| Image | How it is made |
|---|---|
| **Hero banner** (straight after the intro, required) | Copy `banner-example.html` to `raw/banner.html` and keep its layout: an eyebrow line, a two-tone headline, a subtitle and chips on the left; a tilted product-UI mock with a floating badge on the right, showing the post's own feature (a real screen, prompt or snippet); a footer tag bottom left. Rewrite every string and use a **new palette every post**; never reuse the previous banner's colours. Shoot at 1600×840 (3200×1680 at 2x) and downscale to **1600×840** as `images/<slug>-banner.png`. |
| **Diagram** (when the post explains a mechanism with no UI) | Light SVG at `raw/<slug>.svg`, rendered at 2x and downscaled to 1240×500 as `images/<slug>.png`. It shows the contrast the post is built on, the before and after, not the headings again. Palette: `#0f172a` text, `#64748b` muted, `#2563eb` the mechanism, `#16a34a` the win, `#f8fafc` box fill. |
| **Screenshots** (when the post shows a screen) | Real app shots, cropped tight and framed (below). |
| **Featured images** (required, light and dark) | The WordPress featured image and og:image, 2544×1600, from [featured-images.md](featured-images.md). |

```
node <skill>/shoot.cjs raw/banner.html raw/banner@2x.png 1600 840
node <skill>/shoot.cjs raw/featured.html featured-images/<slug>-featured-light.png
node <skill>/shoot.cjs "raw/featured.html#dark" featured-images/<slug>-featured-dark.png
```

- Code shown in an image must be valid and formatted to Bagisto's style (Pint, no `=>` alignment), with font ligatures off so `=>` never renders as an arrow.
- Every `alt` describes the image and contains the keyphrase once. `width` and `height` in the `<img>` equal the real pixel size.
- **App shots**: a Playwright script against the running Bagisto admin/shop, viewport 1600×900, `deviceScaleFactor: 2`, authenticated via a saved storage state. Point the base URL at the running instance (must equal its `APP_URL`). Groom ugly demo data in the DB before shooting (junk product names, Faker customers, test orders), and restore anything you changed for a shot afterwards. Save to `raw/shot-<name>.png`.
  - **An expired admin session:** reuse the Admin e2e suite's `.state/admin-auth.json`, and when it has expired, refresh it by running one read-only admin spec (`tests/appearance/themes.spec.ts`). Never type admin credentials yourself.
  - **When `.state/admin-auth.json` does not exist**, create it the same way. It lives at `<bagisto>/packages/Webkul/Admin/tests/e2e-pw/.state/admin-auth.json`, and the e2e suite's admin fixture writes it on its first login:
    1. `cd <bagisto>/packages/Webkul/Admin && npm install && npm run install:browsers`, if `node_modules` is missing.
    2. Make sure the suite reaches the running instance: it reads `APP_URL` from the project `.env`, falling back to `BASE_URL`, so it must be the same URL the screenshots use.
    3. `npx playwright test --config=tests/e2e-pw/playwright.config.ts tests/appearance/themes.spec.ts`
    4. Check that `tests/e2e-pw/.state/admin-auth.json` now exists, then load it with `browser.newContext({ storageState })` in the screenshot script and continue.
  - **Crop out what is local to this install**, such as an installed extension in the admin sidebar (B2B Suite, Marketplace), unless the post is about it.
- **Third-party consoles** (payment dashboards, etc.): the user takes these screenshots and hands them over; never open a headed browser and never enter credentials.
- Frame app shots with `frame_shots.py` (window chrome + shadow on a light backdrop): it reads `raw/` and writes `images/`. Blur any account email / PII / API-key region before framing.
- **Name files for what they show**, in kebab-case, starting with the slug: `bagisto-database-support-banner.png`, `extend-the-command-palette-help-desk-menu-pages.png`. Never upload `download.png` or `Screenshot-from-…`.

## Handing Over

**End every reply that hands the post over with these five details**, copied from the md, ready to paste. `validate.py` prints them:

```
Focus keyphrase: …
SEO title: …
Slug: …
Meta description: …
Code blocks explanation:
1. …
```

Give the HTML and md paths above them.

## Step 5: WordPress Draft

bagisto.com stores posts as **classic-editor HTML**, pasted in the editor's **Text** tab; `publish-flow.md` lists what the site expects.

1. Upload every file in `images/` and the light featured image to the Media Library, with alt text, and put each URL in the `src` of its `<img>` in `<slug>.html`.
2. Replace each `wp-image-ID` with the image's media ID once known.
3. **`python3 <skill>/validate.py` must pass before the HTML goes into WordPress, and again after any hand edit.**
4. Hand the file to the user, who loads it as a draft through the manual path in `publish-flow.md`. Playwright runs headless only, so the skill never drives wp-admin. **Draft only — the user clicks Publish.**
5. Once live: bring the HTML in line with the live post, and append the `registry.md` row with the keyphrase.

## What validate.py Checks

`validate.py [<slug>.html]` checks the article in the HTML against the md beside it, and exits 1 on any failure:

- **Text:** every paragraph and list item at most **160 characters**; passive voice in at most 10% of sentences; at least 300 prose words; keyphrase density 0.8–1.5%.
- **Links:** at least **3 internal** (bagisto.com, subdomains included) and **2 outbound**, every one with `target="_blank" rel="noopener"`.
- **Structure:** the bold keyphrase in the intro, the hero image right after it, 4–6 H2s (three to five words, no "Overview" or "Final Thought"), two H2s with the keyphrase, the last one `Go Ahead with Bagisto`, and the closing `Get started today:` paragraph with a link.
- **Code:** 3–5 `<pre class="lang:default decode:true">` blocks of 2–8 lines with no plumbing and no `<code>` inside, the keyphrase in one comment, no arrow glyphs; no inline `<code>` outside them.
- **Images:** every alt carries the keyphrase; every `src` is an uploaded URL, never a local path or a `data:` URI.
- **Hygiene:** `<p class="">` everywhere, no `<h1>`, no `<!--more-->`, no `wp-image-<ID>`, no attributes copied from other editors.
- **The md:** the post title, keyphrase length, slug, SEO title, meta description (120–140), featured alt, and one Code part entry per code block, byte-identical, each with an Explain Code line of at most 150 characters.

## Fixing a Published Post

When the user hands over a live post's HTML to bring up to the checks, change only what fails them and keep every other byte:

1. Keep their file as `published.html`, and write the fix to `<slug>.html` beside it, through exact string replacements that each must match once. Published HTML often holds non-breaking spaces, so let a space in the search text match `[  ]+`.
2. **Paragraphs over 160 characters**: split at a sentence break, fixing grammar only inside the sentences you touch. Links and bold stay where they were.
3. **Headings**: plain text in Title Case that names the section. A heading wrapped in `<strong>` or carrying Tailwind classes, like the live Agent Skills post's closing H2, drops out of the sidebar table of contents.
4. **Alt text**: open every image and describe what it shows, including real numbers such as a score. Slug-style alts count as missing, and a doubled word ("Bagisto Bagisto") from a keyphrase replace is a defect.
5. Drop editor markers such as `class="wk-highlight-error"`, `data-pm-slice`, `style="animation: …"`, and every `<!--more-->` tag. Remove a `<p>` that only wrapped one.
6. **Code blocks**: use `<pre class="lang:default decode:true">` with `&`, `<` and `>` escaped; replace any `→` with `-&gt;`, since readers copy this code.
7. **Passive voice over 10%**: rewrite each sentence `validate.py` lists in the active voice, keeping its meaning, links and bold.
8. Write `<slug>.md` with the live page's title and SEO fields and a Code part entry per code block, and say what you could not see, such as the saved focus keyphrase. `validate.py` must pass.

## Bundled Files (this skill's directory)

- `validate.py [<slug>.html]` — the publishing gate: the HTML article against the md beside it; prints the five handover details; exits 1 on any failure
- `blogmd.py` — the parsing and checks behind `validate.py`
- `post-template.html` — the house HTML: intro, image, H2, list, code block, inline code and the closing
- `shoot.cjs <page.html>[#dark] <out.png> [width] [height]` — screenshots an HTML page at 2x after its fonts load (default 1272×800)
- `banner-example.html` — the in-post hero banner recipe (1600×840, new palette per post)
- `featured-images.md` and `featured-image-example.html` — the featured image rules, layout menu and brand source, light and dark (`#dark`)
- `frame_shots.py [post-dir] [raw.png=framed.png ...]` — window-chrome framing + PII blur, `raw/` → `images/`; takes its shot map as arguments and refuses to run without one
- `cors_server.py [serve-dir] [port]` — local file server with the PNA header (default cwd, port 8765)
- `writing-style.md` — how a bagisto.com post reads, with before/after pairs
- `publish-flow.md` — what the site expects, and the manual draft path
- `registry.md` — every live post's slug, keyphrase and featured layout

## Red Flags

- A keyphrase already in `registry.md`, or a slug that is not the keyphrase
- An intro that defines instead of acting, or a keyphrase that is not bold in it
- "Overview" or "Final Thought" as a heading, a heading over five words, or a closing H2 other than `Go Ahead with Bagisto`
- No `Get started today:` line at the end
- The article written into the md, or a preview or details file generated beside the post
- The user's hand-edited HTML regenerated or overwritten instead of changed by exact replacement
- All links piled into the last two sections, fewer than three internal links, or no outbound link
- A URL / route / artisan command you did not verify against the code this session, or did not re-check after the text was reworded
- A paragraph or list item over 160 characters
- A code block over 8 lines, a function signature or class body in one, or more than five blocks
- A code block with no Code part explanation, or an Explain Code line missing or out of order
- Passive voice in more than 10% of sentences
- A code block that is not `<pre class="lang:default decode:true">`, an arrow glyph inside one, inline `<code>` outside a code block, a link without `target="_blank" rel="noopener"`, or a `<p>` without `class=""`
- A `<!--more-->` tag left in the post
- WordPress HTML pasted without a passing `validate.py` run on that exact file
- "Today we're releasing" or "Until now" about a feature that shipped in an earlier release
- A contraction, a slogan, hype words ("seamless", "robust", "leverage"), an exclamation mark, or a tagline as the closing line
- A missing hero banner, one in the previous banner's colours, or one whose mock does not show the post's feature; a missing featured image, or one that is not 2544×1600 in both light and dark
- A featured image in the same layout as either of the last two posts
- A handover reply that does not end with the five details from the md
- An uploaded image named `download.png`, `Screenshot-from-…` or anything else that does not say what it shows
- Secrets, real customer emails, or unmasked tokens / API keys visible in a screenshot
- The word PIM, CRM, Krayin or UnoPIM anywhere in the post, the banner or the alt text — this is a Bagisto blog
- Any part of the post published as a Claude artifact instead of handed over as a local file
- Publishing anything other than a **draft** — the user always clicks Publish
