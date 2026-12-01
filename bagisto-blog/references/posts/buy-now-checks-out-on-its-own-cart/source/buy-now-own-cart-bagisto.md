<!--
Post title: Rethinking Buy Now: Why It Checks Out on Its Own Cart
SEO title: Buy Now in Bagisto 2.5.1: Checkout on Its Own Cart
Slug: buy-now-checks-out-on-its-own-cart
Meta description: Bagisto 2.5.1 runs every Buy Now checkout on its own cart, so shoppers keep the products already in their cart. See how the design works.
Focus keyphrase: Buy Now
Featured image: featured-images/buy-now-own-cart-bagisto-featured-light.png (dark variant beside it)
Featured image alt: Buy Now in Bagisto before and after 2.5.1, where the old flow emptied the cart and the new flow checks out on a separate cart.
Tags (as planned): bagisto, Laravel, open source ecommerce platform, Buy Now, Checkout
Category: bagisto

Code explanations (the site's Explain Code button, one per code block, in order):
1. The middleware decodes the buy_now token and points the current request at that Buy Now cart when the visitor owns it.
2. Stripe's routes carry the cart.buy_now middleware, so the trip to Stripe and back resolves the same Buy Now cart.
3. After every order, Bagisto removes the bought quantity from the shopper's cart when the order came from a Buy Now cart.
4. The gateway still refuses an abandoned cart, but lets an inactive Buy Now cart through so the payment becomes an order.
5. Run the migrations after upgrading to Bagisto 2.5.1 to add the is_buy_now column that marks each Buy Now cart.

Shape: Deep-dive, an engineering story about one design change (old flow, the design, the request path, the edge cases, gateways).
Opener: mini-story (a shopper with two products clicks Buy Now on a third).
Furniture: before-and-after comparison table, five code blocks, H2 only, get-started list as the end CTA. No checklist, no quote.
Featured layout: Before and after.
Every paragraph and list item is at most 150 characters, spaces included.

Link plan (one per section, top to bottom):
1. Opening → https://bagisto.com/en/ on "Bagisto" (internal, bagisto.com)
2. What Buy Now did before 2.5.1 → https://bagisto.com/en/bagisto-v2-5-1-release-note/ (internal, bagisto.com)
3. Why the cart deserves protection → https://baymard.com/lists/cart-abandonment-rate (outbound, authority)
4. Two carts for every Buy Now → https://github.com/bagisto/bagisto/blob/2.5/UPGRADE.md (GitHub)
5. How a Buy Now checkout finds its cart → https://laravel.com/docs/13.x/encryption (outbound, authority)
6. Payment gateways carry the token → https://laravel.com/docs/13.x/middleware#middleware-aliases (outbound, authority)
7. Completing or abandoning → https://laravel.com/docs/13.x/events#event-subscribers (outbound, authority)
8. Custom payment gateways → https://devdocs.bagisto.com/payment-method-development/getting-started.html (subdomain)
9. Enable Buy Now → none (screenshot section)
10. Get started → https://bagisto.com/en/extensions/ (internal, bagisto.com)

Image plan (raw → framed):
- raw/banner.html → raw/shot-banner.png → images/buy-now-own-cart-bagisto.png (in-post hero, the Buy Now lifecycle)
- raw/shot-checkout.png → images/buy-now-checkout-with-one-product-bagisto.png
- raw/shot-cart.png → images/cart-keeps-products-after-buy-now-bagisto.png
- raw/shot-setting.png → images/buy-now-setting-in-bagisto-admin.png
- raw/shot-product-page.png → images/product-page-with-buy-now-button-bagisto.png

Verified against the 2.5 branch on 16 Nov 2026: Cart::createBuyNowCart(), useBuyNowCart(), buyNowToken(),
parseBuyNowToken(), removeBuyNowItemsFromBasket(); ResolveBuyNowCart in the shop middleware group and aliased
cart.buy_now; the checkout.order.save.after listener; the is_buy_now migration; the Stripe route group; the
gateway check; catalog.products.product_view_page.buy_now_button_display ("Allow customers to directly buy
products", no default, so disabled); v2.5.1 released 6 November 2026; v2.4.9 and v2.5.0 called deActivateCart().
-->

# Rethinking Buy Now: Why It Checks Out on Its Own Cart

**A Buy Now click used to cost shoppers the cart they had built. Since Bagisto 2.5.1, every Buy Now checks out on a cart of its own.**

A shopper has two products in the cart. On a third product page, they click **Buy Now** to order that one product right away.

![The Buy Now lifecycle in Bagisto 2.5.1, from the click through a separate cart and checkout to the placed order.](images/buy-now-own-cart-bagisto.png)

Before Bagisto 2.5.1, that click cost the shopper the other two products. The cart they had built became unreachable.

[Bagisto](https://bagisto.com/en/) now runs every Buy Now checkout on a separate cart. The shopper's own cart keeps everything it held.

This post explains the old behavior, the design that replaced it, and what the change means for custom payment gateways.

## What Buy Now Did Before Bagisto 2.5.1

Up to Bagisto 2.5.0, a Buy Now click deactivated the shopper's cart. Bagisto then started a new cart for the single product.

Nothing reactivated the old cart afterwards. Bagisto loads a signed-in customer's cart only while that cart is active.

A guest also lost the session key that pointed to the old cart, so the guest's products disappeared with it.

The shopper lost the cart in every case. It made no difference whether they paid, canceled at the payment gateway, or closed the tab.

Two Buy Now tabs also shared the one active cart. The second click replaced the product in the first tab's checkout.

The [Bagisto 2.5.1 release](https://bagisto.com/en/bagisto-v2-5-1-release-note/) on November 6, 2026 replaced this behavior.

## Why the Shopper's Cart Deserves Protection

Many shoppers treat the cart as a list of products to buy later, not as a checkout queue.

[Baymard Institute](https://baymard.com/lists/cart-abandonment-rate) found that 42% of US online shoppers have left a cart because they were just browsing.

Baymard also names saving items for later among the ordinary ways shoppers use a cart.

A Buy Now that empties the cart hurts exactly these shoppers. They come back to an empty cart and have to find each product again.

## Two Carts for Every Buy Now

Bagisto now keeps the shopper's cart as the one active cart. Each Buy Now gets a separate cart that holds only the product the shopper is buying.

That separate cart carries an `is_buy_now` flag and stays inactive, so it never takes the place of the shopper's cart.

Bagisto also adds the same product to the shopper's cart. This mirror keeps an unfinished Buy Now in the cart instead of losing it.

When the order completes, Bagisto takes the product back out of the shopper's cart. The cart then looks the way it did before the click.

| What the shopper does | Before Bagisto 2.5.1 | Since Bagisto 2.5.1 |
|---|---|---|
| Completes the Buy Now | Loses the cart | Keeps the cart as it was |
| Cancels at the payment gateway | Loses the cart | Keeps the cart, with the product added |
| Closes the checkout tab | Loses the cart | Keeps the cart, with the product added |
| Opens two Buy Now tabs | The second tab replaces the first | Each tab checks out on its own cart |

The shopper below had two products in the cart before clicking **Buy Now** on a watch. The checkout's **Cart Summary** lists only the watch.

![Bagisto checkout after a Buy Now, where the Cart Summary lists only the smart fitness watch the shopper is buying.](images/buy-now-checkout-with-one-product-bagisto.png)

The shopper's cart keeps the two earlier products and the mirrored watch, ready for a later checkout.

![The Bagisto cart page after an unfinished Buy Now, still holding both earlier products and the mirrored watch.](images/cart-keeps-products-after-buy-now-bagisto.png)

The [2.5.1 upgrade guide](https://github.com/bagisto/bagisto/blob/2.5/UPGRADE.md) lists every method this design added to the `Cart` class.

## How a Buy Now Checkout Finds Its Cart

The Buy Now click sends the shopper to checkout with a `buy_now` parameter in the URL.

The parameter holds an encrypted token, not the cart ID. Bagisto encrypts the ID through Laravel's [encryption service](https://laravel.com/docs/13.x/encryption).

A tampered token fails to decrypt, and the sequential cart ID never appears in a URL.

The `ResolveBuyNowCart` middleware reads the token on every storefront request:

```php
if ($token = $request->input('buy_now')) {
    if ($cartId = Cart::parseBuyNowToken($token)) {
        Cart::useBuyNowCart($cartId);
    }
}
```

The `useBuyNowCart()` method checks ownership first.

A guest owns the Buy Now carts their own session created. A customer owns the Buy Now carts that carry their customer ID.

The method switches the cart for that one request only. The session still points to the shopper's own cart.

The checkout page adds the token to every request it sends. The address, shipping, and payment steps all act on the Buy Now cart.

## Payment Gateways Carry the Buy Now Token

A redirect gateway sends the shopper to another site and back. Every leg of that trip has to find the same Buy Now cart.

Bagisto registers the middleware under the `cart.buy_now` alias, and every payment gateway's route group now carries it:

```php
Route::controller(StripeController::class)
    ->middleware(['web', 'cart.buy_now'])
    ->prefix('stripe')
    ->group(function () {
        Route::get('redirect', 'redirect')->name('stripe.standard.redirect');

        Route::get('success', 'success')->name('stripe.payment.success');

        Route::get('cancel', 'cancel')->name('stripe.payment.cancel');
    });
```

A [middleware alias](https://laravel.com/docs/13.x/middleware#middleware-aliases) lets each gateway opt in with one word in its route group.

Bagisto appends the token to the gateway's redirect URL. The shopper then returns to the same Buy Now cart.

Stripe, PayPal, PayU, PayGlocal, and PhonePe used to refuse an inactive cart. They now accept one when it is a Buy Now cart.

## Completing or Abandoning a Buy Now

When an order completes, an [event listener](https://laravel.com/docs/13.x/events#event-subscribers) on `checkout.order.save.after` takes the bought quantity out of the shopper's cart:

```php
public function onOrderPlaced($order): void
{
    Cart::removeBuyNowItemsFromBasket($order->cart_id);
}
```

The listener ignores orders from an ordinary cart. Only a Buy Now order changes the shopper's cart.

An abandoned Buy Now needs no cleanup. The product already sits in the shopper's cart, ready for a later checkout.

Pressing **Back** after a completed Buy Now does not reopen the checkout. Bagisto sends the shopper to the order's success page instead.

Submitting the same Buy Now twice does not create a second order. Bagisto returns the order the Buy Now cart already has.

A guest who signs in during a Buy Now keeps it. Bagisto hands the guest's Buy Now carts to the customer account at sign-in.

One case still leaves the product behind. A guest who pays on a redirect gateway and never returns keeps the mirrored product.

Only the gateway webhook places that order, and the webhook has no guest session to find the cart with.

## What Custom Payment Gateways Need for Buy Now

A custom payment gateway needs up to three changes to support Buy Now checkout.

First, add the `cart.buy_now` alias to the gateway's route group, the same way the Stripe routes above do.

Second, if the gateway refuses inactive carts before it places an order, let a Buy Now cart through:

```php
if (
    ! $cart
    || (
        ! $cart->is_active
        && ! $cart->is_buy_now
    )
) {
    return null;
}
```

Third, if the gateway's return URL carries no reference to the cart, append the `buy_now` token to it. Razorpay and PayPal Standard do this.

The [payment method guide](https://devdocs.bagisto.com/payment-method-development/getting-started.html) covers the rest of a gateway package.

## Enable Buy Now for Your Store

Bagisto ships with Buy Now disabled. Go to **Configure** > **Catalog** > **Products** and find **Product view page configuration**.

Enable **Allow customers to directly buy products**, then click **Save Configuration**.

![The Product view page configuration in the Bagisto admin, with Allow customers to directly buy products enabled.](images/buy-now-setting-in-bagisto-admin.png)

The **Buy Now** button then appears beside **Add To Cart** on every product page.

![A Bagisto product page showing the Buy Now button next to Add To Cart.](images/product-page-with-buy-now-button-bagisto.png)

## Get Started with Buy Now in Bagisto 2.5.1

1. **Upgrade to Bagisto 2.5.1** and run the migrations, which add the `is_buy_now` column to the `cart` table.
2. **Enable Buy Now** under **Configure** > **Catalog** > **Products**.
3. **Check your payment gateways.** Ask the vendor of any gateway from the [Bagisto extensions](https://bagisto.com/en/extensions/) store about `cart.buy_now`.
4. **Test a Buy Now** with products already in the cart, then open the cart to confirm it kept them.

```bash
php artisan migrate
```

With Buy Now on its own cart, shoppers can buy one product right away and still find the rest of their cart waiting.
