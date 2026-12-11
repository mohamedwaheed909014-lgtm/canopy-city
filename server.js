require("dotenv").config();
const path = require("path");
const express = require("express");
const Stripe = require("stripe");
const { createStore } = require("./storage");

const PORT = process.env.PORT || 8765;
// Only a secret key (sk_test_ / sk_live_, or a restricted rk_ key) can create payments.
// A publishable key (pk_) is a common mix-up, so catch it with a clear message.
const SECRET = (process.env.STRIPE_SECRET_KEY || "").trim();
let keyProblem = null;
if (!SECRET) keyProblem = "STRIPE_SECRET_KEY is empty. Put your secret key (sk_test_...) in .env.";
else if (SECRET.startsWith("pk_")) keyProblem = "STRIPE_SECRET_KEY is a publishable key (pk_...). Use the SECRET key (sk_test_... or sk_live_...) from https://dashboard.stripe.com/apikeys.";
else if (!/^(sk|rk)_(test|live)_/.test(SECRET)) keyProblem = "STRIPE_SECRET_KEY doesn't look like a Stripe secret key (it should start with sk_test_ or sk_live_).";
const stripe = keyProblem ? null : Stripe(SECRET);

// Plans, prices and trees come from the same JSON files the page shows,
// read here on the server so a visitor can't change a price in the browser.
// require() lets Vercel bundle these files with the function automatically.
const PLAN_DATA = require("./public/plans.json");
const CURRENCY = PLAN_DATA.currency;
const PLANS = Object.fromEntries(PLAN_DATA.plans.map((p) => [p.id, p]));
const TREES = Object.fromEntries(require("./public/trees.json").map((t) => [t.id, t]));
const AREAS = Object.fromEntries(require("./public/areas.js").hoods.map((h) => [h.id, h]));
const OTHER_AREA = { id: "other", name: { en: "Other area", ar: "منطقة أخرى" } };
const piastres = (egp) => Math.round(egp * 100);
const both = (o) => `${o.en} — ${o.ar}`;

// Pricing:
// - each tree costs its sapling price (trees.json),
// - one service fee per ORDER (not per tree), 200–300 EGP by order size (plans.json),
// - trees inside the home add ONE monthly care subscription per home, 200–300 EGP by number of trees.
const MAX_ORDER_TREES = PLAN_DATA.max_trees_per_order || 30;
const MAX_CART_LINES = 12;
const treePrice = (tree) => tree.sapling_egp;
const serviceFee = (n) => PLAN_DATA.service_fee.find((t) => t.max_trees == null || n <= t.max_trees).egp;
// One monthly amount for the whole home (not per tree), 200–300 EGP by number of home trees.
const monthlyCare = (trees) => PLAN_DATA.care_fee.find((t) => t.max_trees == null || trees <= t.max_trees).egp;

// Cart items travel in Stripe metadata as "tree:qty:location,..." (well under Stripe's 500-char limit).
const packItems = (items) => items.map((i) => `${i.tree}:${i.qty}:${i.location}`).join(",");
const unpackItems = (s) => String(s || "").split(",").filter(Boolean).map((x) => {
  const [tree, qty, location] = x.split(":");
  return { tree, qty: Number(qty) || 0, location };
});

// Checks and merges a cart from the browser. Returns { items } or { error }.
function cleanCart(raw) {
  if (!Array.isArray(raw) || raw.length === 0) return { error: "Your cart is empty." };
  if (raw.length > MAX_CART_LINES) return { error: "Too many different items in the cart." };
  const merged = new Map();
  for (const it of raw) {
    const tree = TREES[it && it.tree];
    const plan = PLANS[it && it.location];
    const qty = Number(it && it.qty);
    if (!tree) return { error: "Unknown tree option." };
    if (!plan) return { error: "Unknown location." };
    if (!Number.isInteger(qty) || qty < 1 || qty > MAX_ORDER_TREES) return { error: "Invalid quantity." };
    const key = `${tree.id}:${plan.id}`;
    const prev = merged.get(key);
    merged.set(key, { tree: tree.id, location: plan.id, qty: (prev ? prev.qty : 0) + qty });
  }
  const items = [...merged.values()];
  const total = items.reduce((n, i) => n + i.qty, 0);
  if (total > MAX_ORDER_TREES) return { error: `At most ${MAX_ORDER_TREES} trees per order.` };
  return { items, total };
}

