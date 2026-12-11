"""Business Model Canvas (1 slide) and 10-slide pitch deck, built with python-pptx."""
import sys
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

ROOT, IMG = sys.argv[1], sys.argv[2]
GREEN = RGBColor(0x1F, 0x5E, 0x3B); LIGHT = RGBColor(0xE8, 0xF3, 0xEC); INK = RGBColor(0x19, 0x19, 0x19)
GREY = RGBColor(0x66, 0x66, 0x66); WHITE = RGBColor(0xFF, 0xFF, 0xFF); AMBER = RGBColor(0xB2, 0x6B, 0x00)
FONT = "DejaVu Sans"

def tb(slide, x, y, w, h, paras, size=14, color=INK, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = box.text_frame; tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    for i, p in enumerate(paras if isinstance(paras, list) else [paras]):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        if isinstance(p, tuple): text, kw = p
        else: text, kw = p, {}
        r = para.add_run(); r.text = text
        r.font.size = Pt(kw.get("size", size)); r.font.bold = kw.get("bold", bold); r.font.name = FONT
        r.font.color.rgb = kw.get("color", color); para.alignment = kw.get("align", align)
        para.space_after = Pt(kw.get("after", 4))
    return box

def rect(slide, x, y, w, h, fill=LIGHT, line=GREEN, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid(); s.fill.fore_color.rgb = fill
    if line is None: s.line.fill.background()
    else: s.line.color.rgb = line; s.line.width = Pt(1.25)
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE: s.adjustments[0] = 0.06
    s.shadow.inherit = False
    return s

# ------------------------------------------------------------ BMC
prs = Presentation(); prs.slide_width = Inches(16.54); prs.slide_height = Inches(11.69)  # A3 landscape
s = prs.slides.add_slide(prs.slide_layouts[6])
tb(s, 0.4, 0.2, 12, 0.6, [("Fasilty (فسيلتي) — Business Model Canvas", {"size": 26, "bold": True, "color": GREEN})])
tb(s, 0.4, 0.8, 15, 0.4, [("Founder: Mohamed Waheed · CSEN1096 Milestone 1 · items marked † to be confirmed by survey/interviews", {"size": 12, "color": GREY})])
W, X0, Y0 = 3.15, 0.4, 1.35
blocks = [
 (X0, Y0, W, 6.6, "Key Partners", ["Nurseries (Shatlatkum and others) – saplings at wholesale", "Freelance gardeners → trained Fasilty gardeners", "Compound managements & district (hay) offices – permits, access", "Paymob / Fawry – payments", "Meta (WhatsApp Cloud API)", "University clubs – street champions & volunteers", "Greening NGOs / 100 Million Trees network"]),
 (X0 + W, Y0, W, 3.3, "Key Activities", ["Species selection by an agricultural engineer", "Planting with guards & QR tags", "Scheduled care visits on dense routes", "Photo proof after every visit", "Community building: street bundles, planting days"]),
 (X0 + W, Y0 + 3.3, W, 3.3, "Key Resources", ["Trained, named gardeners", "Software: ordering, scheduling/routing, visit records", "Survival dataset (species × area × care)", "Brand trust; bilingual web + WhatsApp"]),
 (X0 + 2 * W, Y0, W, 6.6, "Value Propositions", ["Homes: \"A tree in front of your home, kept alive\"", "– right heat/drought-tolerant species for the spot", "– named gardener twice a month", "– a photo after every visit", "– free replacement while subscribed", "– transparent nursery price; one checkout", "Compounds & companies: survival-guaranteed street greening with monthly survival & CO₂ reports", "Community: free volunteer planting days"]),
 (X0 + 3 * W, Y0, W, 3.3, "Customer Relationships", ["Personal: a named gardener + WhatsApp", "Proof-based trust (photos, QR tree page)", "Community: street bundles, champions, planting days", "Dedicated account manager (B2B)"]),
 (X0 + 3 * W, Y0 + 3.3, W, 3.3, "Channels", ["Website fasilty.vercel.app (Arabic/English)", "Compound WhatsApp/Facebook groups", "Street champions (students) & referrals", "Nursery counters; Meta ads (capped)", "Direct sales to compounds (B2B)"]),
 (X0 + 4 * W, Y0, W, 6.6, "Customer Segments", ["PRIMARY: owners of villas, townhouses & garden apartments in New Cairo (Rehab, Fifth Settlement first), Madinaty, Shorouk", "– 30–60 yrs, dual-income, have planted before, don't want to manage a gardener†", "SECONDARY (from month 7):", "– Compound management / facility managers", "– Companies sponsoring trees for ESG", "– Schools"]),
 (X0, Y0 + 6.6, 2.5 * W, 3.5, "Cost Structure", ["Gardener labour & transport (≈ EGP 42 per visit, target)", "Saplings (≈ 80% of nursery retail), soil, guards, tags", "Free replacements (survival guarantee)", "Salaries: Head of Ops, CS, developer, B2B lead", "Marketing & community (CAC ≈ EGP 450 per home)", "Payments 2.75% + EGP 3; cloud ≈ EGP 4 per home per month; PDPL licence"]),
 (X0 + 2.5 * W, Y0 + 6.6, 2.5 * W, 3.5, "Revenue Streams", ["Planting order: sapling at nursery price + service fee EGP 200–300 (launch) → 350–550 (M3)", "Care subscription per home per month: EGP 200–300 (launch) → 300 / 380 / 480 (M3); annual prepay", "Street bundle: 15% off planting for 3+ homes", "B2B compound/company contracts from ~EGP 15,000 per month", "Later: survival & CO₂ data reports"]),
]
for x, y, w, h, title, items in blocks:
    rect(s, x + 0.04, y + 0.04, w - 0.08, h - 0.08, fill=RGBColor(0xFA, 0xFC, 0xFA))
    tb(s, x + 0.15, y + 0.12, w - 0.3, 0.4, [(title, {"size": 14, "bold": True, "color": GREEN})])
    tb(s, x + 0.15, y + 0.55, w - 0.3, h - 0.7, [("• " + t if not t.startswith("–") else "   " + t, {"size": 11}) for t in items])
prs.save(f"{ROOT}/01_Milestone1/Fasilty_Business_Model_Canvas.pptx")

# ------------------------------------------------------------ Pitch deck
prs = Presentation(); prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5)
def slide(num, kicker, title):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.12)); bar.fill.solid(); bar.fill.fore_color.rgb = GREEN; bar.line.fill.background()
    tb(s, 0.6, 0.35, 12, 0.4, [(kicker.upper(), {"size": 12, "bold": True, "color": GREEN})])
    tb(s, 0.6, 0.7, 12.2, 1.0, [(title, {"size": 30, "bold": True})])
    tb(s, 12.2, 7.0, 1, 0.4, [(f"{num}/10", {"size": 10, "color": GREY, "align": PP_ALIGN.RIGHT})])
    tb(s, 0.6, 7.0, 6, 0.4, [("Fasilty · فسيلتي · fasilty.vercel.app", {"size": 10, "color": GREY})])
    return s
