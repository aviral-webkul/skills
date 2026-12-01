# Featured Images

The featured image is the post's card on the bagisto.com blog listing, its og:image when shared, and the hero image inside the post, right after the opening. Every post needs a light and a dark one, 2544×1600 (1272×800 at 2x); the light one goes in the post.

## The Brand Stays, the Composition Changes

A featured image that keeps the last post's layout and swaps only the words reads as a template. The user's review of the second post (13 Nov 2026): "looks like content changed but image and text pattern is same".

**Fixed in every featured image**, taken from [`assets/featured-image-example.html`](../assets/featured-image-example.html):

- **The Bagisto logo**, the inline SVG recoloured through `--logo-bag` and `--logo-ink`, with a divider and a short label: a release ("Bagisto v2.5"), "Developer Guide", "Security".
- **The palettes.** Light: ground `#f6f7fa`, ink `#0a0f2c`, accent `#0041ff`. Dark: ground `#0a1238`, ink `#ffffff`, accent `#8fa8ff`.
- **Inter**, with the display cut (`font-variation-settings: 'opsz' 32`) and tight tracking on the headline.
- **A two-tone headline**: one part in ink, one in the accent.

**New for every post**: where the headline sits and how many lines it takes, whether there is a pill, a subtitle or neither, the visual, and the texture behind it.

## What the Live Posts Used

Each live post's listing card is saved as `posts/<slug>/featured-card.*`. Look at the last two before drawing a new one.

| Post | Layout | Ground |
|---|---|---|
| Prompt injection (16 Nov) | Centered headline over a request window rising from the bottom edge | Dark, the variant WordPress shows |
| EU Omnibus (13 Nov) | Card on grid: text left, a price-history card right | Light grid |
| S3 Storage (11 Nov) | Split panel: text on the light half, flow cards on a blue diagonal | Light and brand blue |
| Visual Product Discovery (6 Nov) | Text left, a search-result card right | Dark with dots |
| Command Palette (3 Nov) | A plain admin screenshot, no brand layout | Screenshot |
| Agent Skills (30 Oct) | Text left, a stacked request, code and checks card right | Light, plain |

Text left with a card on the right carried three of these six. Reach for it last.

## Layout Menu

Pick one that differs from the `Featured layout` of the last two rows in [registry.md](registry.md):

- **Card on grid**: a text column on the left, one feature card on the right, over a grid (EU Omnibus).
- **Split panel**: text on the light half, a brand-blue diagonal panel carrying cards or a flow (S3 Storage).
- **Centered headline over a window**: the headline centred at the top, a wide app or request window rising from the bottom edge (prompt injection).
- **Code window**: one large editor showing the snippet that matters, with the headline beside or above it.
- **Before and after**: two panels side by side, the old way muted and the new way in colour (drawn for the Buy Now post, not yet live).
- **Big number**: the one figure the post is about (30 days, 8 providers, 23 locales) as the visual.
- **Device frame**: a browser or phone frame holding a real screenshot of the feature.
- **Flow strip**: three or four steps across the full width, joined by arrows.
- **Icon cluster**: a few large feature icons around a centred headline, with no card.

Another layout is fine when the post calls for it. The only rule is that it is not either of the last two. A bare screenshot, as the Command Palette post used, drops the brand: frame it in a device instead.

Vary the texture as well (grid, dots, a soft glow, a diagonal, plain ground). The same image opens the post, so it has to read at the post's full width as well as on the 768px card.

## Building and Checking

1. Write `raw/featured.html` for the post. Copy only the logo SVG and the palette variables from [`assets/featured-image-example.html`](../assets/featured-image-example.html); build the rest fresh. The `source/raw/featured.html` files under `posts/` show finished ones.
2. Shoot both variants with `scripts/shoot.cjs`, the light one plain and the dark one with `#dark`.
3. Open both PNGs. Nothing clips or overflows, no area sits empty, and the dark variant reads as well as the light one.
4. Record the layout in the post's [registry.md](registry.md) row when it goes live.