// Checks the planting location from the cart. Returns { where } or { error }.
// where = { area, address, lat?, lng? }; the pin is optional and must be inside Egypt.
function cleanWhere(raw) {
  const w = raw || {};
  const area = AREAS[w.area] || (w.area === "other" ? OTHER_AREA : null);
  if (!area) return { error: "Choose the area where we'll plant." };
  const address = typeof w.address === "string" ? w.address.replace(/\s+/g, " ").trim().slice(0, 200) : "";
  if (address.length < 5) return { error: "Type the full planting address." };
  const where = { area: area.id, address };
  const lat = Number(w.lat), lng = Number(w.lng);
  if (w.lat != null && w.lng != null && lat >= 22 && lat <= 32 && lng >= 24.5 && lng <= 37) {
    where.lat = lat.toFixed(5);
    where.lng = lng.toFixed(5);
  }
  return { where };
}
const areaName = (id) => (AREAS[id] || OTHER_AREA).name;
const mapLink = (lat, lng) => (lat && lng ? `https://www.google.com/maps?q=${lat},${lng}` : "");
// One line for Stripe and the records: "Fifth Settlement — التجمع الخامس: street, building".
const whereText = (w) => `${both(areaName(w.area))}: ${w.address}`;

// Builds the Stripe Checkout parameters for a cart, or returns { error }.
function buildCheckout(body, base) {
  const { items: rawItems, dedication, lang, where: rawWhere } = body || {};
  const { items, total, error } = cleanCart(rawItems);
  if (error) return { error };
  const { where, error: whereError } = cleanWhere(rawWhere);
  if (whereError) return { error: whereError };
  const place = whereText(where);
  const note = typeof dedication === "string" ? dedication.trim().slice(0, 60) : "";
  const homeTrees = items.filter((i) => PLANS[i.location].care).reduce((n, i) => n + i.qty, 0);

  const lineItems = items.map((i) => {
    const tree = TREES[i.tree], plan = PLANS[i.location];
    return {
      quantity: i.qty,
      price_data: {
        currency: CURRENCY,
        unit_amount: piastres(treePrice(tree)),
        product_data: {
          name: `${both(tree.name)} · ${both(plan.name)}`,
          description: plan.care ? "Sapling, with monthly care · الشتلة، مع رعاية شهرية" : "Sapling, planting only · الشتلة، زراعة فقط",
        },
      },
    };
  });
  lineItems.push({
    quantity: 1,
    price_data: {
      currency: CURRENCY,
      unit_amount: piastres(serviceFee(total)),
      product_data: {
        name: "Planting service, whole order — خدمة الزراعة للطلب كله",
        description: `${total} ${total === 1 ? "tree" : "trees"} at ${place} · Visit, labour, soil, fertilizer and tree guards · الزيارة والعمالة والتربة والسماد والحماية`,
      },
    },
  });
  if (homeTrees > 0) {
    lineItems.push({
      quantity: 1,
      price_data: {
        currency: CURRENCY,
        unit_amount: piastres(monthlyCare(homeTrees)),
        recurring: { interval: "month" },
        product_data: {
          name: `Monthly care, ${homeTrees} home ${homeTrees === 1 ? "tree" : "trees"} — رعاية شهرية لـ ${homeTrees} شجرة في البيت`,
          description: "2 gardener visits a month, a photo after every visit, survival guarantee. Cancel any time · زيارتا جنايني شهريًا وصورة بعد كل زيارة وضمان بقاء، وتقدر تلغي في أي وقت",
        },
      },
    });
  }

  const metadata = {
    items: packItems(items), trees: String(total), home_trees: String(homeTrees), dedication: note,
    // Where to plant: shown on the payment in the Stripe Dashboard and saved with the order.
    area: where.area, area_name: both(areaName(where.area)), address: where.address,
    ...(where.lat ? { lat: where.lat, lng: where.lng, map: mapLink(where.lat, where.lng) } : {}),
  };
  const description = `Fasilty: ${total} ${total === 1 ? "tree" : "trees"} at ${place}`.slice(0, 500);
  const params = {
    mode: homeTrees > 0 ? "subscription" : "payment",
    // Cards (Visa / Mastercard) work in EGP; naming them avoids "no valid payment method types".
    payment_method_types: ["card"],
    line_items: lineItems,
    metadata,
    // The street bundle (15% off) is a promotion code created in the Stripe Dashboard.
    allow_promotion_codes: true,
    // We need to know where to plant and how to reach the household on WhatsApp.
    // The planting address comes from the cart; Stripe collects the phone for WhatsApp.
    phone_number_collection: { enabled: true },
    custom_text: { submit: { message: `📍 ${place}`.slice(0, 1200) } },
    locale: lang === "en" ? "en" : "auto", // Stripe Checkout has no Arabic yet
    success_url: `${base}/success.html?session_id={CHECKOUT_SESSION_ID}`,
    cancel_url: `${base}/?canceled=1#trees`,
  };
  if (homeTrees > 0) params.subscription_data = { metadata, description };
  else { params.submit_type = "book"; params.payment_intent_data = { metadata, description }; }
  return { params };
}

