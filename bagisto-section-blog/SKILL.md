---
name: bagisto-section-blog
description: Write a section-structured, step-by-step Bagisto how-to / setup blog in WordPress Gutenberg HTML, modelled on an existing reference blog (e.g. the Command Palette blog). Studies the reference's markup, reads the Bagisto code and config to verify every command and setting, actually runs the commands where possible, writes the post under a user-given list of H2 headings with H3 subheadings, enforces the 155-word paragraph limit with inline-split paragraphs, leaves image placeholders with ALT text, and finishes with the SEO title, meta description and focus keyphrase. Use when asked to create a new blog from a reference blog, with a fixed list of main headings, for a Bagisto feature, integration or setup guide (e.g. S3 storage, a payment gateway, search, a developer tool).
---

Bagisto Section Blog

Purpose
- Produce one ready-to-paste WordPress blog (Gutenberg HTML) for a Bagisto feature, built on a reference blog's markup and a user-supplied list of main headings.
- Keep every command, config key and env variable traceable to the code or to a real run. Never invent any.
- Deliver the blog file plus SEO title, meta description and focus keyphrase.

Inputs to collect (ask only for what is missing)
- Blog title.
- Reference blog file (HTML) to copy structure and style from.
- Ordered list of main headings (H2). If none is given, propose one and confirm.
- Main focus (e.g. "set up locally, then move to production") and the audience level.
- Whether screenshots are wanted now. Default: no, leave placeholders only.

Workflow

1. Study the reference blog
- Read it fully. Note: intro paragraphs, summary bullet list, hero image slot, heading wrapper, paragraph style, code block style, image block style, closing section.
- Do not modify the reference file. Check with git status that it is untouched at the end.
- If the reference was edited in the IDE and its markup looks broken (stray tags, headings outside wrappers), copy the intended pattern, not the broken state.

2. Verify the feature in the code (source of truth)
- Find the feature in config/, .env.example, composer.json, packages/Webkul/*/src (Config/system.php, Providers, Enums, Controllers) and git log for the feature commits.
- Record: exact env variable names and defaults, the disk/driver/class involved, admin menu path (from system.php and the lang file, e.g. Configure > File Management), field labels, and precedence rules (admin setting vs .env).
- Read the lang file for the exact labels shown in the admin; quote those labels in the blog.
- State only what the code shows. Where something is only inferred, soften the wording or leave it out.
- Look for what the feature actually touches (uploads, caches, readers) and for gotchas (existing data not migrated, cache clearing, path style, public access).

3. Verify external tools by running them
- Prefer running commands over trusting memory: Docker, docker compose, the CLI of the third-party tool, artisan tinker.
- Use a scratch directory for data, non-default ports if defaults may be taken, and remove containers and files afterwards.
- No sudo? Find an equivalent that works without it (for example running a container as the current user) and test that.
- If official docs cannot be fetched, say so and rely on the project README plus your own test run. Do not copy untested details.
- Test the end-to-end path, not just the pieces (write a file through the framework, read it back, request its public URL, repeat after the access change).
- Remember a bash quirk: UID is read-only, so use custom variable names such as RUSTFS_UID in compose examples.

4. Write the blog
- One generator script in the scratchpad (not in the project) with helpers: para(), head(level, text), ul(), ol(), code(), img(alt). It writes the final HTML and fails loudly on a paragraph over 155 words.
- Output file: <feature>-blog.html in the project root, unless the user names another path.
- Markup rules (copied from the reference):
  - Paragraphs: a wp:paragraph block holding one or more p tags with style="display: inline;". Split any paragraph that would pass 155 words into several inline p tags in the same block so it reads as one paragraph. Count words per block, not just per p tag.
  - Headings: each H2 and H3 sits inside wp:wk-block/index-panel > div.wk-index-wrap > div.block-wrap > wp:heading. Every heading, H2 and H3, carries class "wp-block-heading index-title" so the table of contents nests them. H3 blocks add {"level":3}.
  - Lists: wp:list with one wp:list-item per li. Use ol for checklists and ordered steps.
  - Code: wp:code with pre.wp-block-code > code, HTML-escaped. Use backslash line continuations for shell commands.
  - Inline code: code tags for env keys, paths, commands, ports. Strong for admin labels and menu paths.
  - Images: no real images unless asked. Insert the comment <!-- IMAGE PLACEHOLDER: ALT="meaningful description" --> wherever a screenshot belongs (hero, console, config screen, results, final state).
- No blank spacer paragraphs (nbsp) between lines. Block spacing comes from Gutenberg.
- Structure:
  - Intro: 2 short paragraphs with the focus keyphrase in the first sentence, then a bullet list of what the reader will do, then the hero image placeholder.
  - Then exactly the user's H2 headings, in the given order, none added, none dropped.
  - H3s under each H2 for sub-steps (prerequisites, install, configure, verify, troubleshoot, security, checklist).
  - Final H2 ends with a short checklist and a closing line that echoes the title.
- Style:
  - Beginner friendly, active voice, short sentences, plain words.
  - Transition words (First, Next, Therefore, As a result) in about a third of sentences.
  - Explain every setting in one line: what it is and why it has that value.
  - Include a troubleshooting H3 in the testing section and a migration step for existing data when relevant.
  - Production section covers least-privilege permissions, how files are served, credential handling and a final test.
  - No unverified links. No claims about licences, benchmarks or UI steps you did not see.

5. Final checks (run them, do not assume)
- Count the H2 headings and print them; compare with the requested list and order.
- Print the longest paragraph word count; it must be 155 or less.
- Count image placeholders.
- Confirm the reference blog is untouched (git status shows no change by you).
- Confirm no leftover containers, temp files or processes from verification.
- Do not run pint, pest or build steps for a pure HTML blog.

6. SEO deliverables (give them in chat after the file is written)
- Focus keyphrase: the feature phrase that already appears in the first sentence, in bold, and in an H2 (for example "S3 storage in Bagisto").
- SEO title: 60 characters or less, keyphrase first. Check the length with the shell. If the user's title is longer, say so and keep it as the H1.
- Meta description: 120 to 155 characters, contains the keyphrase, states the outcome. Check the length with the shell.
- Format the three items as a short bullet list with character counts.

7. Final reply
- Name the output file and say the headings, placeholders and longest paragraph counts.
- List exactly what was verified (code reads, commands run) and what was not (screenshots, WordPress rendering, third-party docs that could not be fetched, cloud-side steps).
- Say where the workaround is for anything that deviates from the official docs.
- Keep it short.

Gotchas learned
- A reference blog saved back from the editor can have broken wrappers. Rebuild from the intended pattern.
- Inline-display paragraphs run together with no gap. Keep each block to one idea.
- Admin-saved settings can override .env, but only for fields that are filled in. Say so.
- Existing data does not migrate on its own when a storage driver changes. Include a copy/sync step.
- Public access needs an explicit policy on self-hosted tools. On AWS, prefer a private bucket behind a CDN, or a deliberate public-read policy.
- Check the port is free before running a verification container, and remove it afterwards.
