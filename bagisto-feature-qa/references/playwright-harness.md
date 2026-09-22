# Playwright harness for Bagisto QA

Read this **before** writing any browser code. Every item below cost real time to discover.

## Use the Playwright that ships with the repo

Bagisto vendors Playwright inside the Admin and Shop packages. Do not install another copy.

```bash
ls packages/Webkul/Admin/node_modules/.bin/playwright     # present on a set-up repo
ls ~/.cache/ms-playwright                                 # browsers already downloaded
```

**`@playwright/test` is CommonJS.** A named ESM import fails. Always:

```js
import pw from '/abs/path/to/packages/Webkul/Admin/node_modules/@playwright/test/index.js';
const { chromium } = pw;
```

Use absolute paths — the shell's working directory is not stable across tool calls.

## Launch

```js
const browser = await chromium.launch({
  headless: true,
  args: ['--no-sandbox', '--disable-dev-shm-usage'],   // required on most CI/dev boxes
});
const ctx = await browser.newContext({ viewport: { width: 1600, height: 1100 } });
```

**Hide the DebugBar.** If `APP_DEBUG=true`, the DebugBar sits over the bottom of the page and
intercepts clicks on anything near it, producing baffling `intercepts pointer events` timeouts. Kill
it with an init script on the context:

```js
await ctx.addInitScript(() => {
  const hide = () => {
    const s = document.createElement('style');
    s.textContent = '.phpdebugbar,.phpdebugbar-open-btn{display:none !important}';
    document.head && document.head.appendChild(s);
  };
  document.head ? hide() : document.addEventListener('DOMContentLoaded', hide);
});
```

**Always collect JS errors.** They are findings in their own right:

```js
const errors = [];
page.on('console',  m => { if (m.type() === 'error') errors.push('CONSOLE: '  + m.text()); });
page.on('pageerror', e =>                              errors.push('PAGEERROR: ' + e.message));
```

Run scripts with an explicit `timeout` so a hang does not consume the whole tool budget:

```bash
timeout 300 node script.mjs 2>&1 | tail -20
```

## Selector conventions in the Bagisto admin

Bagisto does not use semantic elements for most actions. Role-based locators will time out.

| Thing | What it actually is | Use |
|---|---|---|
| Sign In | a real `<button>`, but hidden ones match first | `getByRole('button', { name: 'Sign In', exact: true })` |
| Create Product | `<button class="primary-button">` | `getByRole('button', { name: 'Create Product' })` |
| "Add Option" (panel header) | **`<div class="secondary-button">`** | `page.locator('div.secondary-button', { hasText: 'Add Option' })` |
| Add / Edit / Delete (per row) | **`<p class="cursor-pointer">`** | find via `page.evaluate` and call `.click()` |
| Modal | `div[class*="z-[10002]"]` | `page.locator('div[class*="z-[10002]"]:visible').last()` |
| Radio / checkbox | visually hidden behind a `peer` label | `.click()` in `page.evaluate`, or `.check({ force: true })` |

For row actions, scope by the row's title rather than by index — indexes shift as you add and
delete:

```js
await page.evaluate(([frag, act]) => {
  const title = [...document.querySelectorAll('p')]
    .find(p => p.textContent.trim().includes(frag) && p.className.includes('font-semibold'));
  const header = title.closest('div.flex.justify-between');
  [...header.querySelectorAll('p')].find(p => p.textContent.trim() === act).click();
}, [rowTitle, 'Edit']);
```

Pick row titles that are **unique on the page**. A customizable option called "Size" also matches
the product form's own "Size" attribute label.

## TinyMCE blocks every product save

`short_description` and `description` are required and are TinyMCE editors. Setting `.value` on the
backing `<textarea>` does not satisfy vee-validate. Type into the iframe:

```js
for (const code of ['short_description', 'description']) {
  const body = page.frameLocator('#' + code + '_ifr').locator('body');
  if (await body.count()) {
    await body.click();
    await page.keyboard.type('QA text for ' + code + '.');
    await page.waitForTimeout(400);
  }
}
```

## Reading the save result

`Save Product` gives no reliable flash message. Use the URL:

- redirected to `/admin/catalog/products` → **saved**
- still on `/admin/catalog/products/edit/<id>` → **blocked** (client validation) **or** the server
  returned an error page

Distinguish them by checking the body for `404` / `500`, and by listing the visible validation
messages:

```js
await page.evaluate(() => [...document.querySelectorAll('p,span')]
  .filter(e => (e.offsetWidth || e.offsetHeight) && /text-red/.test(e.className) && e.textContent.trim())
  .map(e => e.textContent.trim()));
```

## Making a product actually saleable

A freshly created product is **not** purchasable, and the storefront button stays disabled.

1. Set stock through the admin form field (`input[name="inventories[1]"]`) and save. Writing
   `product_inventories` directly does **not** update `product_inventory_indices`.
2. Run `php artisan indexer:index` (there is no `--product` option; it reindexes everything and
   takes ~40s on a demo store).
3. Verify: `$p->getTypeInstance()->totalQuantity()` and `isSaleable()`.

## Shell gotchas

- `php artisan tinker <file>` opens an interactive shell and hangs. Use
  `php artisan tinker --execute='...'`.
- **Never `pkill -f <pattern>`** where the pattern also matches the command line of your own shell —
  it kills the tool call. Match on something narrower, or don't kill at all.
- Long Playwright runs exceed the default Bash timeout. Pass `timeout: 300000` or wrap in
  `timeout 300 node ...`.
- Write scratch scripts, screenshots and snapshots into the session scratchpad directory, never into
  the repo — except the screenshots the report references, which belong in
  `screenshots/<section-slug>/`.

## Starting point

`scripts/lib.mjs` in this skill has working implementations of: launch with the fixes above, admin
login, product creation, TinyMCE-safe form filling, save-and-detect-result, modal handling, row and
value actions, hidden-field dumps, storefront add-to-cart, and error collection. Copy it into the
scratchpad and adapt the selectors to the section under test.
