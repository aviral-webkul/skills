# Bagisto Agent Skills: Build Deployment-Ready Features

Captured from https://bagisto.com/en/build-deployment-ready-features-with-bagisto-agent-skills/ on 2026-11-17 by `scripts/capture_post.py`.

## Metadata

- **Published:** 2026-10-30 (modified 2026-11-06)
- **Author:** Kartikey Dubey
- **Post title (H1):** Bagisto Agent Skills: Build Deployment-Ready Features
- **SEO title:** Bagisto Agent Skills: Build Deployment-Ready Features
- **Meta description (138 characters):** Bagisto Agent Skills teach Claude Code, Copilot, Cursor and Codex to build Bagisto payment gateways, themes, APIs and tests the right way.
- **Tags:** none shown
- **Schema keywords:** none
- **Length:** 4 minutes reading time
- **og:image:** https://bagisto.com/wp-content/uploads/2026/10/built-in-agent-skills-cover-1.png

## Publishing Stats

- **Headings:** 5 H2, 0 H3
- **Paragraphs and list items:** 38, of which 4 run over 150 characters
- **Links:** 9 distinct bagisto.com pages, 3 subdomain or GitHub, 2 outbound
- **Images:** 2
- **Code blocks:** 5; Explain Code entries: 5

### Explain Code Entries

1. This is the query any assistant writes first, and on MySQL it is correct: MySQL's default collation compares text without regard to case, so `like` already behaves as a case-insensitive search. Bagisto supports MySQL, MariaDB and PostgreSQL equally. On PostgreSQL `LIKE` is case-sensitive, so a search for "shirt" misses "Shirt". Nothing fails and no test turns red on a MySQL machine, which is why this kind of bug reaches a live store.
2. `npx` fetches the `skills` installer on demand, so there is nothing to install globally. `--all` adds every skill to every assistant the installer detects in the project. Running it inside the project, rather than with `--global`, matters: the skills are recorded in that project's `skills-lock.json`, so a 2.4 checkout and a 2.5 checkout on the same machine can hold different sets, and a teammate can restore exactly the same set.
3. Compare this with explanation 1: same column, same pattern, one argument different. `db_grammar()` returns the grammar of the active database, and `caseInsensitiveLike()` gives `LIKE` on MySQL and `ILIKE` on PostgreSQL. The `bagisto-coding-standards` skill names this helper as the rule for case-insensitive search, so an assistant that loaded the skill writes the portable form first time.
4. The commands the `bagisto-change-verification` skill runs before a change is called done. Pint fixes code style in the changed files, Pest runs the test suites in parallel, and the translation check confirms that every key exists in all 22 locales. These are the same checks CI runs on every push, so a change that clears them locally does not come back from CI. The skill also runs the Playwright end-to-end suites when a change touches behaviour or UI; they need a running store, so they are not in this short block.
5. The first line installs a single skill instead of all 21 — useful when a project only ever needs, for example, a payment gateway. The second line loads a skill for one session without installing it, so a developer can try the DataGrid skill before adding anything to the project. Both take the skill's folder name, the same name the assistant sees in each skill's description.

### Links in Order

- https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview
- https://devdocs.bagisto.com/
- https://agents.md/
- https://github.com/bagisto/agent-skills
- https://bagisto.com/en/laravel-multi-vendor-marketplace/
- https://bagisto.com/en/laravel-multi-tenant-saas/
- https://bagisto.com/en/headless-ecommerce/
- https://bagisto.com/en/b2b-commerce-platform/
- https://bagisto.com/en/laravel-b2b-marketplace/
- https://bagisto.com/en/open-source-ecommerce-mobile-app/
- https://bagisto.com/en/bagisto-themes/
- https://bagisto.com/en/laravel-pos/
- https://bagisto.com/en/extensions/#search-bar
- https://devdocs.bagisto.com/ai/agent-skills.html

### Paragraphs Over 150 Characters

- (158) Add **Bagisto Agent Skills** to your Bagisto project and let AI build **structured**, **deployment-ready** features following **Bagisto’s architecture** and **coding standards**.
- (157) Bagisto Agent Skills are short playbooks an AI coding assistant loads on demand. Each one teaches a single job, from a shipping carrier to a Playwright test.
- (152) **Mobile apps and headless storefronts:** catalog, cart, checkout and admin endpoints in REST and GraphQL, mapped before the assistant writes a single call.
- (155) **Tests, reviews and documentation:** Pest and Playwright tests the suite accepts, pull request reviews like a maintainer’s, and developer and merchant guides.

## Body

Add **Bagisto Agent Skills** to your Bagisto project and let AI build **structured**, **deployment-ready** features following **Bagisto’s architecture** and **coding standards**.