// ---------- Records ----------
// Saved through storage.js: Upstash Redis on Vercel, JSON-lines files locally.
const store = createStore(__dirname);
// Returns false if this id was already saved, so Stripe's retries don't create duplicates.
const record = (entry) => store.recordOnce({ ...entry, recorded_at: new Date().toISOString() });

function recordOrder(session) {
  const m = session.metadata || {};
  const c = session.customer_details || {};
  // Newer Stripe API versions moved shipping details; accept both shapes.
  const ship = (session.collected_information && session.collected_information.shipping_details) || session.shipping_details || {};
  return record({
    type: "order",
    id: session.id,
    items: unpackItems(m.items).map((i) => ({ ...i, tree_name: TREES[i.tree] ? TREES[i.tree].name.en : i.tree })),
    trees: Number(m.trees) || 0,
    home_trees: Number(m.home_trees) || 0,
    tag_name: m.dedication || "",
    amount_total: session.amount_total, // piastres
    currency: session.currency,
    subscription: session.subscription || null,
    customer: session.customer || null,
    name: c.name || null,
    email: c.email || null,
    phone: c.phone || null,
    area: m.area || null,
    area_name: m.area ? areaName(m.area).en : null,
    address: m.address || null,
    lat: m.lat ? Number(m.lat) : null,
    lng: m.lng ? Number(m.lng) : null,
    map: m.map || null,
    stripe_address: ship.address || null, // older orders, from Stripe's address form
    livemode: session.livemode,
  });
}

// ---------- Volunteer planting events ----------
// Event details live in events.json; sign-ups are saved through storage.js.
const MAX_PEOPLE = 5;
const EG_MOBILE = /^(?:\+20|0020|0)?1[0125]\d{8}$/;
const normalizePhone = (s) => String(s || "")
  .replace(/[٠-٩]/g, (d) => "٠١٢٣٤٥٦٧٨٩".indexOf(d))
  .replace(/[\s()-]/g, "");
// Store every number the same way (+201xxxxxxxxx) so duplicates are caught.
const canonicalPhone = (p) => "+20" + p.replace(/^(\+20|0020|0)/, "");

const loadEvents = () => require("./events.json");

function nextEvent(now = new Date()) {
  return loadEvents()
    .filter((e) => new Date(e.end) > now)
    .sort((a, b) => new Date(a.start) - new Date(b.start))[0] || null;
}
async function publicEvent(e) {
  const taken = await store.volunteerCount(e.id);
  return { ...e, spots_left: Math.max(0, e.capacity - taken), registered: taken };
}

const app = express();
// Behind Vercel's proxy: trust X-Forwarded-Proto so return URLs use https.
app.set("trust proxy", true);

// Stripe webhook. Needs the raw body to check the signature, so it's registered
// before express.json().
app.post("/api/stripe-webhook", express.raw({ type: "application/json" }), async (req, res) => {
  const secret = process.env.STRIPE_WEBHOOK_SECRET;
  if (!stripe || !secret) return res.status(503).send("Webhook not configured");

  let event;
  try {
    event = stripe.webhooks.constructEvent(req.body, req.headers["stripe-signature"], secret);
  } catch (err) {
    console.warn("Rejected webhook:", err.message);
    return res.status(400).send("Invalid signature");
  }

  const obj = event.data.object;
  try {
  switch (event.type) {
    case "checkout.session.completed":
      // Card payments are paid by now; delayed methods arrive with async_payment_succeeded.
      if (obj.payment_status === "paid" && await recordOrder(obj)) console.log(`Recorded order ${obj.id} (${obj.metadata && obj.metadata.trees} trees)`);
      break;
    case "checkout.session.async_payment_succeeded":
      if (await recordOrder(obj)) console.log(`Recorded delayed payment ${obj.id}`);
      break;
    case "checkout.session.async_payment_failed":
      console.warn(`Delayed payment failed for ${obj.id}`);
      break;
    case "invoice.paid":
      // The first invoice is covered by the checkout record; this catches each monthly care payment after it.
      if (obj.billing_reason === "subscription_cycle" && await record({
        type: "renewal", id: obj.id, subscription: obj.subscription, customer: obj.customer,
        email: obj.customer_email, amount_paid: obj.amount_paid, currency: obj.currency, livemode: obj.livemode,
      })) console.log(`Recorded monthly care payment ${obj.id}`);
      break;
    case "invoice.payment_failed":
      console.warn(`Monthly care payment failed: ${obj.id} (subscription ${obj.subscription})`);
      break;
    case "customer.subscription.deleted":
      if (await record({ type: "canceled", id: event.id, subscription: obj.id, customer: obj.customer, livemode: obj.livemode })) {
        console.log(`Care subscription canceled: ${obj.id}`);
      }
      break;
  }
  } catch (err) {
    console.error("Couldn't save webhook event:", err.message);
    return res.status(500).send("Storage error"); // Stripe retries
  }
  res.json({ received: true });
});

