# Writing Style for bagisto.com

How a bagisto.com post reads. These rules come from the user's edit of the EU Omnibus post on 13 Nov 2026, which reworded nearly every paragraph of the draft before it went live. Read this before drafting, and again before handing the post over.

## Voice

- **Write for the reader, not for our team.** Bagisto and its add-ons are open source; any developer or merchant can use what the post describes. Avoid "our team needed…" and "client work must…".
- **Feature the idea and its uses, do not sell Bagisto.** The reader should finish knowing what the feature does, what they can build with it, and how to start.
- **The busy-developer test:** would a developer keep reading after the first line?
- **Speak to the reader as "you".** "From then on you describe the outcome…"
- **Pair a long sentence with a short one that lands the point.** "That passes on MySQL and quietly misses matches on PostgreSQL. Each guess is a bug that someone finds later."
- **Turn the problem into questions the reader recognises**, as a numbered list: "Which events are triggered? Where does the configuration live?"
- **Use real numbers instead of adjectives:** 21 skills, 22 locales, three databases.
- **Ask a question to change pace:** "Need only one job done? Install a single skill."
- **No hype:** no exclamation marks, no "in today's fast-paced world", no "seamless", "robust" or "leverage".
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

## A Feature That Has Already Shipped

Describe it as it is now and anchor it to its release: "With the Bagisto 2.5 release in October 2026, EU Omnibus price disclosure is now built into Bagisto." Never "Today, we're releasing" or "Until now" for something that went out in an earlier release.

## Paragraphs

- **Every paragraph and list item is at most 160 characters, spaces included.** `validate.py` fails the post on any that run over.
- **Write to the budget, do not trim to it.** 160 characters is about 24 words: one sentence of up to 22 words, or two short ones. A third sentence always means a new paragraph.
- **What counts:** the text a reader sees. Link text counts and the URL does not; tags do not. Headings, table cells and code blocks are not limited, but keep cells short.
- **Where paragraphs run long:**
  - a sentence carrying a long identifier such as `DefaultOmnibusPriceProvider`, which costs 27 characters by itself; give it a sentence of its own;
  - a claim followed by its qualifier ("…, especially for…"); move the qualifier into the next paragraph;
  - two instructions in one paragraph; one instruction each;
  - a list item with a second sentence; keep items to the bold term and one clause.
- **When one runs over, split it at a sentence break into two paragraphs.** Do not drop a fact, and do not join sentences with a semicolon to dodge the count.
- **One paragraph per line in the md**, never hard-wrapped.
- **Lead each section with the outcome for the reader, then the detail.**

## Links

- **At least three internal links** to distinct pages on `bagisto.com`; `devdocs.`, `docs.` and `forums.bagisto.com` count. `validate.py` counts distinct pages, so the same page linked twice counts once.
- **The three to aim for:** the homepage on the word "Bagisto" in the intro or first section; the relevant product page or release note, such as `https://bagisto.com/en/bagisto-v2-5-0-release-note/`; and **one previous Bagisto post**, found through `https://bagisto.com/en/blog/` or the site search `https://bagisto.com/en/?s=<term>`. Linking a previous post builds a series.
- **At least two outbound links** to authoritative docs: `php.net`, `laravel.com`, the PostgreSQL or MySQL manual, RFCs, vendor docs, GitHub. They must be load-bearing, not decoration.
- **One link per section**, spread top to bottom.
- **The anchor is part of the sentence and says where it goes:** "the [Bagisto 2.5 release](…)", never "click here" or a bare URL.
- **Every link opens in a new tab:** write `target="_blank" rel="noopener"` on each one.
- **Check each one returns 200 before it goes in.** A guessed slug is a broken link on a public page.

## Code Explanations

- **Every code block gets one sentence** for the site's **Explain Code** button, which shows it under the block.
- **Say what the code does or what the reader does with it**, in plain words: "Add Laravel's scheduler to your server cron so Bagisto can run the Omnibus price tracking jobs automatically."
- **At most 150 characters, one sentence.** Do not repeat the code; say why it is there.
- **Write each one as the `**Explain Code:**` line of its Code part entry in the md, in block order.** The plugin matches them by position, so a missing one shifts every one after it.
- **Keep the body free of line-by-line walkthroughs.** The explanation box carries the one line; the paragraphs around the block carry the argument.
- **Inline code is never `<code>`:** write it as `<em><strong><small>db_grammar()</small></strong></em>`.
- **The longer Code part explanations** sit at the end of the md, one entry per code block (`<pre>`) only, for reviewers. SKILL.md Step 3 has the format.

## Headings

- **H2s in Title Case, three to five words, written as a promise or a reason:** "Meet Bagisto Agent Skills", "Why AI Needs Bagisto Context", "What Bagisto Agent Skills Unlock", "Build Better with Bagisto", "Go Ahead with Bagisto".
- **Never the generic labels** "Overview" or "Final Thought".
- **Each heading has to make sense on its own.** The theme builds the post's sidebar table of contents from the H2s and H3s.
- **The focus keyphrase goes in at least two H2s.**
- **H3s** name one use case or mechanism each, also in Title Case.

## Opening and Close

- **The intro opens with an action, not a definition**, in one or two sentences: "Add **Bagisto Agent Skills** to your Bagisto project and let AI build **structured**, **deployment-ready** features…"
- **Bold the keyphrase and two to four benefit words, no more.** The hero banner follows the intro.
- **Close with `Go Ahead with Bagisto`:** one or two paragraphs that restate the keyphrase and the benefit, never a tagline.
- **End on `**Get started today:** Follow the [<guide>](<devdocs or user guide URL>).`**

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

Check every command, config key and identifier against the code again before the post goes to WordPress. Rewording the Omnibus post turned `omnibus:snapshot-prices` into `omnibus:snapshot-price` and `php artisan schedule:list` into `php artisan schedule`, and both went live.
