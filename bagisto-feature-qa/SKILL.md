---
name: bagisto-feature-qa
description: Black-and-white-box QA a chosen Bagisto feature or module end to end — admin create/edit, server-side validation, database state, storefront rendering and add-to-cart/checkout — and document every confirmed defect as a GitHub-style issue in bug-report.md. Always asks the user which Bagisto section/module to test before starting; never assumes one. Reads the package source to build a hypothesis list, drives the admin and storefront with Playwright, probes the HTTP and repository layers directly, verifies data in the database, proves no collateral damage to unrelated data, and refuses to report anything it has not reproduced. Use when asked to test / QA / find bugs in / audit a Bagisto module, admin section or storefront feature, or to write or extend a Bagisto bug report.
---

# Bagisto Feature QA

Test one Bagisto feature properly and write up only what you actually reproduced.

## Step 0 — Ask which section. Always.

**Do not start testing until the user has told you what to test.** Never infer the section from the
open file, the branch name or the last thing discussed.

Use `AskUserQuestion` with a short menu drawn from the areas below, plus the automatic "Other"
option so the user can name anything. Offer the four or so areas that best fit the conversation;
if there is no signal at all, offer the four most commonly tested ones (Catalog / Product,
Checkout & Cart, Customer, Sales & Orders).

| Area | Typical packages |
|---|---|
| Catalog — products, types, customizable options, inventory | `Product`, `Inventory`, `Category` |
| Catalog — attributes, families, EAV values | `Attribute` |
| Checkout & cart | `Checkout`, `Shop` |
| Sales — orders, invoices, shipments, refunds | `Sales`, `RMA` |
| Customers & accounts | `Customer`, `GDPR`, `EUWithdrawal` |
| Promotions — cart rules, catalog rules, coupons | `CartRule`, `CatalogRule`, `Rule` |
| Tax | `Tax` |
| Shipping methods | `Shipping` |
| Payment methods | `Payment`, `Paypal`, `Stripe`, `Razorpay`, `PayU`, `PayGlocal`, `PhonePe` |
| Admin shell — datagrids, ACL, menus, settings | `Admin`, `DataGrid`, `User`, `Core` |
| Appearance — themes, theme sections, CMS | `Theme`, `CMS`, `Shop` |
| Import / export | `DataTransfer` |
| Marketing — campaigns, templates, subscribers | `Marketing`, `Notification` |
| Booking products | `BookingProduct` |
| Installer | `Installer` |
| Other | anything the user names |

Ask in the same turn — do not ask, then ask again. Two questions maximum:

1. **Which section?** (required)
2. **Scope** — full audit (admin + server + storefront + checkout) vs. admin-only vs.
   storefront-only. Default to full audit and say so, rather than blocking on it.

Once answered, restate the scope in one line and start. Do not ask again mid-run.

## Step 1 — Confirm the environment before you touch anything

Do this first; a wrong assumption here invalidates every finding.

```bash
php artisan --version
git log --oneline -1
php artisan tinker --execute='echo core()->version()."\n"; echo DB::selectOne("select version() v")->v."\n";'
curl -s -o /dev/null -w "%{http_code}\n" "$APP_URL"          # is a server actually serving this code?
grep -E '^(APP_URL|DB_CONNECTION|DB_DATABASE)=' .env
```

Then:
- Find the admin account and confirm the password (`admin@example.com` / `admin123` on a stock
  install — verify with `Hash::check`, do not assume).
- Note the enabled locales and channels. If a locale is enabled but its storefront route 404s, that
  is an **environment** problem, not a bug in the feature you are testing. Say so and move on.

Record every one of these values — they go in the report's environment table.

## Step 2 — Read the code and build a hypothesis list

Read before you click. You are looking for *where the layers disagree*, because that is where
Bagisto bugs live. For the chosen section, read in this order:

1. **Migrations** — the real column types, nullability, defaults and foreign keys.
2. **Models** — `$fillable`, `$casts`, `$translatedAttributes`, relations. Check every relation
   actually points at the model its name claims (copy-paste errors between Proxy classes are
   common). Check `$fillable` lists only columns that exist.
3. **Repositories** — the save/update path. Look for: ID-prefix conventions (`option_`, `price_`,
   `image_`), `findOrFail` on user-supplied keys, delete-the-rest loops, missing transactions.
4. **The admin Blade/Vue component** — see *Reading a Bagisto admin panel* below.
5. **The Form Request** (`ProductForm`, `CategoryRequest`, …) — list which posted keys have **no**
   rule. That list is your server-side-validation hypothesis set.
6. **The type / service class and the cart path** — `prepareForCart`, `validateCartItem`,
   `getAdditionalOptions`, `compareOptions`.
7. **The storefront Blade** — what names it posts, what rules it applies client-side.

Write the hypotheses down before testing. Then go prove or disprove each one.

## Step 3 — Test all four layers

A finding is only real once you have seen it at the layer where it hurts.

