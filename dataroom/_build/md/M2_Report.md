---
title: "Fasilty — Software Architecture & Marketing Plan"
subtitle: "CSEN1096 · Milestone 2 · Deliverables 2.1, 2.2, 2.3"
author: "Mohamed Waheed, Founder & CEO"
---

# Changelog since Milestone 1

| Area | Change | Why |
|---|---|---|
| Payments | Moving from Stripe to **Paymob** (with Fawry and wallets) | Stripe does not offer full merchant accounts to Egypt-registered companies; customers want local methods (ADR-003) |
| Data | Moving orders from JSON files / Redis to **PostgreSQL** | Need relational data (homes, trees, visits, photos) and PDPL-grade access control (ADR-002) |
| Pricing | Care and service fee under review: the M1 price does not cover two visits with margin | Cost model below; final pricing in M3 |
| Evidence | Survey (30 respondents) and interviews **[EVIDENCE: state what changed, e.g. "inside the home" trees matter more than street trees]** | Customer discovery |
| Leads | The "Start with your street" form must save leads before the experiment | It only showed a confirmation (technical debt TD-1) |

# Part 1: Architecture & engineering decisions (2.1)

## 1.1 Architecture style: modular monolith

**Decision:** one Node.js/Express codebase deployed on Vercel, split into modules with clear boundaries
(catalogue & cart, orders & billing, scheduling & routes, visits & photos, B2B reports) and one
PostgreSQL database.

**Why:** the team is one founder plus one developer from month 7. Expected load is small: even 100,000
subscribers means about 200,000 visits a month and a few requests per second. Microservices would add
deployment, observability and data-consistency costs with no benefit at this stage. Module boundaries
keep the option to split out *scheduling & routes* later if it becomes heavy.

![Target architecture](../img/architecture.png){width=95%}

## 1.2 Build vs. buy: 3-year TCO

Assumptions: developer cost EGP 25,000 a month ≈ **EGP 1,200 per dev-day**; maintenance as dev-days
per year; USD 1 ≈ EGP 50. Card volume from the base-case model: gross billings ≈ EGP 22M over
years 1–3.

| Capability | Option | Year-1 build / setup | Run + maintenance (3 yrs) | Lock-in | **3-year TCO (EGP)** | Decision |
|---|---|---|---|---|---|---|
| **Payments & subscriptions** | Build: direct bank acquiring + own card vault | 60 dev-days = 72,000 + PCI-DSS assessment ~150,000/yr | 450,000 PCI + 3×10 dev-days 36,000 + bank MDR ~2% | Low | **≈ 560,000 + 2% MDR** | |
| | **Buy: Paymob** (2.75% + EGP 3) | 5 dev-days = 6,000 | Extra ~0.75% vs bank MDR on EGP 22M ≈ 165,000 + fixed fees in both | Medium (tokens portable on request) | **≈ 171,000 + 2% MDR equivalent** | **Buy** |
| **Authentication** (phone OTP) | Build: own OTP, sessions, rate limits | 15 dev-days = 18,000 | 3×5 dev-days = 18,000 + SMS (same either way) | None | **≈ 36,000** | |
| | **Buy: Supabase Auth** (bundled with the database plan) | 3 dev-days = 3,600 | Included in the DB plan (USD 25/mo, counted under the DB) | Medium | **≈ 3,600** | **Buy** |
| **Gardener scheduling & routing** | **Build: OR-Tools (open source) + Google Routes API** | 30 dev-days = 36,000 | 3×10 dev-days 36,000 + API ~2,500/mo × 36 = 90,000 | Low | **≈ 162,000** | **Build: core IP, drives route density** |
| | Buy: Routific (~USD 49/vehicle/mo, avg 8 vehicles) | 5 dev-days = 6,000 | USD 392/mo × 36 ≈ 705,000 | High | **≈ 711,000** | |
| **WhatsApp messaging** | **Build: direct Meta Cloud API** | 10 dev-days = 12,000 | 3×5 dev-days 18,000 + Meta message fees (same either way) | Medium (Meta) | **≈ 30,000** | **Build (thin)** |
| | Buy: a BSP (e.g. Twilio) | 3 dev-days = 3,600 | ~USD 0.005/message markup × 115k messages ≈ 29,000 + inbox seats ~60,000 | Medium | **≈ 93,000** | |

**Rule we follow:** buy commodity capabilities where a vendor carries regulatory burden (payments,
auth); build where the capability *is* the moat (route density → cost per visit).

