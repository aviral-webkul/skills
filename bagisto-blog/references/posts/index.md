# Reference Posts

Real bagisto.com posts, kept inside the skill so every session has them. Read the ones Step 0 of SKILL.md names before drafting: they show what the site actually publishes, including the mistakes the checks now catch.

## What a Folder Holds

```
posts/<live-slug>/
├── live.md               the live page as markdown: metadata, publishing stats, links, Explain Code entries, body
├── featured-card.*       the 768px card the blog listing shows for the post
└── source/               only for posts this pipeline produced
    ├── <blog-title>-bagisto.md           the source md, with its header: link plan, image plan, code explanations
    ├── <blog-title>-bagisto-details.md   the five handover details
    └── raw/*.html                        the HTML the banner, diagrams and featured image were shot from
```

Screenshots and framed PNGs are not kept; the HTML in `raw/` rebuilds every designed image. `live.md` was captured on 17 Nov 2026 with `scripts/capture_post.py`.

## Live Posts (Newest First)

| Post | Author | Shape | Read it for | What it gets wrong |
|---|---|---|---|---|
| [how-we-protect-generative-ai-from-prompt-injection](how-we-protect-generative-ai-from-prompt-injection/) (16 Nov 2026) | Devansh Bawari | Deep-dive | The cleanest pass of the checks: no paragraph over 150, four internal pages, one-sentence code explanations. A bold dek, then a question as the opener. FAQ as bold questions. | Its three images went live as `data:` URIs. The dark featured variant went live instead of the light one. |
| [announcing-eu-omnibus-compliance-in-bagisto](announcing-eu-omnibus-compliance-in-bagisto/) (13 Nov 2026) | Devansh Bawari | Feature announcement | The Medusa pattern end to end: release peg, quoted law text, command table, checklist. `source/` holds the draft that [writing-style.md](../writing-style.md) was drawn from. | One 158-character paragraph, three `data:` images, a `<strong>` heading that drops out of the table of contents, and an old `download.png` as og:image. |
| [s3-storage-in-bagisto](s3-storage-in-bagisto/) (11 Nov 2026) | Aviral Upadhyay | Tutorial | Real commands with bold "Step N" paragraphs, a local-to-production arc, a production checklist, a FAQ accordion. | Four paragraphs over 150. Explain Code entries of three to five sentences. One upload named `Screenshot-from-…png`. |
| [ai-powered-product-search-visual-product-discovery](ai-powered-product-search-visual-product-discovery/) (6 Nov 2026) | Kartikey Dubey | Comparison | An evolution opener, two engines compared, one real search with its actual keywords, benefits split by buyer and merchant. | A 159-character dek. Uploads named `Screenshot-from-…` and `screenshot_…`. A generic closing heading, "Go Ahead with Bagisto". |
| [bagisto-command-palette-find-anything-faster-with-ctrl-k](bagisto-command-palette-find-anything-faster-with-ctrl-k/) (3 Nov 2026) | Aviral Upadhyay | Feature tour | One screenshot per H3, a keyboard table, a section on roles and permissions, a developer pointer at the end. | Its first link, `/bagisto-2-5-0-release-note/`, is a 404. Two sentences are cut in half across paragraphs. A contraction in a heading, and "Consequently", "Therefore", "Additionally" as glue. |
| [build-deployment-ready-features-with-bagisto-agent-skills](build-deployment-ready-features-with-bagisto-agent-skills/) (30 Oct 2026) | Kartikey Dubey | Problem-led | Before-and-after code that makes the problem concrete in two lines, then install and verification commands. | A 158-character dek and more long paragraphs. A `<strong>` heading. `→` instead of `->` in the PHP. "22 locales", where 2.5 has 23. "Bagisto Bagisto" in an alt text. |

Three of these posts close with the same **Works with Bagisto extensions** list: eight links to extension pages in one block. It counts toward the two internal pages, but it breaks the one-link-per-section spread, so it is not a way to meet that rule.

## Source-Only Posts

| Post | Status | Read it for |
|---|---|---|
| [buy-now-checks-out-on-its-own-cart](buy-now-checks-out-on-its-own-cart/) | Drafted 16 Nov 2026; the slug returned 404 on 17 Nov, so it is not live | A deep-dive told as an engineering story with a mini-story opener, five code blocks and a before-and-after featured image. Its header shows a full link plan and code-verification notes. |
| [how-to-optimize-core-web-vitals-for-bagisto](how-to-optimize-core-web-vitals-for-bagisto/) | Live as post 11503, fixed by hand on 13 Nov 2026 | The **Fixing a Published Post** flow: `published.html` as handed over, and `web-vital-score-bagisto-wordpress.html` with only the failing parts changed. |

## A Note on the Prompt-Injection Copies

That post's example review carries an instruction aimed at a model. In this folder's copies, the instruction is replaced with `[passage omitted]` in `live.md`, the source md and `raw/featured.html` and `raw/diagram.html`. The live post and the original files outside the skill are unchanged.

## Adding a Post Once It Is Live

1. `python3 <skill>/scripts/capture_post.py <live-url>` writes `posts/<live-slug>/live.md` and the listing card.
2. Read `live.md` through, and remove anything written to an AI model rather than to a reader.
3. Copy the post's md, its details file and `raw/*.html` from `artifacts/blogs/<blog-title>/` into `posts/<live-slug>/source/`. Leave the PNGs behind.
4. Add its row to the table above and to [registry.md](../registry.md).