def card(s, x, y, w, h, head, body, headsize=26, bodysize=13, fill=LIGHT):
    rect(s, x, y, w, h, fill=fill, line=None)
    tb(s, x + 0.2, y + 0.15, w - 0.4, 0.8, [(head, {"size": headsize, "bold": True, "color": GREEN})])
    tb(s, x + 0.2, y + 0.15 + headsize / 50, w - 0.4, h - 0.5, [(b if isinstance(b, tuple) else (b, {"size": bodysize})) for b in (body if isinstance(body, list) else [body])])
def evidence(s, x, y, w, text):
    rect(s, x, y, w, 0.5, fill=RGBColor(0xFF, 0xF7, 0xD6), line=AMBER)
    tb(s, x + 0.15, y + 0.08, w - 0.3, 0.4, [(text, {"size": 12, "color": AMBER, "bold": True})])

# 1 Title / hook
s = prs.slides.add_slide(prs.slide_layouts[6])
bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height); bg.fill.solid(); bg.fill.fore_color.rgb = GREEN; bg.line.fill.background()
tb(s, 0.8, 1.4, 11.5, 1, [("Fasilty  ·  فسيلتي", {"size": 24, "color": RGBColor(0xC9, 0xE8, 0xD3), "bold": True})])
tb(s, 0.8, 2.2, 11.8, 2.2, [("A tree in front of your home.", {"size": 48, "bold": True, "color": WHITE}), ("We keep it alive.", {"size": 48, "bold": True, "color": RGBColor(0x9F, 0xE0, 0xB5)})])
tb(s, 0.8, 4.6, 11.5, 1.2, [("A named gardener twice a month · a photo after every visit · free replacement while subscribed.", {"size": 18, "color": WHITE}),
                            ("Raising EGP 3M pre-seed to plant and keep alive 2,000+ home trees in East Cairo.", {"size": 18, "color": WHITE, "bold": True})])