## 1.3 Architecture Decision Records

**ADR-001: Modular monolith on Node.js/Express (Vercel)**

- *Context:* the existing site is Express + static files on Vercel; one developer; low load.
- *Decision:* keep one deployable unit and add modules with internal interfaces.
- *Alternatives:* microservices on AWS ECS (rejected: ops overhead for 1–2 engineers); a no-code
  stack (Bubble + Zapier) (rejected: weak scheduling logic, cost grows per task, no IP).
- *Consequences:* fast delivery and one deploy. We must enforce module boundaries in code review. We
  will revisit when the team has more than 5 engineers or routing jobs exceed serverless time limits.

**ADR-002: PostgreSQL (Supabase, EU-Frankfurt region) as system of record**

- *Context:* orders are appended to JSONL or Upstash Redis; the visit history (home → tree → visit →
  photo) is relational; PDPL requires access control and audit.
- *Decision:* a managed Postgres with row-level security, and Supabase Auth and Storage.
- *Alternatives:* keep Redis (rejected: no relational queries or reporting); MongoDB Atlas
  (rejected: relational data); a self-hosted Postgres in an Egyptian data centre (deferred: ops cost;
  revisit if the PDPL centre restricts cross-border transfers).
- *Consequences:* cross-border transfer of personal data out of Egypt needs a **PDPL cross-border
  transfer licence** (see 1.5). Vendor lock-in is low (standard Postgres; pg_dump export).

**ADR-003: Paymob as payment gateway (replacing Stripe)**

- *Context:* the MVP uses Stripe Checkout. Stripe does not onboard Egypt-registered merchants for
  standard payments, and Egyptian customers expect Meeza, wallets, Fawry cash and InstaPay.
- *Decision:* Paymob for cards (tokenised recurring), mobile wallets and Fawry reference codes.
- *Alternatives:* Fawry Pay only (fewer recurring options); Kashier (smaller); Stripe via a foreign
  entity (rejected: forex and tax complexity for an EGP business). See the mini-RFP in 1.6.
- *Consequences:* fees of 2.75% + EGP 3 on cards. We own the subscription logic (retries, dunning)
  because gateway recurring support is basic.

**ADR-004: WhatsApp as the primary customer channel, not a native app**

- *Context:* the ICP already uses WhatsApp for every service provider; app installs are costly.
- *Decision:* visit photos, reminders, payment links and support all go through the WhatsApp Cloud API.
  The web page shows the tree's history (QR tag link).
- *Alternatives:* a native iOS/Android app (rejected for MVP: install friction, 2× build cost); SMS
  (rejected: no photos, poor engagement).
- *Consequences:* platform risk on Meta pricing and policy (risk register R1). Conversation costs grow
  with subscribers, so we batch messages to one photo message per visit.

**ADR-005: Gardener app as a PWA**

- *Context:* gardeners use low-end Android phones with patchy data; they need a route list,
  check-in/out and photo upload.
- *Decision:* an offline-capable Progressive Web App with a GPS-stamped check-in and photo upload queue.
- *Alternatives:* native Android (rejected: Play Store review cycles, more cost); WhatsApp-only photos
  (current concierge MVP; no structured data).
- *Consequences:* photo time and GPS give proof of work for customers and B2B reports. iOS PWA limits
  don't matter, because gardeners get company Android phones.

**ADR-006: Build route planning on OR-Tools**

