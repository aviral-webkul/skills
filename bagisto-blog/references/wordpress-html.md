# WordPress HTML for bagisto.com

The format `md2wp.py` writes and `validate.py` checks, so the HTML handed over matches what the site stores. The user publishes on WordPress manually: this file describes the HTML, not the publishing.

Checked against the live Omnibus, S3 Storage and Command Palette posts on 13 Nov 2026, the user's revision of the Buy Now post's HTML on 17 Nov 2026, and the user's review of the image cache post's HTML on 18 Nov 2026, which `md2wp.py` now reproduces apart from the attributes WordPress adds to an inserted image.

- **Classic-editor HTML.** Post content carries no block markup: bare paragraphs separated by blank lines, `<h2>`/`<h3>`, `<ul>`/`<ol>`, `<table>`.
- **Inline code is bold and italic**: `<em><strong>config/imagecache.php</strong></em>`, never `<code>` and never backticks. That holds in paragraphs, list items and table cells; a heading keeps it as plain text. Bold alone stays for the interface's own labels, such as **Save Configuration**.
- **No `<!--more-->` tags.** The classic editor shows each one as an empty "More" image.
- **Yoast readability**: at most 10% of sentences in the passive voice. `validate.py` checks it.
- **No H1 in the content.** The theme prints the title, and builds a sidebar table of contents from the H2s and H3s. A heading whose text is wrapped in `<strong>` is left out of it, so headings stay plain text.
- **Spacing as the editor shows it**: bare paragraphs, no `<p>`, separated by a blank line. A heading, image, code block, table or list sits on its own line with a single line break around it.
- **Code blocks** are `<pre class="lang:php decode:true">`, rendered by the Crayon/Urvanov highlighter. The `lang:` class follows the code fence: `php` → `lang:php`, `bash` → `lang:sh`, `text` and anything unmapped → `lang:default`. Escape `&`, `<` and `>` inside them. Every line is at most 60 characters, wrapped in the md before the HTML is written. The user confirmed this format renders correctly on 18 Nov 2026.
- **No Explain Code box in the content.** The site's `wkcb` plugin holds each block's explanation and matches them **by position**, printing them as a `wkcb-explanation-data` JSON on the page. The user enters them there from the details file, so the HTML ends each code block at its `</pre>`.
- **Images are centred, with no caption**: `<figure><img class="aligncenter" src="<media URL>" alt="…" /></figure>`. No `<figcaption>` and no `[caption]` shortcode; the alt text carries the description. They point at Media Library URLs with descriptive kebab-case file names, mostly `.webp`. Never a `data:` URI. `md2wp.py` writes `{{IMG:<file>}}` for an image until `media-urls.json` holds its URL.
- **Tables** sit inside `<div class="tw">`, which lets a wide table scroll on a phone.
- **Featured image**: the light 2544×1600 variant. The blog listing shows it as a 768×483 card, and Yoast serves it as og:image. It is also the first image in the content, right after the opening: one upload, one alt, used in both places.
- **Versions carry a `v`**: Bagisto v2.5.1, since v2.5.1, the Bagisto v2.5 release.
- **SEO fields**: Yoast SEO holds the focus keyphrase, SEO title and meta description, the fields the details file lists.
- **Internal links**: at least two, to distinct pages on `bagisto.com` itself; subdomains do not count.
- **Category** `bagisto`. Reuse existing tags (bagisto, Laravel, bagisto ecommerce platform, Open Source, open source ecommerce platform) before proposing new ones.
- **URLs that exist**: `https://bagisto.com/en/extensions/`, `https://demo.bagisto.com/`, `https://devdocs.bagisto.com/`, `https://docs.bagisto.com/`, `https://forums.bagisto.com/`, `https://github.com/bagisto/bagisto`. Verify any deep link resolves (200) before using it.