| Layer | How | What it catches |
|---|---|---|
| **Admin UI (client)** | Playwright against the real panel | ID collisions, broken re-render, blocked saves, stale form state |
| **HTTP / server** | Post directly, bypassing the client | Missing server-side validation, required-field gaps, type coercion |
| **Database** | `php artisan tinker --execute=` | Partial writes, silent data loss, wrong coercion |
| **Storefront + cart** | Playwright as a guest, then the cart/checkout API | Rendering, pricing, what the customer is actually charged |

Read `references/methodology.md` for the full per-layer checklist and
`references/playwright-harness.md` before writing any browser code — it contains the environment
gotchas that otherwise cost an hour each.

## Step 4 — The rules that keep the report honest

**Reproduce or drop it.** Never write an issue from code reading alone. If you cannot trigger it,
either say in the report that it is latent and show the code plus the probe that demonstrates the
wrong value, or leave it out.

**Separate bug from environment.** A broken locale route, a missing index, an unseeded demo store
and an unbuilt asset bundle are all environment. Fix or note them; do not report them as defects in
the feature.

**Check the database after every failed save.** Bagisto rarely wraps these in a transaction, so a
request that ends in a 404 or 500 has usually already written half its changes. That partial state
is often a worse bug than the error itself.

**Hunt for the UI-only path.** If you found something severe but only reachable by tampering with
the request, spend real effort looking for a sequence of ordinary admin clicks that reaches the same
state. Finding one moves the issue from "hardening" to "Critical" and is usually the single most
valuable thing in the report.

**Prove the absence of collateral damage.** Snapshot the surrounding data before your edits and diff
it after (`scripts/snapshot.sh` does this for products). A clean diff lets you state "no unrelated
data is affected" as a verified fact instead of an assumption.

**Say what works.** The report needs a "tested and found working" paragraph. It tells the reader how
wide the sweep was and stops the same ground being re-tested.

**Do not fix anything** unless the user asks. Test, document, stop.

## Step 5 — Write `bug-report.md`

Create it if absent; **append** if present — never delete or renumber existing issues. If the file
already covers another module, add a new top-level `# <Section> — Bug Report` section below a
separator and prefix your issue numbers so they cannot collide with what is already there
(`CO-1`, `TAX-1`, `ATTR-1`, …).

Use `templates/report-section.md`. Every issue carries: Title, Area/Module, Preconditions, Steps to
Reproduce, Expected Result, Actual Result, Severity, Relevant file/component, Screenshot/error
details. Quote real output verbatim — command output, SQL rows, stack traces — never paraphrase it.

Severity:

| | |
|---|---|
| **Critical** | Data loss, an unrecoverable state, money wrong, or a record that can never be saved again |
| **High** | A core workflow blocked or silently wrong; unvalidated input reaching the database |
| **Medium** | Customer- or merchant-visible incorrectness with a workaround |
| **Low** | Latent, cosmetic, log noise, or wrong only for third-party callers |

Save screenshots under `screenshots/<section-slug>/` with names that state the defect
(`co-2-panel-mounted-crash.png`), and reference them from the issue.

Finish by telling the user which fixtures you left behind and offering to remove them.

## Reading a Bagisto admin panel

Bagisto admin sections are Vue components embedded in Blade, and they submit through **hidden
inputs** whose `name` attributes are built by string concatenation. That is where the bugs are.

Dump them and read them — this alone has found several confirmed defects:

```js
await page.evaluate(() => [...document.querySelectorAll('input[type=hidden][name^="<prefix>"]')]
  .map(e => e.name + ' = ' + e.value));
```

Look for:

- **`undefined` in a key** — `foo[prices][undefined][price]`. A property is set on one code path and
  read on another. Always ends in `findOrFail` on the string `"undefined"` → 404.
- **Duplicate names** — two rows posting the same key. PHP keeps the last; the other row is silently
  lost. Usually caused by deriving a new client id from `array.length` after a delete.
- **`true` / `false` instead of `1` / `0`** — a `boolean` cast in the model versus `<option value="1">`
  in the markup. Produces a blank `<select>` and a bogus "field is required" error.
- **A field rendered only under `v-if`** — changing a record's type mid-edit can leave the old
  branch's data attached, or the new branch's key unset.

And check what happens when the panel's `mounted()` **throws**: if the hook dies partway, the
component keeps un-normalised data, every derived field goes `undefined`, and the section may post
nothing at all — which, given the delete-the-rest loops in Bagisto repositories, can wipe the
record's children on the next ordinary save. Test a save after any panel-level JS error.

## Reference files

- `references/methodology.md` — the per-layer checklist, and the probe recipes for each layer.
- `references/playwright-harness.md` — working harness, selector conventions, and every environment
  gotcha (read this before writing browser code).
- `scripts/lib.mjs` — ready-made Playwright helpers for admin login, product creation, modals,
  hidden-field dumps and storefront actions.
- `scripts/snapshot.sh` — before/after data snapshot for the collateral-damage diff.
- `templates/report-section.md` — the report and issue skeleton.