- *Context:* cost per visit is the main COGS driver (EGP 42 target).
- *Decision:* a nightly vehicle-routing job (Google OR-Tools) using Google Routes API travel times.
- *Alternatives:* manual sheet routing (current; doesn't scale beyond ~3 gardeners); Routific or
  Onfleet (TCO 4× higher, no IP).
- *Consequences:* about 30 dev-days. Route data becomes a proprietary asset.

## 1.4 Cloud cost model

USD 1 ≈ EGP 50. "Active users" = subscribed homes (each with ~2 visits and ~4 WhatsApp messages a month).

| Component (monthly) | 100 users | 10,000 users | 100,000 users |
|---|---|---|---|
| Hosting (Vercel Pro → AWS containers at 100k) | USD 20 | USD 100 | USD 800 |
| PostgreSQL (Supabase) incl. auth | USD 0–25 | USD 85 | USD 600 |
| Photo storage (0.5 MB × 2 photos/visit, cumulative) | USD 1 | USD 4 | USD 40 |
| WhatsApp messages (~4 utility messages/home at ~USD 0.0064) | USD 3 | USD 256 | USD 2,560 |
| Google Routes API (route optimisation) | USD 0 (free tier) | USD 10 | USD 100 |
| Monitoring & error tracking | USD 0 | USD 26 | USD 300 |
| **Total (USD)** | **≈ USD 50** | **≈ USD 480** | **≈ USD 4,400** |
| **Total (EGP)** | **≈ EGP 2,500** | **≈ EGP 24,000** | **≈ EGP 220,000** |
| **Cost per active user per month** | **EGP 25** | **EGP 2.4** | **EGP 2.2** |

The financial model uses a conservative **EGP 2,000 base + EGP 4 per active home**. **Main levers:**
(1) one batched WhatsApp message per visit, inside the free 24-hour service window where possible;
(2) compress photos to about 200 KB on the device; (3) move WhatsApp message pricing to a negotiated
BSP tier above 50k homes; (4) reserved instances when moving to AWS. Cloud is under 2% of the care
fee, so the margin depends on **gardener routes, not servers**.

## 1.5 Regulation and compliance

**Personal data we collect:** name, mobile number, email, home address, GPS pin, photos of the home
frontage and trees (may include people, cars or house numbers), payment status (card data stays with
Paymob, and we keep only a token), volunteers' names and phones, and B2B contact details.
**Storage:** PostgreSQL and object storage in the EU (Frankfurt). Back-ups are encrypted.

**Egypt's Personal Data Protection Law No. 151 of 2020** and its Executive Regulations (Ministerial
Decree No. 816 of 2025, in force since 1 Nov 2025, with full enforcement from 1 Nov 2026 after the
grace period):

| Obligation | Our measure |
|---|---|
| Licence/permit from the Personal Data Protection Centre (PDPC) for controllers and processors | Apply for the controller licence for our data volume tier; budgeted in "other opex" |
| Cross-border transfer licence (data stored in the EU) | Apply alongside the controller licence; keep a DPA with Supabase that mirrors PDPL safeguards |
| Lawful basis and explicit consent | Consent checkbox at checkout and in the volunteer form; separate opt-in for marketing |
| Data protection officer | The founder is DPO until the team reaches 10 people, then a named staff member |
| Data subject rights (access, correction, deletion) | WhatsApp/email request, answered within the legal deadline; "delete my data" admin tool |
| Breach notification (to the PDPC within 72 hours) | Incident runbook; Sentry and Supabase alerts |
| Photos | Gardeners photograph the tree only; faces and plates are blurred before B2B reports |
| Retention | Orders 5 years (tax); visit photos 3 years; volunteers 1 year after the event |

**Other rules:** Consumer Protection Law No. 181 of 2018 (clear prices, cancellation and refund
terms); VAT Law No. 67 of 2016 (register once turnover passes EGP 500k; prices shown VAT-inclusive;
ETA e-receipts/e-invoices); the Central Bank of Egypt's payment rules apply to Paymob, not to us,
because we hold no funds; district (hay) or compound permission for sidewalk planting.

## 1.6 Vendors and platform risk

**Mini-RFP: payment gateway** (weights × score 1–5)

| Criterion | Weight | Paymob | Fawry Pay | Kashier | Stripe (foreign entity) |
|---|---|---|---|---|---|
| Onboards an Egyptian OPC/LLC quickly | 25% | 5 | 4 | 4 | 1 |
| Local methods (Meeza, wallets, Fawry cash, InstaPay) | 20% | 5 | 4 | 4 | 1 |
| Card tokenisation for recurring care | 20% | 4 | 3 | 4 | 5 |
| Fees | 15% | 3 | 3 | 4 | 3 |
| Developer docs & sandbox | 10% | 4 | 3 | 3 | 5 |
| Settlement speed & support | 10% | 4 | 4 | 3 | 3 |
| **Weighted score** | | **4.30** | 3.55 | 3.80 | 2.70 |

**Contract terms we insist on:** a 99.9% monthly uptime SLA with service credits; settlement within
T+2; card tokens exportable to a new PCI-compliant gateway on exit; 60 days' notice of any fee change;
our data and customer lists remain our IP; no exclusivity.

**Platform risk register**