app.use(express.json({ limit: "10kb" }));

app.post("/api/checkout", async (req, res) => {
  if (!stripe) return res.status(503).json({ error: "Payments aren't set up yet." });
  const base = process.env.PUBLIC_URL || `${req.protocol}://${req.get("host")}`;
  const { params, error } = buildCheckout(req.body, base);
  if (error) return res.status(400).json({ error });
  try {
    const session = await stripe.checkout.sessions.create(params);
    res.json({ url: session.url });
  } catch (err) {
    console.error("Stripe error:", err.message);
    res.status(502).json({ error: "Couldn't start checkout. Please try again." });
  }
});

// Lets the thank-you page show what was bought.
app.get("/api/session/:id", async (req, res) => {
  if (!stripe) return res.status(503).json({ error: "Payments aren't set up." });
  try {
    const s = await stripe.checkout.sessions.retrieve(req.params.id);
    const items = unpackItems(s.metadata.items).filter((i) => TREES[i.tree] && PLANS[i.location]);
    const homeTrees = Number(s.metadata.home_trees) || 0;
    res.json({
      paid: s.payment_status === "paid",
      items: items.map((i) => ({ tree: TREES[i.tree].name, location: PLANS[i.location].name, qty: i.qty })),
      trees: Number(s.metadata.trees) || 0,
      tag: s.metadata.dedication || "",
      where: s.metadata.area ? { area: areaName(s.metadata.area), address: s.metadata.address || "", map: s.metadata.map || null } : null,
      total: s.amount_total,
      currency: s.currency,
      monthly: homeTrees > 0 ? piastres(monthlyCare(homeTrees)) : null,
    });
  } catch {
    res.status(404).json({ error: "Session not found." });
  }
});

// The next volunteer planting day, with spots left.
app.get("/api/events/next", async (req, res) => {
  const e = nextEvent();
  res.json(e ? await publicEvent(e) : null);
});

// Volunteer sign-up for a planting day.
app.post("/api/events/:id/register", async (req, res) => {
  const e = loadEvents().find((x) => x.id === req.params.id);
  if (!e) return res.status(404).json({ error: "not_found" });
  if (new Date(e.end) <= new Date()) return res.status(410).json({ error: "past" });

  const { name, phone, people } = req.body || {};
  const cleanName = typeof name === "string" ? name.trim().slice(0, 80) : "";
  const p = normalizePhone(phone);
  const count = Number(people);
  if (!cleanName) return res.status(400).json({ error: "name" });
  if (!EG_MOBILE.test(p)) return res.status(400).json({ error: "phone" });
  if (!Number.isInteger(count) || count < 1 || count > MAX_PEOPLE) return res.status(400).json({ error: "people" });

  const entry = { event: e.id, name: cleanName, phone: canonicalPhone(p), people: count, registered_at: new Date().toISOString() };
  try {
    const result = await store.addVolunteer(entry, e.capacity);
    if (result !== "ok") return res.status(409).json({ error: result, ...(await publicEvent(e)) });
    console.log(`Volunteer sign-up: ${count} for ${e.id}`);
    res.json({ ok: true, ...(await publicEvent(e)) });
  } catch (err) {
    console.error("Couldn't save volunteer:", err.message);
    res.status(500).json({ error: "generic" });
  }
});

// Locally Express serves the site; on Vercel the public/ folder is served by the CDN.
app.use(express.static(path.join(__dirname, "public")));
app.use((req, res) => res.status(404).send("Not found"));

if (require.main === module) {
  app.listen(PORT, () => {
    console.log(`Fasilty running at http://localhost:${PORT} (storage: ${store.kind})`);
    if (keyProblem) console.warn(`Checkout is OFF: ${keyProblem}`);
    else console.log(SECRET.includes("_live_") ? "Stripe: LIVE mode, real cards will be charged." : "Stripe: test mode.");
    if (!process.env.STRIPE_WEBHOOK_SECRET) console.warn("Webhook is OFF: STRIPE_WEBHOOK_SECRET is empty, so orders won't be recorded.");
  });
}

// Vercel runs the exported Express app as a function.
module.exports = app;
module.exports.buildCheckout = buildCheckout;