tb(s, 0.8, 6.5, 11.5, 0.5, [("Mohamed Waheed, Founder & CEO · Demo Day, CSEN1096 · fasilty.vercel.app", {"size": 13, "color": RGBColor(0xC9, 0xE8, 0xD3)})])

# 2 Problem
s = slide(2, "Problem", "Cairo is short of shade, and the trees we plant die young")
card(s, 0.6, 1.9, 3.9, 2.6, "< 0.5 m²", ["public green space per resident in 22 of 37 Cairo districts (66% of residents studied).", ("Aly & Dimitrijevic, 2022", {"size": 10, "color": GREY})])
card(s, 4.7, 1.9, 3.9, 2.6, "~9 m²", ["the WHO-cited benchmark per person; Egypt's own standard for new cities is 15 m².", ("WHO via Egyptian Streets 2026; national planning standard", {"size": 10, "color": GREY})])
card(s, 8.8, 1.9, 3.9, 2.6, "Year 1", ["is when saplings in front of homes die: nobody is accountable for watering and care through the first summer."])
tb(s, 0.6, 4.8, 12, 1.4, [("Owners rely on the doorman or an informal gardener: no schedule, no proof of work, no guarantee. A dead tree means lost money, a bare frontage and starting over.", {"size": 17})])
evidence(s, 0.6, 6.25, 12.1, "EVIDENCE: __% of __ New Cairo homeowners surveyed lost a tree within a year · \"quote from interview R__\"")

# 3 Solution
s = slide(3, "Solution", "We plant the right tree, and we're accountable for keeping it alive")
steps = [("1  Pick", "19 heat- and drought-tolerant species at real nursery prices; an agricultural engineer checks the spot."),
         ("2  Plant", "Sapling, soil, fertiliser, tree guard and a QR tag with the tree's name, in one checkout with a location pin."),
         ("3  Care", "A named gardener visits twice a month: water, feed, prune, check the guard."),
         ("4  Prove", "A photo on WhatsApp after every visit. If a home tree dies while subscribed, we replant it free.")]
for i, (h, b) in enumerate(steps):
    card(s, 0.6 + i * 3.1, 1.9, 2.95, 3.4, h, b, headsize=22, bodysize=14)
tb(s, 0.6, 5.6, 12, 1.2, [("Live today: bilingual site (Arabic-first), cart with inside/outside per tree, online payment, location pin, volunteer planting days, street-bundle discount.", {"size": 15, "color": GREY})])

# 4 Why now + market
s = slide(4, "Why now · Market", "EGP 2.2bn of home tree care in Greater Cairo; we start in the East")
card(s, 0.6, 1.9, 3.0, 2.3, "TAM", ["≈ EGP 2.2bn / yr", "560k Greater Cairo homes with outdoor space × EGP 3,970 per year (bottom-up = top-down)"], headsize=24, bodysize=13)
card(s, 3.8, 1.9, 3.0, 2.3, "SAM", ["≈ EGP 600M / yr", "153k homes in New Cairo, Madinaty, Shorouk, Mostakbal"], headsize=24, bodysize=13)
card(s, 7.0, 1.9, 3.0, 2.3, "SOM (yr 4)", ["EGP 18.7M revenue", "~2,050 care homes (1.3% of SAM) + ~10 compounds"], headsize=24, bodysize=13)
tb(s, 10.3, 1.9, 2.6, 4.5, [("Why now", {"size": 18, "bold": True, "color": GREEN}),
    ("• 100 Million Trees initiative (2022–29) made planting a national topic, but it provides no aftercare", {"size": 12}),
    ("• New cities are filling up: new owners furnish gardens in years 1–2", {"size": 12}),
    ("• Hotter summers: shade is comfort and energy", {"size": 12}),
    ("• WhatsApp + Paymob/Fawry/InstaPay make EGP subscriptions easy to collect", {"size": 12})])
