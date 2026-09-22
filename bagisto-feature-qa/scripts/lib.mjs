/**
 * Playwright helpers for Bagisto QA.
 *
 * Copy into your scratchpad, set PW_PATH and BASE, adapt selectors to the section under test.
 * Run with: timeout 300 node yourscript.mjs
 */

// @playwright/test is CommonJS — `import { chromium } from ...` fails with
// "Named export 'chromium' not found". Import the default and destructure.
// A static import cannot take an expression, so the path is resolved dynamically.
const PW_PATH = process.env.PW_PATH
  || '/home/users/aviral.qa/www/html/bag-master/packages/Webkul/Admin/node_modules/@playwright/test/index.js';
const { chromium } = (await import(PW_PATH)).default;

export const BASE = process.env.BASE_URL || 'http://127.0.0.1:8000';
export const SHOTS = process.env.SHOTS_DIR || './shots';
export const ADMIN = { email: 'admin@example.com', password: 'admin123' };

/* ------------------------------------------------------------------ setup */

export async function launch({ headless = true, width = 1600, height = 1100 } = {}) {
  const browser = await chromium.launch({
    headless,
    args: ['--no-sandbox', '--disable-dev-shm-usage'],
  });
  const ctx = await browser.newContext({ viewport: { width, height } });

  // The DebugBar overlays the page and swallows clicks.
  await ctx.addInitScript(() => {
    const hide = () => {
      const s = document.createElement('style');
      s.textContent = '.phpdebugbar,.phpdebugbar-open-btn{display:none !important}';
      document.head && document.head.appendChild(s);
    };
    document.head ? hide() : document.addEventListener('DOMContentLoaded', hide);
  });

  const page = await ctx.newPage();
  const errors = [];
  page.on('console', m => { if (m.type() === 'error') errors.push('CONSOLE: ' + m.text()); });
  page.on('pageerror', e => errors.push('PAGEERROR: ' + (e.stack || e.message)));

  return { browser, ctx, page, errors };
}

export async function shot(page, name) {
  const path = `${SHOTS}/${name}.png`;
  await page.screenshot({ path });
  return path;
}

/* ------------------------------------------------------------------ admin */

export async function adminLogin(page) {
  await page.goto(BASE + '/admin/login', { waitUntil: 'domcontentloaded' });
  if (!page.url().includes('/admin/login')) return;
  await page.fill('input[name="email"]', ADMIN.email);
  await page.fill('input[name="password"]', ADMIN.password);
  // A plain button[type=submit] matches hidden buttons elsewhere on the page.
  await page.getByRole('button', { name: 'Sign In', exact: true }).click();
  await page.waitForURL(/\/admin\/dashboard/, { timeout: 30000 });
}

export async function createProduct(page, { sku, type = 'simple', family = '1' }) {
  await page.goto(BASE + '/admin/catalog/products', { waitUntil: 'networkidle' });
  await page.getByRole('button', { name: 'Create Product' }).click();
  await page.waitForTimeout(1200);
  await page.selectOption('select[name="type"]', type);
  await page.waitForTimeout(400);
  await page.selectOption('select[name="attribute_family_id"]', family);
  await page.fill('input[name="sku"]', sku);
  await page.getByRole('button', { name: /^Save Product$/i }).click();
  await page.waitForURL(/\/admin\/catalog\/products\/edit\/\d+/, { timeout: 30000 });
  await page.waitForTimeout(1500);
  return page.url().match(/edit\/(\d+)/)[1];
}

/** Fills the fields a product save requires, including the TinyMCE editors. */
export async function fillBasics(page, { name, price = '100' }) {
  await page.fill('input[name="name"]', name);
  await page.fill('input[name="price"]', price);
  const weight = page.locator('input[name="weight"]');
  if (await weight.count()) await weight.first().fill('1');
  await page.waitForTimeout(600);
  for (const code of ['short_description', 'description']) {
    const body = page.frameLocator('#' + code + '_ifr').locator('body');
    if (await body.count()) {
      await body.click();
      await page.keyboard.type('QA text for ' + code + '.');
      await page.waitForTimeout(400);
    }
  }
  await page.waitForTimeout(500);
}

/** Saves and reports what happened — there is no reliable flash message. */
export async function saveProduct(page) {
  await page.getByRole('button', { name: /^Save Product$/i }).first().click();
  await page.waitForTimeout(3500);
  const url = page.url();
  const body = await page.locator('body').innerText();
  const saved = !/\/edit\/\d+/.test(url);
  return {
    saved,
    url,
    serverError: /\b(404|500)\b/.test(body.slice(0, 400)),
    validationErrors: await visibleErrors(page),
  };
}

