<!--
Live: https://bagisto.com/en/announcing-eu-omnibus-compliance-in-bagisto/ (published 13 Nov 2026)
Post title: Announcing EU Omnibus compliance in Bagisto
SEO title: EU Omnibus Directive: Price Disclosure in Bagisto 2.5
Slug: announcing-eu-omnibus-compliance-in-bagisto
Meta description: Learn how Bagisto 2.5 tracks the lowest price from the last 30 days and displays EU Omnibus price disclosures for discounted products.
Focus keyphrase: EU Omnibus Directive
Featured image: featured-images/eu-omnibus-directive-bagisto-featured-light.png (dark variant beside it)
Featured image alt: EU Omnibus Directive support in Bagisto, showing the lowest price of the last 30 days on a product page.
Tags (as planned): bagisto, Laravel, open source ecommerce platform, EU Omnibus Directive, Price Transparency
Category: bagisto

Code explanations (the site's Explain Code button, one per code block, in order; as live):
1. Add Laravel’s scheduler to your server cron so Bagisto can run the Omnibus price tracking jobs automatically.
2. Run this command after enabling Omnibus to capture the initial prices and start building the required price history.
3. Register a custom Omnibus price provider when your product type needs its own price calculation or history logic.

Shape: Medusa-style feature post for an already-released feature (dek, before / with 2.5, descriptive headings, code, get started).
Every paragraph and list item is at most 150 characters, spaces included.

Link plan (one per section, top to bottom):
1. Intro → https://bagisto.com and https://bagisto.com/en/bagisto-v2-5-0-release-note/ (internal)
2. What the directive means → https://eur-lex.europa.eu/eli/dir/2019/2161/oj (outbound, authority)
3. How Bagisto tracks → https://docs.bagisto.com/getting-started/scheduled-tasks (internal)
4. What shoppers see → none (screenshot section)
5. Enable per channel → https://docs.bagisto.com/configure/omnibus (internal)
6. Sale start date → https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:52021XC1229%2806%29 (outbound, authority)
7. Developers / scheduler → https://laravel.com/docs/13.x/scheduling#running-the-scheduler (outbound, authority)
8. Developers / product types → https://devdocs.bagisto.com/product-type-development/getting-started.html (internal)
9. Get started → https://github.com/bagisto/bagisto (internal)

Image plan (raw → framed):
- raw/banner.html → raw/shot-banner.png → images/eu-omnibus-directive-bagisto.png (in-post hero)
- raw/shot-product-page.png → images/omnibus-product-page-bagisto.png
- raw/shot-configuration.png → images/omnibus-configuration-bagisto.png

The live post differs from this file; fix these on WordPress:
- The three in-post images are inline base64 data, not Media Library uploads.
- The command table reads omnibus:snapshot-price, and the checklist reads php artisan schedule.
- The featured image is still the 1600x840 banner, uploaded as download.png.
- "Your provider must implement…" is one 154-character paragraph; it splits after "contract.".

Written around a known gap (memory omnibus-lookback-gaps-deferred): merchants are told to set a Special Price From
date, only special-price discounts are described, and catalog rules are left out.
-->

# Announcing EU Omnibus compliance in Bagisto

**The EU Omnibus Directive requires stores to show the lowest price from 30 days before a discount. Bagisto 2.5 adds this feature to the core.**

Since May 2022, the EU Omnibus Directive has required stores to show the lowest price from the 30 days before a discount.

![EU Omnibus Directive support in Bagisto, showing the lowest price of the last 30 days on a product page.](images/eu-omnibus-directive-bagisto.png)

Before [Bagisto](https://bagisto.com) 2.5, meeting this requirement meant custom code or maintaining price history manually.

With the [Bagisto 2.5 release](https://bagisto.com/en/bagisto-v2-5-0-release-note/) in October 2026, EU Omnibus price disclosure is now built into Bagisto.

Bagisto tracks price changes and shows the 30-day lowest price on product pages for each sales channel. No extra installation is required.

## What the Omnibus Directive Means for Your Store

[Directive (EU) 2019/2161](https://eur-lex.europa.eu/eli/dir/2019/2161/oj) added Article 6a to the Price Indication Directive. It applies to announced price reductions.

Stores must show the lowest price used during the 30 days before the discount.

*"…the lowest price applied by the trader during a period of time not shorter than 30 days prior to the application of the price reduction."*

The rule prevents stores from raising a price before calling it a discount. The 30-day lowest price makes the actual reduction clear.

Rules can vary between EU member states, especially for products such as perishables and new items. Check local requirements with your legal advisor.

## How Bagisto Tracks the 30-Day Price

Bagisto stores price history for every product and sales channel in the `product_omnibus_prices` table.

A price is recorded when a product is saved in the admin and every 15 minutes by the scheduler. Only changed prices are stored.

Bagisto records the price shown to guest shoppers, including any active special price. Records older than 35 days are removed daily.

Price tracking relies on the server's [scheduled tasks](https://docs.bagisto.com/getting-started/scheduled-tasks), so the scheduler must be running.

When a shopper views a discounted product, Bagisto checks the previous 30 days and shows the lowest recorded price.

| When | What happened | Price recorded |
|---|---|---|
| 25 days before the sale | Regular price | €129.00 |
| 12 days before the sale | A weekend promotion | €109.00 |
| 5 days before the sale | Back to the regular price | €129.00 |
| Day the sale starts | Special price begins, with a From date | €99.00 |

When the sale starts, the product page shows €109.00 as the weekend promotion price. This is the lowest price in the 30-day window.

The €99.00 sale price is excluded because it was recorded on the same day the sale started.

## What Shoppers See

When a product is discounted, shoppers see its lowest price from the previous 30 days below the current price.

The message reads **Lowest price 30 days prior to the discount:** followed by the applicable price.

![A Bagisto product page showing the lowest price of the 30 days before the discount under the sale price.](images/omnibus-product-page-bagisto.png)

The disclosure is translated into all 23 languages supported by Bagisto. In German, it appears as "Niedrigster Preis 30 Tage vor der Ermäßigung".

Bagisto shows the disclosure only when price history is available. Without a recorded price, the message is not displayed.

### How Price History Works Across Product Types

- **Configurable products** use the lowest price across variants, then switch to the selected variant's own price history.
- **Grouped products** show each discounted item with its own 30-day low, since the group has no single price.
- **Bundles** use the price history of products included in their options.
- **Simple, virtual, downloadable, and booking products** use the standard price calculation.

## Enable Omnibus Pricing for Each Channel

Omnibus Price Disclosure is disabled by default. Enable it for each channel that sells to EU consumers:

1. In the admin panel, go to **Configure → Catalog → Products**.
2. If you have multiple channels, select the channel at the top.
3. Under **Omnibus Price Disclosure**, enable **Enable Omnibus Disclosure**.
4. Click **Save Configuration**.

![The Omnibus Price Disclosure section under Configure, Catalog, Products in the Bagisto admin.](images/omnibus-configuration-bagisto.png)

The setting is managed per channel. This lets an EU channel show the disclosure while a US channel does not.

The [Omnibus page in the user guide](https://docs.bagisto.com/configure/omnibus) covers the same configuration.

## Why the Sale Start Date Matters

Bagisto counts the 30-day window from the moment the price reduction begins. It uses the special price's **From** date as the starting point.

Set **Special Price From** for every sale. Prices recorded from that date onward are excluded from the comparison.

This follows the European Commission's [guidance on Article 6a](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:52021XC1229%2806%29), where the window covers the period before the reduction.

**Special Price To** defines when the sale ends. Once the regular price returns, the disclosure disappears with the discount.

## Built For Developers

### Run the scheduler

Price recording runs through [Laravel's scheduler](https://laravel.com/docs/13.x/scheduling#running-the-scheduler). Add the standard cron entry to your server:

```
* * * * * cd /path-to-your-bagisto && php artisan schedule:run >> /dev/null 2>&1
```

Bagisto registers two Omnibus jobs with the scheduler:

| Command | Runs | What it does |
|---|---|---|
| `omnibus:snapshot-prices` | Every 15 minutes | Records changed prices of active products on every enabled channel |
| `omnibus:purge-old-snapshots` | Daily | Deletes records older than the retention window |

After enabling Omnibus, run the snapshot command once to create the initial price history:

```
php artisan omnibus:snapshot-prices
```

### Configure the Price History Window

Set `OMNIBUS_ENABLED=true` in `.env` to enable Omnibus for channels without their own saved setting.

The `omnibus` configuration controls the history window. By default, `snapshots.lookback_days` is 30 and `snapshots.retention_days` is 35.

Keep the retention period at least as long as the lookback period. Otherwise, older prices may be missing from the comparison window.

Price history works consistently with MySQL, MariaDB, and PostgreSQL, all supported by Bagisto 2.5.

### Support Custom Product Types

Each product type uses a price provider. Register your custom provider under `omnibus.providers.types` in your package's service provider:

```php
public function boot(): void
{
    config([
        'omnibus.providers.types.subscription' => SubscriptionOmnibusPriceProvider::class,
    ]);
}
```

Your provider must implement the `OmnibusPriceProvider` contract.

Extend `DefaultOmnibusPriceProvider` and override only the behavior your product type needs.

The [product type development guide](https://devdocs.bagisto.com/product-type-development/getting-started.html) covers how to build custom product types.

## Get Started

Omnibus is included in Bagisto 2.5. [Get Bagisto on GitHub](https://github.com/bagisto/bagisto), or upgrade your store and complete these steps:

- Enable **Enable Omnibus Disclosure** for every channel that sells to EU consumers.
- Check that `php artisan schedule:list` shows both Omnibus jobs.
- Enable Omnibus at least 30 days before your next sale to build the required price history.
- Set a **Special Price From** date for every sale.

With Omnibus built into Bagisto, you can manage compliant price disclosures without maintaining a separate price history manually.