tb(s, 0.6, 4.5, 9.5, 2, [("Beachhead: villa and townhouse owners in Al Rehab and Fifth Settlement, then all of New Cairo, then compounds (B2B), then West Cairo.", {"size": 15})])

# 5 Business model
s = slide(5, "Business model", "Plant once, care every month, priced per home")
card(s, 0.6, 1.9, 3.9, 3.0, "Plant", ["Sapling at nursery price (EGP 80–2,000) + service fee EGP 350 / 450 / 550 per order", "15% off when 3+ homes on a street join"], headsize=24, bodysize=14)
card(s, 4.7, 1.9, 3.9, 3.0, "Care", ["EGP 300 / 380 / 480 per home per month (≤5 / ≤10 / >10 trees)", "Annual prepay: 12 months for the price of 10"], headsize=24, bodysize=14)
card(s, 8.8, 1.9, 3.9, 3.0, "Compounds", ["From EGP 15,000 per month per ~80 trees, with survival & CO₂ reports"], headsize=24, bodysize=14)
tb(s, 0.6, 5.2, 12.2, 1.5, [("Unit economics (base): care gross margin 55% · CAC ≈ EGP 450 per home · LTV ≈ EGP 3,525 · LTV:CAC ≈ 4.5× · payback ≈ 3 months", {"size": 17, "bold": True, "color": GREEN}),
    ("Repriced from EGP 200–300 after the model showed two visits at that price leave only ~29% margin.", {"size": 13, "color": GREY})])

# 6 Traction / evidence
s = slide(6, "Evidence & traction", "What real people told us, and did")
tb(s, 0.6, 1.8, 12, 0.5, [("Fill every box with real numbers before Demo Day. No number goes on this slide without raw evidence in the data room.", {"size": 13, "color": AMBER, "bold": True})])
labels = [("__ interviews", "Mom Test, ICP homeowners and compound managers"), ("__ surveys", "responses; target 30 across 6 stakeholder groups"),
          ("__%", "lost a tree they planted within a year"), ("EGP __", "median 'bargain' price for monthly care (Van Westendorp)"),
          ("__ / __", "visitors → bookings in the 14-day experiment (threshold ≥ 5%)"), ("__", "paid orders · __ volunteers at the Al Rehab planting day")]
