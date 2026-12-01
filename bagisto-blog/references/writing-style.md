# Writing Style for bagisto.com

How a bagisto.com post reads. These rules come from the user's edit of the EU Omnibus post on 13 Nov 2026, which reworded nearly every paragraph of the draft before it went live. Read this before drafting, and again before handing the post over.

The draft and the live text of that post sit side by side in `posts/announcing-eu-omnibus-compliance-in-bagisto/`. The other folders under `posts/` show the same rules on other shapes; [posts/index.md](posts/index.md) lists them.

## Voice

- **Feature posts follow the Medusa pattern:** a bold dek under the title, an opening that says what changed and since which release, descriptive headings, real commands and code, and a short get-started list.
- **Explain plainly, one idea per sentence.** Split a sentence joined by ", and" or ", so" into two.
- **Active voice: name who does what.** "Bagisto stores only changed prices", not "only changed prices are stored". Yoast's readability check fails a post where more than 10% of sentences are passive, and so does `validate.py`.
- **Name the subject.** Start with "Bagisto", "Stores", "Shoppers" or "Your provider", not "It" or "That" pointing back.
- **No contractions:** "does not", "is not", "there is".
- **No slogans, punchlines or rhetorical set-pieces.** Say what the feature does, not a line built to sound clever.
- **No colon or dash reveals mid-sentence.** Use a full stop, or "where".
- **Plain verbs over casual phrasal ones:** enable, not "switch on" or "turn on"; configure, not "tune"; manually, not "by hand"; use, not "take in".
- **Use the interface's exact names, in bold:** **Omnibus Price Disclosure**, **Enable Omnibus Disclosure**, **Save Configuration**.
- **Keep one word for what the feature shows.** "The disclosure" throughout, not "the line" in one paragraph and "the label" in the next.
- **Speak to the reader's store:** "What the Omnibus Directive Means for Your Store", "Check local requirements with your legal advisor".
- **American spelling and the serial comma:** "behavior"; "MySQL, MariaDB, and PostgreSQL".
- **Every Bagisto version carries a `v`:** "Bagisto v2.5.1", "since v2.5.1", "before v2.5.1", "the Bagisto v2.5 release", in headings, table headers, link text and alt text too. Other products keep their own form: PHP 8.4, MySQL 8.0. `validate.py` fails a bare Bagisto version; a version inside code, such as `bagisto/bagisto:2.5.1`, stays as the code needs it.
- **Identifiers, paths, commands and config keys go in backticks in the md:** `config/imagecache.php`, `image_url()`, `php artisan config:cache`. `md2wp.py` renders them bold and italic, `<em><strong>`, which is how the user marks inline code on the site; never `<code>`.

## A Feature That Has Already Shipped

Describe it as it is now and anchor it to its release: "With the Bagisto v2.5 release in October 2026, EU Omnibus price disclosure is now built into Bagisto." Never "Today, we're releasing" or "Until now" for something that went out in an earlier release.

## Paragraphs

- **Every paragraph and list item is at most 150 characters, spaces included.** `validate.py` fails the post on any that run over, and `md2wp.py` will not export it.
- **Write to the budget, do not trim to it.** 150 characters is about 22 words: one sentence of up to 20 words, or two short ones. A third sentence always means a new paragraph.
- **What counts:** the text a reader sees. Link text counts and the URL does not; `**` and backticks do not. Headings, table cells and code blocks are not limited, but keep cells short.
- **Where paragraphs run long:**
  - a sentence carrying a long identifier such as `DefaultOmnibusPriceProvider`, which costs 27 characters by itself; give it a sentence of its own;
  - a claim followed by its qualifier ("…, especially for…"); move the qualifier into the next paragraph;
  - two instructions in one paragraph; one instruction each;
  - a list item with a second sentence; keep items to the bold term and one clause.
- **When one runs over, split it at a sentence break into two paragraphs.** Do not drop a fact, and do not join sentences with a semicolon to dodge the count. The Omnibus post's 154-character paragraph became "Your provider must implement the `OmnibusPriceProvider` contract." and "Extend `DefaultOmnibusPriceProvider` and override only the behavior your product type needs."
- **The dek counts too:** its two sentences together stay within 150. The Omnibus dek is 140.
- **One paragraph per line in the md**, never hard-wrapped.
- **Lead each section with the outcome for the reader, then the detail:** "When a product is discounted, shoppers see its lowest price from the previous 30 days below the current price." comes before the exact wording of the message.

## Internal Links

- **Every post links to at least two different pages on `bagisto.com` itself.** `validate.py` counts distinct pages, so the same page linked twice counts once.
- **Subdomains do not count:** `docs.`, `devdocs.`, `demo.` and `forums.bagisto.com` are still worth linking, but as extra links.
- **Pages to draw from** (all return 200):
  - `https://bagisto.com/en/` — on the word "Bagisto" in the opening;
  - the release note of the release the feature shipped in, such as `https://bagisto.com/en/bagisto-v2-5-0-release-note/`, on "the Bagisto v2.5 release";
  - `https://bagisto.com/en/extensions/` — where an extension extends the feature;
  - a related post, found through `https://bagisto.com/en/blog/` or the site search `https://bagisto.com/en/?s=<term>`.
