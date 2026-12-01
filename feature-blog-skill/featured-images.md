# Featured Images

The featured image is the post's card on the bagisto.com blog listing and its og:image when shared. Every post needs a light and a dark one, 2544×1600 (1272×800 at 2x).

## The Brand Stays, the Composition Changes

A featured image that keeps the last post's layout and swaps only the words reads as a template. The user's review of the second post (13 Nov 2026): "looks like content changed but image and text pattern is same".

**Fixed in every featured image**, taken from `featured-image-example.html`:

- **The Bagisto logo**, the inline SVG recoloured through `--logo-bag` and `--logo-ink`, with a divider and a short label: a release ("Bagisto 2.5"), "Developer Guide", "Security".
- **The palettes.** Light: ground `#f6f7fa`, ink `#0a0f2c`, accent `#0041ff`. Dark: ground `#0a1238`, ink `#ffffff`, accent `#8fa8ff`.
- **Inter**, with the display cut (`font-variation-settings: 'opsz' 32`) and tight tracking on the headline.
- **A two-tone headline**: one part in ink, one in the accent.

**New for every post**: where the headline sits and how many lines it takes, whether there is a pill, a subtitle or neither, the visual, and the texture behind it.

## Layout Menu

Pick one that differs from the `Featured layout` of the last two rows in `registry.md`:

- **Card on grid** — text column on the left, one feature card on the right, over a grid (EU Omnibus).
- **Split panel** — text on the light half, a brand-blue diagonal panel carrying cards or a flow (the S3 Storage post).
- **Centered headline over a window** — headline centred at the top, a wide app or request window rising from the bottom edge (Generative AI prompt injection).
- **Code window** — one large editor showing the snippet that matters, with the headline beside or above it.
- **Before and after** — two panels side by side, the old way muted and the new way in colour.
- **Big number** — the one figure the post is about (30 days, 8 providers, 23 locales) as the visual.
- **Device frame** — a browser or phone frame holding a real screenshot of the feature.
- **Flow strip** — three or four steps across the full width, joined by arrows.
- **Icon cluster** — a few large feature icons around a centred headline, with no card.

Another layout is fine when the post calls for it. The only rule is that it is not either of the last two.

Vary the texture as well (grid, dots, a soft glow, a diagonal, plain ground), and do not repeat the in-post hero's composition: the featured image and the first image of the post are seen together.

## Building and Checking

1. Write `raw/featured.html` for the post. Copy only the logo SVG and the palette variables from `featured-image-example.html`; build the rest fresh.
2. Shoot both variants with `shoot.cjs`, the light one plain and the dark one with `#dark`.
3. Open both PNGs. Nothing clips or overflows, no area sits empty, and the dark variant reads as well as the light one.
4. Record the layout in the post's `registry.md` row when it goes live.
