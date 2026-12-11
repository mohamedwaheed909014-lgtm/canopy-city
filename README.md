# Fasilty (فسيلتي)

Website for Fasilty: we plant the right tree in front of homes in New Cairo and keep it alive
with a named street gardener, a photo after every visit and a survival guarantee.
Arabic (right-to-left) by default, with an English toggle. Payments by Stripe Checkout.

## Run locally

```bash
npm install
# put your Stripe test SECRET key (sk_test_...) in .env
npm start                 # http://localhost:8765
```

Get test keys at https://dashboard.stripe.com/test/apikeys. Pay with the test card
`4242 4242 4242 4242`, any future expiry date and any CVC.

## Plans and payments

The page shows the prices and the server charges them from the same files, so they always match.
Restart the server after changing them.

Customers fill a **cart**: any trees, any quantities, each one marked *inside* or *outside* the
home (changeable in the cart). The cart is kept in the browser, so it survives a refresh, and
everything is paid in one Stripe Checkout.

The order total is calculated as follows:

- **Trees:** each tree costs its real market price, `sapling_egp` in `public/trees.json`, from EGP 80
  (casuarina) to EGP 2,000 (Barhi date palm offshoot). The prices come from the Shatlatkum nursery
  list (madmoon.net/prices, updated Sep 2026, still valid Nov 2026), and each tree's `price_source.url`
  links its listing. Doum palm and khaya have no current listing, so they are marked
  `price_source.estimate` and show "Estimated price" on the site. Re-check prices every few months.
- **Service fee:** charged **once per order, not per tree**, set in `service_fee` in `public/plans.json`.
  It's EGP 200 for up to 5 trees, EGP 250 for up to 10 and EGP 300 for more, and covers the visit,
  labour, soil, fertilizer and tree guards.
- **Monthly care:** applies only to trees inside the home, set in `care_fee`. It's **one amount per home, not per
  tree**: EGP 200 a month for up to 5 home trees, EGP 250 for up to 10, and EGP 300 for more. If the cart has any home trees, Checkout is a subscription
  and the first month is charged today. Otherwise it's a one-time payment.
- **Order limits:** at most 30 trees per order (`max_trees_per_order`) and 12 different cart lines.

**Planting location:** before paying, the cart asks for the **area** (one of the areas in `public/areas.js`, or "somewhere else"),
the **full address**, and optionally a **GPS pin** ("Pin my current location"). The server checks them and sends them
with the order: they appear in the payment description and metadata in the Stripe Dashboard (`area`, `area_name`,
`address`, `lat`, `lng`, `map`), above the pay button on the Stripe page, on the thank-you page and in the saved order.
Stripe Checkout collects the **phone number** (for WhatsApp).

## Volunteer planting days

The next planting day comes from `events.json` (date, place, capacity, trees, what to bring).
The site shows the next upcoming event, and volunteers sign up with name, mobile and number
of people (1–5). Sign-ups are saved to `data/volunteers.jsonl`. The server blocks duplicate phone
numbers and stops sign-ups when the event is full. To add the next event, add an entry to
`events.json`; past events are hidden automatically.

### Street bundle (15% off)

Checkout has a promotion-code box. In the Stripe Dashboard, go to **Product catalog → Coupons**,
create a **15% off** coupon, then add a promotion code such as `STREET90` and send it to streets
with 3 or more homes.

### Recording orders (webhook)

Stripe calls `POST /api/stripe-webhook`. Each event is checked against the signing secret, and
the server adds one line to `data/orders.jsonl`:

- `order`: trees, quantities, tag name, amount, name, email, phone, area, address and Google Maps pin link
- `renewal`: every monthly care payment after the first
- `canceled`: when a home care subscription ends

Retried events are skipped. Locally, run:

```bash
stripe listen --forward-to localhost:8765/api/stripe-webhook
```

and put the `whsec_...` it prints into `.env` as `STRIPE_WEBHOOK_SECRET`. In production, add the
endpoint in Stripe Dashboard → Developers → Webhooks with these events:
`checkout.session.completed`, `checkout.session.async_payment_succeeded`,
`checkout.session.async_payment_failed`, `invoice.paid`, `invoice.payment_failed`,
`customer.subscription.deleted`.

## Content

- **Trees:** `public/trees.json` (19 species). `fit: "home"` trees suit a sidewalk strip in front of a
  home. `fit: "space"` trees are confirmed at the site visit. Photos are in `public/images/trees/`, from
  Wikimedia Commons; their CC BY / CC BY-SA licenses require the credit shown on each card.
- **Areas:** the `hoods` list in `public/areas.js` (used by the page and by the server) has 40 areas of Greater Cairo in 4 regions (`REGIONS`),
  each with names, map coordinates (from OpenStreetMap) and `status: "open"` or `"soon"`. The map is a Google Maps satellite embed (no API key needed).
- **Languages:** Arabic text is in `public/index.html`, and English is in `public/i18n.js` under the
  same `data-i18n` keys.

## Before going live

- Use your live key (`sk_live_...`) and set `PUBLIC_URL` to your domain.
- Add the production webhook (above).
- `data/orders.jsonl` holds customer names, phones and addresses: back it up and keep it private.
  Hosts like Vercel, Netlify and Heroku don't keep files written at runtime, so there you'll need a database.
- `data/volunteers.jsonl` holds volunteers' names and phone numbers: keep it private too.
- The "Start with your street" form only shows a confirmation; it doesn't save or send the details yet.

## Deploying on Vercel

Live at **https://fasilty.vercel.app** (Vercel project `fasilty`).

- `server.js` exports the Express app, and Vercel runs it as a Node.js function for `/api/*`. Files in
  `public/` are served from Vercel's CDN.
- `.vercelignore` keeps `.env`, `.env.local` and `data/` from ever being uploaded.
- Secrets live in Vercel's environment variables, not in the code: `vercel env add NAME --environment production`.
  `STRIPE_SECRET_KEY` is set (Secret, Production).
- **Storage:** Vercel deletes files the app writes, so orders and volunteer sign-ups need Upstash
  Redis (see `storage.js`). Add it with:
  `vercel integration add upstash/upstash-kv --billing-plan free`
  That sets `KV_REST_API_URL` and `KV_REST_API_TOKEN`; then redeploy. You can see the saved data in the Upstash console.
- **Redeploy after changes:** `vercel deploy --prod`