for i, (h, b) in enumerate(labels):
    x = 0.6 + (i % 3) * 4.1; y = 2.5 + (i // 3) * 2.2
    card(s, x, y, 3.9, 2.0, h, b, headsize=26, bodysize=13, fill=RGBColor(0xFF, 0xF7, 0xD6))

# 7 Competition & moat
s = slide(7, "Competition · Moat", "The only option that is accountable for survival")
s.shapes.add_picture(f"{IMG}/positioning.png", Inches(0.6), Inches(1.75), height=Inches(5.1))
tb(s, 7.6, 1.9, 5.2, 5, [("Why we win", {"size": 18, "bold": True, "color": GREEN}),
    ("• Freelance gardener: cheap, but no schedule, proof or guarantee", {"size": 13}),
    ("• Landscapers: built for big projects, not one tree", {"size": 13}),
    ("• Nurseries & 100 Million Trees: planting, no aftercare", {"size": 13}),
    ("Moat that grows", {"size": 18, "bold": True, "color": GREEN}),
    ("1. Route density: every home on a street lowers our cost per visit", {"size": 13}),
    ("2. Survival data: species × area × care → survival, photo-verified", {"size": 13}),
    ("3. B2B switching costs: compounds report 'trees alive' from our history", {"size": 13})])

# 8 GTM & growth loop
s = slide(8, "Go-to-market · Growth", "Community-led for homes, sales-led for compounds")
s.shapes.add_picture(f"{IMG}/growth_loop.png", Inches(0.5), Inches(1.75), height=Inches(5.0))
tb(s, 8.2, 1.9, 4.7, 5, [("Channels (expected CAC per home)", {"size": 16, "bold": True, "color": GREEN}),
    ("• Compound WhatsApp/Facebook groups: ~EGP 250", {"size": 13}), ("• Street champions (students): ~EGP 300", {"size": 13}),
    ("• Nursery counters: ~EGP 350", {"size": 13}), ("• Meta ads (capped): ~EGP 600", {"size": 13}), ("Blended: ~EGP 450", {"size": 13, "bold": True}),
    ("North Star", {"size": 16, "bold": True, "color": GREEN}), ("Trees alive under Fasilty care, verified by photo", {"size": 13})])

# 9 Financials
s = slide(9, "Financials", "EBITDA-positive in month 26 (base case)")
s.shapes.add_picture(f"{IMG}/mrr.png", Inches(0.5), Inches(1.7), width=Inches(7.4))
rows = [("EGP, net of VAT", "Y1", "Y2", "Y3", "Y4"), ("Revenue", "2.1M", "5.9M", "11.4M", "18.7M"), ("Gross margin", "26%", "33%", "35%", "36%"),
        ("EBITDA", "−0.7M", "−0.4M", "+0.7M", "+2.6M"), ("Care homes", "357", "842", "1,422", "2,055"), ("ARR", "1.6M", "4.4M", "8.2M", "13.2M")]
tbl = s.shapes.add_table(len(rows), 5, Inches(8.1), Inches(1.9), Inches(4.8), Inches(2.9)).table
for i, row in enumerate(rows):
    for j, v in enumerate(row):
        c = tbl.cell(i, j); c.text = v
        p = c.text_frame.paragraphs[0]; p.runs[0].font.size = Pt(12); p.runs[0].font.name = FONT
        p.runs[0].font.bold = (i == 0 or j == 0); p.alignment = PP_ALIGN.RIGHT if j else PP_ALIGN.LEFT
        c.fill.solid(); c.fill.fore_color.rgb = GREEN if i == 0 else (LIGHT if i % 2 else WHITE)
        p.runs[0].font.color.rgb = WHITE if i == 0 else INK
tbl.columns[0].width = Inches(1.6)
for j in range(1, 5): tbl.columns[j].width = Inches(0.8)
tb(s, 8.1, 5.0, 4.8, 1.8, [("Downside: CAC EGP 700, churn 7% → cash lasts until month 24; we freeze two hires at month 9 if it happens.", {"size": 12}),
                           ("Upside: CAC EGP 320, churn 3.5% → EBITDA-positive from month 5.", {"size": 12})])

# 10 Team & ask
s = slide(10, "Team · The ask", "EGP 3M pre-seed to prove the street model in New Cairo")
card(s, 0.6, 1.9, 5.8, 4.4, "Team", ["Mohamed Waheed, Founder & CEO (GUC). Built the whole product: bilingual site, catalogue with real nursery prices, cart, payments, location pin, volunteer events.",
     "First hire: agricultural engineer as Head of Operations (option pool 10%).", "Then: customer success (month 4), developer (month 7), B2B sales lead (month 10)."], headsize=24, bodysize=14)
card(s, 6.7, 1.9, 6.0, 4.4, "The ask", ["EGP 3,000,000 · post-money SAFE · EGP 15M cap (20%)",
     "Use: team 55% · marketing & community 30% · gardener ramp-up & replacement reserve 10% · legal/PDPL 5%",
     "Buys by month 24: 800+ care homes · 5+ compound contracts · ≥ 90% survival · cost per visit ≤ EGP 45 · runway to break-even (base: month 26; downside: 24 months)"], headsize=24, bodysize=14)
tb(s, 0.6, 6.4, 12, 0.5, [("A tree in front of every home. We keep it alive.", {"size": 16, "bold": True, "color": GREEN})])
prs.save(f"{ROOT}/Pitch/Fasilty_Pitch_Deck.pptx")
print("decks built")
