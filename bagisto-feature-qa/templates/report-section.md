<!--
  Report skeleton for bagisto-feature-qa.

  If bug-report.md already exists, append this whole block below a `---` `---` separator and
  keep every existing issue untouched. Prefix your issue numbers (CO-, TAX-, ATTR-, …) so they
  cannot collide with what is already in the file.

  Replace <PLACEHOLDERS>. Delete nothing else — each heading is required.
-->

# Bagisto <SECTION NAME> — Bug Report

Audit of **<SECTION NAME>** across <the areas you covered: admin create/edit, server-side
validation, storefront rendering, add-to-cart, …>. <N> defects confirmed.

Every issue below was reproduced end-to-end against a running install (<how: admin UI driven with
Playwright, storefront as a guest, data verified in MySQL>). Nothing is reported from code reading
alone. Command output and SQL results quoted below are verbatim.

**Environment (applies to every issue):**

| | |
|---|---|
| Bagisto | <core()->version()> |
| Branch / commit | `<branch>` @ `<sha>` |
| PHP | <php -v> |
| Laravel | <artisan --version> |
| Database | <engine + version> |
| Browser | <Chromium build / Playwright version> |
| Locales enabled | <codes> |

**Test fixtures left in the database** (safe to delete): <ids / SKUs / record names, and which one
the repro steps reference>.

**Summary**

| # | Title | Area | Severity |
|---|---|---|---|
| <PFX>-1 | <one-line title> | `Webkul\<Package>` | Critical |
| <PFX>-2 | … | … | High |

**What was tested and found working** (no defect): <list the ground you covered that passed —
this tells the reader how wide the sweep was and stops it being re-tested>. If you ran a
before/after data diff, state the result here as a verified fact.

---

## Issue <PFX>-1 — <specific, falsifiable title that names the symptom>

### Area / Module

`<path/to/the/file/that/owns/the/behaviour>` → `<the class it hands off to>`

### Preconditions

- <the exact state needed, naming the fixture record and its id>
- <whether the client must be bypassed, and how>

### Steps to Reproduce

1. <numbered, literal UI steps or the exact request>
2. …

### Expected Result

<what a correct implementation does — one or two sentences>

### Actual Result

<what happens, then the evidence>

```
<verbatim output: hidden-field dump, HTTP status + body, exception + file:line, SQL rows>
```

<Explain the mechanism in one short paragraph, quoting the offending code if it is a few lines.>

<If the write is partially applied, or there is a knock-on effect on a later save, say so here —
that is often worse than the error itself.>

### Severity

**<Critical | High | Medium | Low>** — <one clause saying why it earns that level>

### Relevant file / component

- `<file>:<line>` — <what is wrong there>
- `<file>:<line>` — <contributing factor>

### Screenshot / error details

`screenshots/<section-slug>/<pfx>-1-<what-it-shows>.png` — <one line describing what to look at>

---
