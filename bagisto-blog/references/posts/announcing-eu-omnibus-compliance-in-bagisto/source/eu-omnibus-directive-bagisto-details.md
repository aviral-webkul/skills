# Publishing Details: Announcing EU Omnibus compliance in Bagisto

## Focus keyphrase

EU Omnibus Directive

## SEO title

EU Omnibus Directive: Price Disclosure in Bagisto 2.5

## Slug

announcing-eu-omnibus-compliance-in-bagisto

## Meta description

Learn how Bagisto 2.5 tracks the lowest price from the last 30 days and displays EU Omnibus price disclosures for discounted products.

## Code Blocks Explanation

### Block 1: `* * * * * cd /path-to-your-bagisto && php artisan schedule:run >> /dev`

Add Laravel’s scheduler to your server cron so Bagisto can run the Omnibus price tracking jobs automatically.

### Block 2: `php artisan omnibus:snapshot-prices`

Run this command after enabling Omnibus to capture the initial prices and start building the required price history.

### Block 3: `public function boot(): void`

Register a custom Omnibus price provider when your product type needs its own price calculation or history logic.