| # | Dependency | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|---|
| R1 | Meta / WhatsApp | Price rise or account ban | Medium | High | Follow template policy; keep SMS/email fallback; customer page via QR |
| R2 | Paymob | Outage or account freeze | Low | High | Fawry reference codes as a second rail; keep a Kashier account warm |
| R3 | Vercel / Supabase | Outage or price change | Low | Medium | Standard Node + Postgres, so a 1-day migration to AWS; daily dumps |
| R4 | Google Routes API | Price change | Low | Low | OR-Tools works with OSRM (open source) travel times |
| R5 | Nurseries (sapling supply) | Shortage or price spike in summer | Medium | Medium | 2+ nurseries per species; plant in the Oct–Mar season |
| R6 | Districts / compounds | Permit refused | Medium | Medium | Focus on inside-home trees; partner with compound management |

## 1.7 Technical debt policy

| ID | Shortcut taken for the MVP | Why acceptable now | Repay by |
|---|---|---|---|
| TD-1 | "Start with your street" form only shows a confirmation and doesn't save | Leads also come via WhatsApp | **Before the M2 experiment** (save to DB + alert) |
| TD-2 | Orders in JSONL / Redis, no relational model | < 50 orders | Month 4 (move to Postgres, ADR-002) |
| TD-3 | Manual routes in a shared sheet | 1–2 gardeners | Month 9 (OR-Tools job, ADR-006) |
| TD-4 | Photos sent manually from WhatsApp Business | < 50 homes | Month 6 (PWA upload + API sending) |
| TD-5 | No automated tests on checkout | One developer, small surface | Month 7, when the developer joins: tests for pricing and webhooks |
| TD-6 | Stripe in test mode | Experiment uses booking/deposit | Month 3 (Paymob live) |

**Policy:** every shortcut is logged here with a repayment trigger; 20% of each sprint goes to
repayment once the developer joins; nothing that touches payments or personal data stays as debt for
more than one quarter.

# Part 2: Go-to-market & marketing plan (2.2)

## 2.1 Positioning

> **For** busy homeowners in New Cairo's villas and townhouses **who** want trees in front of their home
> but have watched saplings die and can't manage a gardener, **Fasilty is** a tree planting and care
> service **that** keeps your tree alive with a named gardener, a photo after every visit and a survival
> guarantee. **Unlike** buying a sapling and relying on the doorman or an informal gardener, **we** are
> accountable for every tree and prove it after every visit.

**Core messages (Arabic first):**

1. «شجرة قدام بيتك… وإحنا نخليها عايشة» — *A tree in front of your home, and we keep it alive.*
2. «صورة بعد كل زيارة» — *A photo after every visit.* (proof, not promises)
3. «لو ماتت، بنزرع غيرها ببلاش» — *If it dies, we replant it free.*
4. «٣ بيوت في شارعك = ١٥٪ خصم» — *3 homes on your street = 15% off.*

## 2.2 Growth motion: hybrid

| | Households | Compounds & companies |
|---|---|---|
| Expected contract value | ~EGP 4,000 a year (care) + ~EGP 1,500 planting | ~EGP 180,000 a year |
| Who buys | The homeowner (often the spouse who runs the home) | Facility manager / ESG lead, with a board or committee |
| Adoption complexity | Low: a 5-minute checkout | Medium: site survey, proposal, contract |
| **Motion** | **Product- and community-led**: self-serve site + WhatsApp, community and referral loops | **Sales-led**: founder, then the B2B lead from month 10 |

## 2.3 Beachhead and launch sequencing

| Phase | When | Segment / area | Goal | Exit criterion |
|---|---|---|---|---|
| 1. Private beta | Months 1–3 | Villa/townhouse owners in **Al Rehab and Fifth Settlement** | 20 paying homes, 1 gardener route | ≥ 15 homes still paying in month 3; ≥ 10 visits per gardener-day |
| 2. Public launch | Months 4–9 | All of New Cairo | 150 care homes; 3 street bundles | CAC ≤ EGP 450; month-3 retention ≥ 80% |
| 3. B2B + expansion | Months 7–18 | Compounds in New Cairo; Madinaty, Shorouk | First 3 compound contracts; 600 care homes | B2B margin ≥ 40%; Sean Ellis ≥ 40% |
| 4. West Cairo | Months 19+ | Sheikh Zayed, 6th of October | Second operations hub | Hub contribution-positive within 6 months |

## 2.4 Channel strategy