- **Place them in different sections.** The opening takes one: the homepage or the release note. The second goes in the body section where it adds context, so the links stay one per section and spread top to bottom.
- **The anchor is part of the sentence and says where it goes:** "the [Bagisto v2.5 release](…)", never "click here" or a bare URL.
- **Check each one returns 200 before it goes in.** A guessed slug is a broken link on a public page.

## Code Blocks

- **Every code line is at most 60 characters**, so the site's code box never scrolls sideways. `validate.py` fails a longer one. The user kept lines of 55 characters and wrapped every line of 70 or more.
- **Wrap a chained call onto its own line, four spaces deeper**, the way the user rewrote the Stripe routes in the Buy Now post:

  ```php
  Route::get('redirect', 'redirect')
      ->name('stripe.standard.redirect');
  ```

- **Break a long expression at an operator**, with the operator leading the next line: `$url = image_url($path, 'product_card')` then `    ?? Storage::url($path);`.
- **Shorten what the reader does not need**: a long URL or file name in a command can carry `…` for its middle, and a log line can wrap at a word break.
- **Tag the fence with its language** (`php`, `bash`, `text`). `md2wp.py` turns it into the highlighter's class: `lang:php`, `lang:sh`, `lang:default`.

## Code Explanations

- **Every code block gets one sentence** for the site's **Explain Code** plugin, which shows it under the block. The user enters it there from the details file; it never goes in the post's HTML.
- **Say what the code does or what the reader does with it**, in plain words: "Add Laravel's scheduler to your server cron so Bagisto can run the Omnibus price tracking jobs automatically."
- **At most 150 characters, one sentence.** Do not repeat the code; say why it is there.
- **List them in the md header in block order.** The plugin matches them by position, so a missing one shifts every one after it.
- **Keep the body free of line-by-line walkthroughs.** The Explain Code plugin carries the one line; the paragraphs around the block carry the argument.

## Headings

- **Title Case, descriptive, naming the subject:** "How Bagisto Tracks the 30-Day Price", not "How it works"; "Configure the Price History Window", not "Tune the window".
- **Each heading has to make sense on its own.** The theme builds the post's sidebar table of contents from the H2s and H3s.
- **The focus keyphrase goes in 30% to 75% of the H2 and H3 subheadings**, Yoast's range. More reads as over-optimised: the Buy Now post had it in 8 of 10 and Yoast flagged it, so four headings lost it, such as "How Checkout Finds the Buy Now Cart", which became "How Checkout Finds the Separate Cart".

## Keyphrase

- **Use the focus keyphrase in 0.5% to 3% of the words.** Yoast counts every word of the post, code blocks included, and splits `buy_now` and `cart.buy_now` into "buy now", so identifiers count too. `validate.py` reports the count and Yoast's maximum.
- **Give anything the post names often a name of its own.** "The Buy Now cart", written dozens of times, took the Buy Now post to 53 uses against Yoast's maximum of 39. Renamed "the separate cart", which also matched the title, it came to 23.
- **Keep the keyphrase where it carries meaning**: the title, the first paragraph, the meta description, the featured alt, and the interface's own labels such as the **Buy Now** button. Elsewhere, refer to the thing as "the purchase", "the click" or "the button".

## Opening and Close

- **The dek is two full sentences in bold:** the requirement or problem first, then what Bagisto does. No fragments.
- **The first paragraph carries the keyphrase, and the hero image follows the opening.** The hero is the light featured image with the featured alt, never a separate banner.
- **Link "Bagisto" to `https://bagisto.com` once in the opening.**
- **Close on one full sentence that restates the benefit, never a tagline.**

## Before and After

From the Omnibus post: the draft, then what went live.

| Draft | Published |
|---|---|
| The lowest price of the last 30 days, shown on every discounted product. Built into Bagisto 2.5, free and open source. | The EU Omnibus Directive requires stores to show the lowest price from 30 days before a discount. Bagisto 2.5 adds this feature to the core. |
| It records your prices and shows the 30-day low on the product page, for each sales channel. There's nothing extra to install. | Bagisto tracks price changes and shows the 30-day lowest price on product pages for each sales channel. No extra installation is required. |
| Raise a price for a week, cut it back, call it a sale: the 30-day low gives it away. That is the point of the rule. | The rule prevents stores from raising a price before calling it a discount. The 30-day lowest price makes the actual reduction clear. |
| It appears only on a discounted product with a recorded price behind it. No history means no line, never a number the store can't back. | Bagisto shows the disclosure only when price history is available. Without a recorded price, the message is not displayed. |
| Omnibus is off by default. Turn it on for each channel that sells to EU consumers: | Omnibus Price Disclosure is disabled by default. Enable it for each channel that sells to EU consumers: |
| Run the first snapshot by hand after switching Omnibus on, so every product gets a starting point straight away: | After enabling Omnibus, run the snapshot command once to create the initial price history: |
| Honest discounts, without a spreadsheet. | With Omnibus built into Bagisto, you can manage compliant price disclosures without maintaining a separate price history manually. |

## After Any Rewrite

Check every command, config key and identifier against the code again before the post is handed over. Rewording the Omnibus post turned `omnibus:snapshot-prices` into `omnibus:snapshot-price` and `php artisan schedule:list` into `php artisan schedule`, and both went live.