export async function visibleErrors(page) {
  return [...new Set(await page.evaluate(() => [...document.querySelectorAll('p,span')]
    .filter(e => (e.offsetWidth || e.offsetHeight) && /text-red/.test(e.className) && e.textContent.trim())
    .map(e => e.textContent.trim())))];
}

/* ------------------------------------------------------------------ modals */

const MODAL = 'div[class*="z-[10002]"]:visible';
export const modal = page => page.locator(MODAL).last();
export const modalOpen = async page => (await page.locator(MODAL).count()) > 0;

export async function saveModal(page) {
  await modal(page).getByRole('button', { name: /^Save$/ }).click();
  await page.waitForTimeout(900);
  return { blocked: await modalOpen(page), errors: await visibleErrors(page) };
}

/**
 * Clicks a per-row action. Bagisto renders these as <p class="cursor-pointer">, not buttons.
 * `titleFragment` must be unique on the page.
 */
export async function rowAction(page, titleFragment, actionText) {
  const result = await page.evaluate(([frag, act]) => {
    const title = [...document.querySelectorAll('p')]
      .find(p => p.textContent.trim().includes(frag) && p.className.includes('font-semibold'));
    if (!title) return 'no-title';
    const header = title.closest('div.flex.justify-between');
    if (!header) return 'no-header';
    const btn = [...header.querySelectorAll('p')].find(p => p.textContent.trim() === act);
    if (!btn) return 'no-action';
    btn.click();
    return 'ok';
  }, [titleFragment, actionText]);
  await page.waitForTimeout(800);
  return result;
}

/** Same, for a child-value row identified by its exact label. */
export async function valueAction(page, valueLabel, actionText) {
  const result = await page.evaluate(([lbl, act]) => {
    const el = [...document.querySelectorAll('p')].find(p => p.textContent.trim() === lbl);
    if (!el) return 'no-label';
    const row = el.closest('div.flex.justify-between');
    if (!row) return 'no-row';
    const btn = [...row.querySelectorAll('p')].find(p => p.textContent.trim() === act);
    if (!btn) return 'no-action';
    btn.click();
    return 'ok';
  }, [valueLabel, actionText]);
  await page.waitForTimeout(700);
  return result;
}

export async function confirmYes(page) {
  await page.waitForTimeout(500);
  await page.getByRole('button', { name: /^(Agree|Yes|Confirm|OK)$/i }).first().click();
  await page.waitForTimeout(800);
}

/* ------------------------------------------------------- the money-maker */

/**
 * Dump the hidden inputs a Vue panel will post. Read these before every save:
 * `undefined` in a key, or two entries with the same name, is a bug.
 */
export async function hiddenFields(page, prefix) {
  return page.evaluate(p => [...document.querySelectorAll(`input[type=hidden][name^="${p}"]`)]
    .map(e => ({ name: e.name, value: e.value })), prefix);
}

export function findHiddenFieldBugs(fields) {
  const names = fields.map(f => f.name);
  return {
    undefinedKeys: names.filter(n => n.includes('[undefined]')),
    duplicates: [...new Set(names.filter((n, i) => names.indexOf(n) !== i))],
    booleanStrings: fields.filter(f => f.value === 'true' || f.value === 'false'),
  };
}

/* -------------------------------------------------------------- storefront */

export async function clickAddToCart(page) {
  const r = await page.evaluate(() => {
    const b = [...document.querySelectorAll('button')]
      .find(b => /add to cart/i.test(b.innerText) && !b.disabled);
    if (!b) return 'not-found-or-disabled';
    b.scrollIntoView({ block: 'center' });
    b.click();
    return 'clicked';
  });
  await page.waitForTimeout(3000);
  return r;
}

/** Radio/checkbox inputs are visually hidden behind peer labels; a real click misses them. */
export async function setChoice(page, name, value) {
  return page.evaluate(([n, v]) => {
    const el = [...document.querySelectorAll(`input[name="${n}"]`)].find(i => i.value === v);
    if (!el) return 'missing';
    el.click();
    return 'ok';
  }, [name, value]);
}

/** Bypass client validation: post from inside the page so the session and CSRF token come along. */
export async function apiPost(page, route, entries) {
  return page.evaluate(async ([r, ent]) => {
    const token = document.querySelector('input[name="_token"]')?.value
               || document.querySelector('meta[name="csrf-token"]')?.content;
    const fd = new FormData();
    fd.append('_token', token);
    for (const [k, v] of ent) fd.append(k, v);
    const res = await fetch(r, {
      method: 'POST',
      body: fd,
      headers: { 'X-Requested-With': 'XMLHttpRequest', Accept: 'application/json' },
    });
    const text = await res.text();
    let parsed = null;
    try { parsed = JSON.parse(text); } catch {}
    return { status: res.status, message: parsed?.message, body: text.slice(0, 400) };
  }, [route, entries]);
}