![Bagisto Bagisto Agent Skills turning a feature request into Bagisto-ready code](https://bagisto.com/wp-content/uploads/2026/10/built-in-agent-skills-cover-1.png)

## Meet Bagisto Agent Skills

Bagisto Agent Skills are short playbooks an AI coding assistant loads on demand. Each one teaches a single job, from a shipping carrier to a Playwright test.

Claude Code, Copilot, Cursor and Codex can all use them. As the [Agent Skills documentation](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) explains, only a one-line description loads up front.

The skill opens only when your task needs it. Every skill follows the same conventions as the [Bagisto developer documentation](https://devdocs.bagisto.com/).

## Why AI Needs Bagisto Context

The assistant knows Laravel. What it lacks is Bagisto-specific knowledge:-

1. Which events are triggered?

1. Where does the configuration live?

1. How can it support every database supported by Bagisto, not just the one currently installed?

1. Which coding standards should it follow?

For example, here is the product search that AI generates first.

```
// A generic assistant writes what passes on one database.
$query->where('name', 'like', '%'.$search.'%');
```

That passes on MySQL and quietly misses matches on PostgreSQL. A new label lands in one locale instead of 22.

Each guess is a bug that someone finds later, usually after it has shipped.

![Bagisto Agent Skills guiding an AI assistant in Bagisto](https://bagisto.com/wp-content/uploads/2026/10/built-in-agent-skills-1.png)

## What Bagisto Agent Skills Unlock

One command adds every skill to your project, right beside the code they describe.

```
# Bagisto Agent Skills install per project, recorded in skills-lock.json
npx skills add bagisto/agent-skills --all
```

From then on you describe the outcome, and the matching skill joins the conversation. Here is what Bagisto Agent Skills unlock.

- **Payment gateways and shipping carriers:** the configuration files, the checkout redirect and the callback flow. Carriers follow the same path.

- **Storefront and admin themes:** layouts, Blade component overrides and the Vite build, so a redesign survives the next upgrade.

- **Admin pages, attributes and imports:** a DataGrid with filters, mass actions and export, plus attribute families and queued CSV imports.

- **Mobile apps and headless storefronts:** catalog, cart, checkout and admin endpoints in REST and GraphQL, mapped before the assistant writes a single call.

- **Tests, reviews and documentation:** Pest and Playwright tests the suite accepts, pull request reviews like a maintainer’s, and developer and merchant guides.

Every PHP change also loads the coding standards, so the search from earlier comes back portable across all supported databases.

```
// The same search, written the way the coding standards ask. 
$query->where('name', db_grammar()→caseInsensitiveLike(), '%'.$search.'%');
```

## Build Better with Bagisto

Finish each task with the verification skill, which runs the same checks as CI.

```
vendor/bin/pint --dirty
vendor/bin/pest --parallel
php artisan bagisto:translations:check
```

- **Pint** fixes the code style of every changed file.

- **Pest** proves the behaviour, running the test suites in parallel.

- **The translation check** fails if any of the 22 locales is missing a key.

Need only one job done? Install a single skill, or try one without installing it at all.

```
npx skills add bagisto/agent-skills --skill bagisto-payment-method-development
npx skills use bagisto/agent-skills@bagisto-datagrid-development
```

The core also ships an `AGENTS.md` file that points each assistant to the right skill. It follows the open [AGENTS.md format](https://agents.md/).

Want your own house rules on top? Fork the [bagisto/agent-skills](https://github.com/bagisto/agent-skills) repository; the installer accepts any repository with the same layout.

**Works with Bagisto extensions**:

1. **[Multi Vendor Marketplace](https://bagisto.com/en/laravel-multi-vendor-marketplace/):** transform your store into a marketplace.

1. **[Multi Tenant Commerce](https://bagisto.com/en/laravel-multi-tenant-saas/):** a SaaS solution to launch and scale online.

1. **[Headless eCommerce](https://bagisto.com/en/headless-ecommerce/):** API-first, flexible headless commerce.

1. **[B2B Commerce](https://bagisto.com/en/b2b-commerce-platform/):** build B2B with bulk orders and catalogs.

1. **[B2B Marketplace](https://bagisto.com/en/laravel-b2b-marketplace/):** launch a B2B marketplace for scalable trade.

1. **[Mobile App](https://bagisto.com/en/open-source-ecommerce-mobile-app/):** a customizable open-source eCommerce app.

1. **[Bagisto Themes](https://bagisto.com/en/bagisto-themes/):** pre-built stores for every business type.

1. **[POS](https://bagisto.com/en/laravel-pos/):** sell in your offline store and online. **[….. all other Extensions.](https://bagisto.com/en/extensions/#search-bar)**

## **Go ahead with Bagisto**

Bagisto Agent Skills turn a capable AI assistant into one that knows Bagisto: its events, its three databases, its 22 locales and its tests.

**Get started today:** Follow the [Bagisto Agent Skills development guide](https://devdocs.bagisto.com/ai/agent-skills.html).
