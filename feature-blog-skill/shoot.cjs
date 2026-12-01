// Usage: PW=<path to a playwright package> node shoot.cjs <page.html>[#dark] <out.png> [width] [height]
// Screenshots a local HTML page at 2x once its web fonts have loaded. Defaults to the
// featured-image size, 1272x800 (a 2544x1600 PNG); pass 1600 840 for the in-post banner.
// PW: any installed copy works, e.g. $(readlink -f <bagisto>/packages/Webkul/Shop/node_modules/playwright).
const path = require('path');
const { chromium } = require(process.env.PW || 'playwright');

(async () => {
  const [src, out, width = '1272', height = '800'] = process.argv.slice(2);

  if (!src || !out) {
    console.error('Usage: node shoot.cjs <page.html>[#dark] <out.png> [width] [height]');
    process.exit(1);
  }

  const [file, hash] = src.split('#');
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: +width, height: +height }, deviceScaleFactor: 2 });

  await page.goto('file://' + path.resolve(file) + (hash ? '#' + hash : ''));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(300);
  await page.screenshot({ path: out });
  await browser.close();

  console.log(out);
})();
