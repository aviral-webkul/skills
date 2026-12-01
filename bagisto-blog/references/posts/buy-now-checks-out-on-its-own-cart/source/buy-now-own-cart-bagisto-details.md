# Publishing Details: Rethinking Buy Now: Why It Checks Out on Its Own Cart

## Focus keyphrase

Buy Now

## SEO title

Buy Now in Bagisto 2.5.1: Checkout on Its Own Cart

## Slug

buy-now-checks-out-on-its-own-cart

## Meta description

Bagisto 2.5.1 runs every Buy Now checkout on its own cart, so shoppers keep the products already in their cart. See how the design works.

## Code Blocks Explanation

### Block 1: `if ($token = $request->input('buy_now')) {`

The middleware decodes the buy_now token and points the current request at that Buy Now cart when the visitor owns it.

### Block 2: `Route::controller(StripeController::class)`

Stripe's routes carry the cart.buy_now middleware, so the trip to Stripe and back resolves the same Buy Now cart.

### Block 3: `public function onOrderPlaced($order): void`

After every order, Bagisto removes the bought quantity from the shopper's cart when the order came from a Buy Now cart.

### Block 4: `if (`

The gateway still refuses an abandoned cart, but lets an inactive Buy Now cart through so the payment becomes an order.

### Block 5: `php artisan migrate`

Run the migrations after upgrading to Bagisto 2.5.1 to add the is_buy_now column that marks each Buy Now cart.