| Channel | Cost basis | Reach | ICP fit | Expected CAC (EGP per paying home) |
|---|---|---|---|---|
| **Compound & neighbourhood WhatsApp/Facebook groups** (admins, posts, before/after photos) | Admin thank-you gifts, content time | Very high in target compounds | Excellent | **~250** |
| **Street champions** (university students earn EGP 100 per home that joins) + street bundle | Reward + 15% discount | Medium, local | Excellent | **~300** |
| Meta ads (Facebook/Instagram), geo-targeted to New Cairo, Arabic creative | CPM-based | High | Good | **~600** |
| Nursery partnerships (QR flyer at the counter, sapling buyers) | 5% revenue share | Medium | Good (proven planters) | **~350** |
| Volunteer planting days (Al Rehab, 11 Dec 2026) | Event cost ~EGP 8,000 | Low–medium | Medium (also PR) | **~400** |
| **Blended (model assumption)** | | | | **~450** |

**Primary channel:** compound/neighbourhood groups plus street champions. They are the cheapest and
feed the street loop (route density). Meta ads are a capped, measured supplement.

## 2.5 90-day launch plan

Budget: EGP 30,000 a month (EGP 90,000 total), as in the financial model.

| Weeks | Activities | Owner | Budget (EGP) | KPI targets |
|---|---|---|---|---|
| 1–2 | Fix TD-1 (save leads); Paymob live; tracking links per channel; WhatsApp Business catalogue | Mohamed | 5,000 | Site live with UTM tracking |
| 1–4 | Survey + 10 interviews; recruit 5 compound group admins; first champion cohort (10 students) | Mohamed | 10,000 | 30 survey responses; 10 interviews |
| 3–6 | Validation experiment (Part 3); concierge beta in Rehab/Fifth; 1 gardener route | Mohamed + Head of Ops | 25,000 | ≥ 300 visitors; ≥ 15 bookings |
| 5–8 | Street-bundle push on 10 streets; before/after content; nursery counter flyers | Head of Ops | 20,000 | 3 street bundles |
| 7–12 | Meta ads test (EGP 10k, 3 creatives); planting day; NPS after 3rd visit; first compound pitch | Mohamed | 30,000 | 40 care homes; CAC ≤ 450; NPS ≥ 50 |

**Funnel KPIs tracked weekly:** visitors → leads (form or WhatsApp) → site visits → paid orders →
care opt-in → month-1 retention, by channel (UTM), plus CAC per channel.

**B2B sales process (sales-led part):** lead (compound list, LinkedIn) → discovery call → site survey
(agricultural engineer) → proposal with survival SLA → pilot (one street, 3 months) → annual contract.
Expected sales cycle 2–4 months. The founder sells until the B2B lead starts in month 10.

# Part 3: Validation experiment (2.3)

**Assumption tested:** M1 risk #1, *New Cairo homeowners will pay for planting with monthly care.*

**Hypothesis (falsifiable):** *If homeowners in Al Rehab and Fifth Settlement see a Fasilty offer in
their compound groups, then at least **5%** of unique visitors who land on fasilty.vercel.app will
book a site visit or pay for an order, and at least **3** will pay for an order with home care,
within 14 days.*

**Thresholds (set before running, dated __/__/2026):**

| Metric | Kill (< ) | Proceed (≥) |
|---|---|---|
| Visitor → booking or order | 2% | 5% |
| Paid orders with home care in 14 days | 1 | 3 |
| Paid CAC on this test | > EGP 900 | ≤ EGP 450 |

**Setup:** posts in 5 compound groups + 10 street champions sharing a tracked link (UTM per source).
Landing page = the live site. Booking = "Start with your street" form (after TD-1) or WhatsApp. Payment
= Paymob link or card checkout. Budget ≤ EGP 15,000. Duration: 14 days.

**Results:** **[EVIDENCE: fill from real data only.]**

| Metric | Result | Raw evidence (in Evidence/Experiment) |
|---|---|---|
| Unique visitors | __ | Vercel Analytics export (CSV + screenshot) |
| Bookings / leads | __ (__%) | Form submissions export, WhatsApp screenshots (numbers hidden) |
| Paid orders (with care) | __ (__) | Payment dashboard export (personal data hidden) |
| Spend | EGP __ | Receipts |
| CAC | EGP __ | Spend ÷ paid orders |

**Decision:** **[proceed / iterate / pivot]**, and why, based only on the thresholds above.

# Appendix: Use of AI tools

Claude (Anthropic) was used to draft text and tables, and to research vendor pricing and the PDPL.
The founder checked every figure. Experiment results are real data exported from the site and the
payment dashboard.
