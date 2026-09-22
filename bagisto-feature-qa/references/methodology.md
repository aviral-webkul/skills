# Per-layer test checklist

Work the layers in order. Each one feeds the next: the code read gives you hypotheses, the admin UI
shows you what a real user can do, the HTTP layer shows you what the server actually accepts, the
database shows you what was really written, and the storefront shows you what it costs the customer.

---

## Layer 1 — Admin UI (the Vue client)

Drive the real panel. Do not shortcut through the repository; you are testing what an admin can do.

### CRUD matrix

For every child record the section manages (an option, a value, a rule, a row, an image):

| Case | Why |
|---|---|
| Add one, save, reopen | Baseline persistence |
| Add several of every type in one sitting | Type-specific branches; client id generation |
| Edit one field only, save | Stale form state; fields the modal fails to prefill |
| Change a record's **type** after saving | The single richest source of bugs — see below |
| Delete the **middle** one, then add a new one | ID reuse / collision |
| Delete the **last** one, then add a new one | Same, different index |
| Delete all of them, save | The repository's delete-the-rest loop |
| Reorder by drag, save | `sort_order` persistence |
| Save with no changes at all | Round-trip corruption of casts and booleans |

### Type changes deserve their own pass

When a record has a `type` that switches which fields are rendered, test **every** transition that
changes the shape of the data, in both directions:

- single-value type → multi-value type
- multi-value type → single-value type (this is where `[undefined]` keys appear)
- a type that has extra fields → one that does not

After each, dump the hidden inputs *before* saving and read them. Then save, then read the DB.

### Boundary / invalid input at the modal

Empty, whitespace-only, `0`, negative, non-numeric, 500 characters, duplicate labels, and a record
of a choice type saved with **zero** child values. Record which are blocked and which are accepted —
you need both lists.

### Panel-level failure

If any JS error appears in the console, stop and test a save immediately. A panel whose `mounted()`
threw may post nothing, and a Bagisto repository that receives nothing usually deletes everything.

---

## Layer 2 — HTTP / server

The client is usually right; the server is usually the gap. Post directly, from inside the
authenticated page so you inherit the session and CSRF token:

```js
await page.evaluate(async () => {
  const token = document.querySelector('input[name="_token"]')?.value
             || document.querySelector('meta[name="csrf-token"]')?.content;
  const fd = new FormData();
  fd.append('_token', token);
  // ... the fields under test
  const r = await fetch('<route>', {
    method: 'POST',
    body: fd,
    headers: { 'X-Requested-With': 'XMLHttpRequest', Accept: 'application/json' },
  });
  return { status: r.status, body: (await r.text()).slice(0, 400) };
});
```

Find the real route first — guessing wastes a run:

```bash
php artisan route:list | grep -iE '<keyword>'
```

An easier variant for admin forms: leave the page alone and just overwrite the hidden inputs in
`page.evaluate`, then click Save normally. It exercises the genuine controller path.

### What to probe

- Every key the Form Request has **no** rule for. Send a value outside the allowed set: an
  unsupported enum, an empty required string, a negative price, a non-numeric where a number is
  expected, a foreign-key id belonging to another record.
- Required-ness: send the collection but omit one required member; send it present but empty.
  A guard that only checks `empty($data['x'])` will pass both.
- Limits declared in the UI (`max_characters`, min/max, allowed extensions) — are they re-checked?
- IDs from a *different* parent record. They should be scoped out, and the result should be an
  error, not a silent empty selection.

Record the status code and the message verbatim. A `200 Item Added Successfully` on input that
should have been rejected is the finding.

---

## Layer 3 — Database

```bash
php artisan tinker --execute='
  foreach (DB::table("<table>")->where("<fk>", <id>)->orderBy("sort_order")->get() as $r) {
      echo json_encode($r)."\n";
  }'
```

Note: `php artisan tinker <file>` drops into an interactive shell and hangs. Always use
`--execute=`.

Check:

- Did a **failed** request still write? (Run this after every 404/500.)
- Were `true` / `false` / `"abc"` coerced into the column, and to what?
- Do child rows still exist after the parent's type changed in a way that should have removed them?
- Did a delete cascade to its children?

To prove an exception's origin precisely, call the repository directly rather than guessing from the
HTTP response:

```bash
php artisan tinker --execute='
  try { app(SomeRepository::class)->someMethod($badInput, $model); }
  catch (\Throwable $e) { echo get_class($e).": ".$e->getMessage()."\n at ".$e->getFile().":".$e->getLine()."\n"; }'
```

To catch PHP warnings that Laravel would swallow:

```bash
php artisan tinker --execute='
  set_error_handler(function($n,$s,$f,$l){ echo "PHP WARNING: $s in ".basename($f).":$l\n"; return true; });
  /* call under test */
  restore_error_handler();'
```

---

## Layer 4 — Storefront and cart

1. **Rendering** — every type renders, labels and prices correct, required markers present, a
   required choice field starts with nothing selected (`selectedIndex === -1`), an optional one
   offers "None".
2. **Live totals** — compute the expected sum by hand and compare against the on-page total.
3. **Client validation** — submit with required fields empty; capture the exact messages.
4. **Add to cart** — happy path first; confirm the cart line price and the recorded option labels.
5. **Bypass** — repeat Layer 2's probes against the cart API.
6. **After an admin edit** — with the item already in a cart, rename a child record, change its
   price, and delete another; then re-validate the cart. Bagisto recomputes prices in
   `validateCartItem()` but frequently does **not** refresh the stored display data, so the customer
   sees a changed total against unchanged (or deleted) option labels.

Products need real setup before they are saleable:

```bash
# set stock through the admin form (raw SQL will not update the index), then
php artisan indexer:index
php artisan tinker --execute='
  $p = app(ProductRepository::class)->find(<id>);
  echo "qty=".$p->getTypeInstance()->totalQuantity()." saleable=".var_export($p->getTypeInstance()->isSaleable(),true)."\n";'
```

---

## Layer 5 — Collateral damage and regression

**Collateral damage.** Snapshot before your edits, snapshot after, diff. Use
`scripts/snapshot.sh <product-id> <outfile>` for products, or write the equivalent for your section.
A clean diff earns you the sentence "no unrelated data is affected", verified.

**Regression.** Exercise the surrounding flow without the feature involved at all:

- Create and save a record of the same kind with the feature untouched.
- Re-edit it and change one unrelated field.
- Confirm the feature's panel appears only where it should (Bagisto gates several panels on a
  `isXxx()` type method — verify both the positive and negative cases).

---

## Triage: is it a bug?

| Symptom | Verdict |
|---|---|
| Reproducible from the admin UI with ordinary clicks | **Bug** |
| Reproducible only by crafting a request | **Bug** (missing server-side validation) — but hunt for a UI path before setting severity |
| Only on this install; a stock install behaves correctly | **Environment** — mention, do not file |
| Missing demo data, unbuilt assets, stale index, disabled locale route | **Environment** |
| Matches documented behaviour but the documentation is wrong | File against the docs, not the code |
| Wrong only for a caller that does not exist in core | **Bug, Low** — say it is latent |
