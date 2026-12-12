"""Fasility pitch deck v2: 12 slides in the story order Vision -> Ask.
Numbers come from the founder's own deck (Fasility_Financial_Model.xlsx, base case).
Anything not yet evidenced is shown as an orange [placeholder]; nothing is invented as traction."""
import sys
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION

OUT = sys.argv[1]
DARK = RGBColor(0x14, 0x26, 0x1F); CREAM = RGBColor(0xF7, 0xF4, 0xEE); CARD = RGBColor(0xEC, 0xE7, 0xDC)
GREEN = RGBColor(0x23, 0x70, 0x4A); MINT = RGBColor(0x8F, 0xD6, 0xAE); ORANGE = RGBColor(0xB4, 0x54, 0x1E)
INK = RGBColor(0x16, 0x26, 0x1F); GREY = RGBColor(0x5A, 0x63, 0x5E); WHITE = RGBColor(0xF7, 0xF4, 0xEE)
DCARD = RGBColor(0x1F, 0x3A, 0x30); HILITE = RGBColor(0xDC, 0xEE, 0xE1); LINE = RGBColor(0xC9, 0xC2, 0xB2)
FONT = "Inter"

prs = Presentation(); prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5)
TOTAL = 12


def bg(s, color):
    f = s.background.fill; f.solid(); f.fore_color.rgb = color


def text(s, x, y, w, h, runs, size=16, color=INK, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.1):
    """runs: str, or list of paragraphs; a paragraph is str or list of (text, overrides) tuples."""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = tb.text_frame
    tf.word_wrap = True; tf.vertical_anchor = anchor
    for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"): setattr(tf, m, 0)
    paras = runs if isinstance(runs, list) else [runs]
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align; para.line_spacing = spacing
        for seg in (p if isinstance(p, list) else [(p, {})]):
            t, o = seg if isinstance(seg, tuple) else (seg, {})
            r = para.add_run(); r.text = t; f = r.font
            f.name = FONT; f.size = Pt(o.get("size", size)); f.bold = o.get("bold", bold)
            f.color.rgb = o.get("color", color)
    return tb


def box(s, x, y, w, h, fill, radius=True):
    sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
                            Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb = fill; sh.line.fill.background(); sh.shadow.inherit = False
    if radius: sh.adjustments[0] = 0.06
    return sh


def hline(s, x, y, w, color=LINE, weight=0.75):
    ln = s.shapes.add_connector(1, Inches(x), Inches(y), Inches(x + w), Inches(y))
    ln.line.color.rgb = color; ln.line.width = Pt(weight)


def new(num, kicker, title, dark=False):
    s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s, DARK if dark else CREAM)
    text(s, 0.75, 0.62, 9, 0.3, f"{num:02d}  ·  {kicker.upper()}", size=12, bold=True, color=MINT if dark else GREEN)
    text(s, 0.75, 0.98, 11.8, 1.3, title, size=30, bold=True, color=WHITE if dark else INK, spacing=1.0)
    text(s, 11.6, 7.0, 1.0, 0.25, f"{num} / {TOTAL}", size=10, color=MINT if dark else GREY, align=PP_ALIGN.RIGHT)
    return s


def source(s, t, dark=False):
    text(s, 0.75, 6.95, 10.6, 0.35, t, size=10, color=MINT if dark else GREY)


def table(s, x, y, colw, rows, size=13, header_color=GREY, body_color=INK, rowh=0.62, hilite_last=False, dark=False):
    w = sum(colw)
    for c, (cw, h) in enumerate(zip(colw, rows[0])):
        text(s, x + sum(colw[:c]) + 0.12, y, cw - 0.2, 0.3, h, size=12, bold=True, color=header_color)
    hline(s, x, y + 0.38, w, color=MINT if dark else GREY, weight=1)
    yy = y + 0.46
    for i, r in enumerate(rows[1:]):
        last = hilite_last and i == len(rows) - 2
        if last: box(s, x, yy - 0.04, w, rowh, HILITE, radius=False)
        for c, (cw, v) in enumerate(zip(colw, r)):
            col = ORANGE if isinstance(v, str) and v.startswith("[") else body_color
            text(s, x + sum(colw[:c]) + 0.12, yy, cw - 0.24, rowh - 0.08, v, size=size, color=col,
                 bold=last or (isinstance(v, str) and v.startswith("[")), anchor=MSO_ANCHOR.MIDDLE)
        yy += rowh
        hline(s, x, yy - 0.04, w, color=DCARD if dark else LINE)
    return yy


# 01 VISION (cover + hook) ------------------------------------------------------------
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s, DARK)
text(s, 0.75, 0.7, 9, 0.3, "FASILITY  ·  DEMO DAY  ·  DECEMBER 2026", size=13, bold=True, color=MINT)
text(s, 0.75, 1.45, 11.8, 2.6, ["Egypt plants millions of trees.", [("Nobody can tell you how many are still alive.", {"color": MINT})]],
     size=48, bold=True, color=WHITE, spacing=1.0)
text(s, 0.75, 4.35, 11.2, 1.0, "Fasility lets companies pay only for trees that survive: planted by young Cairenes on their own streets, "
     "checked by photo and GPS at 30 and 90 days.", size=20, color=RGBColor(0xC9, 0xD8, 0xCF))
box(s, 0.75, 5.6, 7.6, 0.75, DCARD)
text(s, 1.0, 5.6, 7.2, 0.75, [[("Our vision  ", {"bold": True, "color": MINT}),
                               ("every tree paid for in Egypt is a tree still standing", {"color": WHITE})]],
     size=16, anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.75, 6.85, 11, 0.3, "Mohamed Waheed (CEO) and co-founders  ·  CSEN1096 Business of Software, GUC", size=12,
     color=RGBColor(0xC9, 0xD8, 0xCF))
text(s, 11.6, 7.0, 1.0, 0.25, f"1 / {TOTAL}", size=10, color=MINT, align=PP_ALIGN.RIGHT)

# 02 PROBLEM -------------------------------------------------------------------------
s = new(2, "Problem", "Companies pay for trees nobody can prove survived")
for i, (big, small) in enumerate([("0.74 m²", "green space per person in Cairo, against the WHO's recommended 9 m²"),
                                  ("~8M", "trees planted by the state's 100 Million Trees programme by May 2026, with no public survival tracking"),
                                  ("100%", "of companies listed on the Egyptian Exchange must publish ESG disclosures every year")]):
    x = 0.75 + i * 4.0
    box(s, x, 2.3, 3.75, 2.45, CARD)
    text(s, x + 0.3, 2.5, 3.3, 0.9, big, size=48, bold=True, color=GREEN)
    text(s, x + 0.3, 3.5, 3.2, 1.2, small, size=15, color=GREY)
text(s, 0.75, 5.2, 11.8, 1.0, [[("Today the best proof a company can show is a planting-day photo. ", {"bold": True}),
                                 ("Who waters the tree in August, and is it alive next year? No one is paid to know.", {})]],
     size=19)
source(s, "Sources: EnterpriseAM (Sep 2026), citing a 2022 study; EnterpriseAM (Sep 2026) on 100 Million Trees; Financial Regulatory Authority ESG disclosure rules")

# 03 WHY NOW -------------------------------------------------------------------------
s = new(3, "Why now?", "Proof of survival has become the question", dark=True)
table(s, 0.75, 2.25, [6.1, 5.75], [
    ("What changed", "Why it matters to a company"),
    ("Sep 2026: Egypt ordered a halt to tree cutting in new cities after public outcry", "Trees are now a public issue; green claims get checked"),
    ("100 Million Trees reached almost 8 million trees by May 2026, at about EGP 30 a tree", "Planting is cheap and common; verified survival is what's missing"),
    ("Listed companies must publish annual ESG disclosures, moving toward IFRS S1 and S2", "Sustainability teams need per-tree evidence, not event photos"),
    ("Smartphone photos carry GPS and time by default", "Verification at scale now costs almost nothing per tree"),
], size=15, header_color=RGBColor(0xC9, 0xD8, 0xCF), body_color=WHITE, rowh=0.78, dark=True)
source(s, "Sources: Ahram Online (Sep 2026); EnterpriseAM (Sep 2026); Financial Regulatory Authority; Chambers ESG guide 2025", dark=True)

# 04 SOLUTION ------------------------------------------------------------------------
s = new(4, "Solution", "Verified surviving trees, billed one by one")
steps = [("01", "A company funds trees", "A paid pilot of 100 trees, then a yearly programme of about 40 trees a month"),
         ("02", "Young people plant them", "Each user gets a free sapling matched to their space, sun and water, on their own street"),
         ("03", "We prove each one lives", "Photo + GPS at planting, 30 and 90 days. The company pays only for trees alive at 90 days; we replace the rest free")]
for i, (n, h, b) in enumerate(steps):
    x = 0.75 + i * 4.0
    box(s, x, 2.3, 3.75, 2.75, CARD)
    text(s, x + 0.3, 2.5, 1, 0.5, n, size=26, bold=True, color=ORANGE)
    text(s, x + 0.3, 3.05, 3.2, 0.4, h, size=17, bold=True)
    text(s, x + 0.3, 3.5, 3.2, 1.5, b, size=14, color=GREY)
    if i < 2: text(s, x + 3.77, 3.45, 0.25, 0.4, "→", size=20, color=GREEN, align=PP_ALIGN.CENTER)
text(s, 0.75, 5.55, 11.8, 0.9, [[("The company ", {}), ("gets an ESG-ready survival report. ", {"bold": True}),
                                 ("The planter gets a tree that fits. The city gets shade that lasts.", {})]], size=19)

# 05 PRODUCT -------------------------------------------------------------------------
s = new(5, "Product", "One app for planters, one dashboard for companies")
feats = [("Match", "Pick a species by space, sun and water; the sponsor's offer appears as a free sapling"),
         ("Plant & prove", "Photo with GPS and timestamp at planting; the tree gets a pin and an ID"),
         ("30 / 90-day check", "Reminders to re-photograph; a missing or dead tree triggers a free replacement"),
         ("Company dashboard", "Live map, survival rate per site, cost per verified tree, exportable ESG report")]
for i, (h, b) in enumerate(feats):
    x = 0.75 + i * 3.0
    box(s, x, 2.3, 2.8, 2.6, CARD)
    box(s, x + 0.3, 2.55, 0.5, 0.08, GREEN, radius=False)
    text(s, x + 0.3, 2.8, 2.3, 0.45, h, size=17, bold=True)
    text(s, x + 0.3, 3.65, 2.3, 1.5, b, size=14, color=GREY)
box(s, 0.75, 5.3, 11.8, 1.15, HILITE)
text(s, 1.05, 5.3, 11.3, 1.15, [[("Where it stands today  ", {"bold": True, "color": GREEN}),
                                 ("[Prototype status: e.g. clickable Figma / working web app + link]", {"bold": True, "color": ORANGE})],
                                [("Anti-cheat built in: GPS must match the planting pin, and photos are time-stamped and compared over time.", {"color": GREY, "size": 14})]],
     size=16, anchor=MSO_ANCHOR.MIDDLE)

# 06 MARKET --------------------------------------------------------------------------
s = new(6, "Market", "A EGP 190M first market: companies that report ESG")
rings = [(0.75, 2.25, 4.6, "TAM", "EGP 760M / yr", "About 2,000 large companies in Egypt (listed, large private, multinationals) × EGP 380k a year"),
         (5.55, 2.25, 3.6, "SAM", "EGP 190M / yr", "About 500 of them based in Greater Cairo with an ESG or CSR budget"),
         (9.35, 2.25, 3.2, "SOM (ARR, month 31)", "EGP 12.6M", "33 accounts, under 7% of SAM: our base-case target")]
for x, y, w, k, v, b in rings:
    box(s, x, y, w, 2.7, CARD if not k.startswith("SOM") else HILITE)
    text(s, x + 0.3, y + 0.25, w - 0.5, 0.35, k, size=13, bold=True, color=GREEN)
    text(s, x + 0.3, y + 0.65, w - 0.5, 0.7, v, size=26, bold=True)
    text(s, x + 0.3, y + 1.45, w - 0.5, 1.2, b, size=14, color=GREY)
text(s, 0.75, 5.3, 11.8, 1.0, [[("How we got here: ", {"bold": True}),
                                ("EGP 380k is the average yearly revenue per account in our base case at month 31 (EGP 12.6M ÷ 33). "
                                 "Company counts are working assumptions to verify against the EGX listing and FRA data.", {})]],
     size=15, color=INK)
source(s, "Bottom-up sizing from Fasility_Financial_Model.xlsx (base case). The individual-planter side is free to users and not counted here.")

# 07 COMPETITION ---------------------------------------------------------------------
s = new(7, "Competition", "The only option we found that bills per tree alive")
table(s, 0.75, 2.2, [3.0, 3.2, 2.9, 2.75], [
    ("Alternative", "Proof each tree survives", "Where the trees are", "Price to the company"),
    ("Planting days, NGO donations", "No: a photo on the day", "Public land, once", "Event cost or donation"),
    ("100 Million Trees (state)", "No public tracking", "Roads and public sites", "Not for sale; ~EGP 30 a tree"),
    ("Remote platforms (e.g. Treedom)", "Photos and GPS", "Abroad; staff never see them", "About EUR 15–50 a tree"),
    ("Landscaping firms", "Contract, not per tree", "The company's own sites", "Project pricing"),
    ("Fasility", "Photo + GPS per tree; billed at 90 days", "Employees' and users' own streets", "EGP 450 per verified tree"),
], size=14, rowh=0.68, hilite_last=True)
text(s, 0.75, 6.35, 11.8, 0.5, [[("Our edge: ", {"bold": True, "color": GREEN}),
                                 ("survival data per species and street, which gets better with every tree we track.", {})]], size=15)

# 08 BUSINESS MODEL ------------------------------------------------------------------
s = new(8, "Business model", "EGP 450 per verified tree, at a 47% gross margin")
tiers = [("Pilot", "100 trees", "EGP 495 / tree"), ("Programme", "300+ trees a year", "EGP 450 / tree"),
         ("Partner", "1,000+ trees + planting days", "EGP 20,000 / day"), ("Planters", "15% commission + EGP 49 Plus plan", "Free sapling")]
for i, (h, sub, p) in enumerate(tiers):
    x = 0.75 + i * 3.0
    box(s, x, 2.2, 2.8, 1.55, CARD)
    text(s, x + 0.25, 2.35, 2.4, 0.35, h.upper(), size=12, bold=True, color=GREEN)
    text(s, x + 0.25, 2.7, 2.4, 0.45, p, size=19, bold=True)
    text(s, x + 0.25, 3.2, 2.4, 0.4, sub, size=13, color=GREY)
for i, (big, small) in enumerate([("2.5 mo", "CAC payback: EGP 31,900 to win an account earning EGP 12,700 a month in gross profit"),
                                  ("11.6×", "LTV to CAC, counting no more than 36 months of an account's gross profit"),
                                  ("112%", "net revenue retention: more sites, employees and planting days each year")]):
    x = 0.75 + i * 4.0
    text(s, x, 4.05, 3.7, 0.75, big, size=38, bold=True, color=GREEN)
    text(s, x, 4.85, 3.6, 0.9, small, size=14, color=GREY)
text(s, 0.75, 5.9, 11.8, 0.5, [[("Growth loop: ", {"bold": True}),
                                ("each account brings ~250 new planters a year, about EGP 37,500 of user acquisition the customer pays for.", {})]], size=15)
source(s, "Base case, year 2 (2028), Fasility_Financial_Model.xlsx. Modelled, not yet validated in a paid pilot.")

# 09 TRACTION ------------------------------------------------------------------------
s = new(9, "Traction", "What we're testing with real people, and what's next")
table(s, 0.75, 2.2, [3.3, 5.0, 3.55], [
    ("Test", "Result", "What it proves"),
    ("Customer survey / interviews", "[respondents] · [% whose last tree died] · [who waters it]", "Whether the survival problem is real and unowned"),
    ("Heat and shade questions", "[% who changed route or timing because of heat]", "Whether shade changes behaviour"),
    ("Concierge offer test (Milestone 2)", "[claims] · [% planted with photo] · [% alive at 30 days]", "Whether individuals actually plant"),
    ("Company outreach", "[companies contacted] · [meetings] · [LOIs]", "Whether companies will pay for proof"),
], size=14, rowh=0.74)
box(s, 0.75, 5.65, 11.8, 0.85, HILITE)
text(s, 1.05, 5.65, 11.3, 0.85, [[("Next milestone  ", {"bold": True, "color": GREEN}),
                                  ("first paid 100-tree pilot signed by ", {}), ("[date]", {"bold": True, "color": ORANGE})]],
     size=17, anchor=MSO_ANCHOR.MIDDLE)

# 10 TEAM ----------------------------------------------------------------------------
s = new(10, "Team", "Builders who live on the streets we plant")
people = [("Mohamed Waheed", "CEO · sales and fundraising", "[Experience, e.g. built fasilty.vercel.app]"),
          ("[Co-founder name]", "CTO · app and verification", "[Relevant experience]"),
          ("[Co-founder name]", "COO · nurseries and planting", "[Relevant experience]")]
for i, (n, r, e) in enumerate(people):
    x = 0.75 + i * 4.0
    box(s, x, 2.3, 3.75, 2.6, CARD)
    circ = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x + 0.3), Inches(2.55), Inches(0.75), Inches(0.75))
    circ.fill.solid(); circ.fill.fore_color.rgb = GREEN; circ.line.fill.background()
    initials = "".join(w[0] for w in n.split()[:2]) if not n.startswith("[") else "?"
    circ.text_frame.word_wrap = False
    for m in ('margin_left','margin_right'): setattr(circ.text_frame, m, 0)
    circ.text_frame.text = initials
    p = circ.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    p.runs[0].font.size = Pt(18); p.runs[0].font.bold = True; p.runs[0].font.color.rgb = WHITE; p.runs[0].font.name = FONT
    text(s, x + 0.3, 3.5, 3.2, 0.4, n, size=18, bold=True, color=ORANGE if n.startswith("[") else INK)
    text(s, x + 0.3, 3.9, 3.2, 0.35, r, size=14, color=GREEN, bold=True)
    text(s, x + 0.3, 4.3, 3.2, 0.6, e, size=13, color=ORANGE, bold=True)
text(s, 0.75, 5.4, 11.8, 0.9, [[("Hiring with the round: ", {"bold": True}),
                                ("a B2B account executive and a field operations lead.  ", {}),
                                ("Advisors: ", {"bold": True}), ("[name, role]", {"bold": True, "color": ORANGE})]], size=16)

# 11 FINANCIALS ----------------------------------------------------------------------
s = new(11, "Financials", "Break-even in month 30 on EGP 5M (base case)")
text(s, 0.75, 2.15, 5.5, 0.35, "Base-case revenue by year, EGP M", size=14, bold=True)
cd = CategoryChartData(); cd.categories = ["2027", "2028", "2029", "2030"]; cd.add_series("Revenue", (0.70, 4.93, 15.35, 34.37))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.6), Inches(2.5), Inches(5.9), Inches(3.6), cd)
ch = gf.chart; ch.has_legend = False; ch.has_title = False; ch.font.name = FONT; ch.font.size = Pt(12); ch.font.color.rgb = INK
pl = ch.plots[0]; pl.gap_width = 70; pl.has_data_labels = True
dl = pl.data_labels; dl.number_format = '0.00"M"'; dl.number_format_is_linked = False; dl.position = XL_LABEL_POSITION.OUTSIDE_END
dl.font.bold = True; dl.font.size = Pt(13)
pl.series[0].format.fill.solid(); pl.series[0].format.fill.fore_color.rgb = GREEN
ch.value_axis.visible = False; ch.value_axis.has_major_gridlines = False
ch.category_axis.format.line.color.rgb = LINE; ch.category_axis.tick_labels.font.size = Pt(12)
for i, e in enumerate(["EBITDA (0.92M)", "EBITDA (1.40M)", "EBITDA 0.55M", "EBITDA 6.63M"]):
    text(s, 0.85 + i * 1.42, 6.15, 1.4, 0.3, e, size=10, color=GREY, align=PP_ALIGN.CENTER)
text(s, 6.95, 2.15, 5.5, 0.35, "Three scenarios, EGP", size=14, bold=True)
table(s, 6.95, 2.55, [2.05, 1.4, 1.1, 1.05], [
    ("", "Downside", "Base", "Upside"),
    ("2030 revenue", "3.7M", "34.4M", "102.3M"),
    ("EBITDA positive from", "Not by 2030", "Month 30", "Month 11"),
    ("Lowest cash after the SAFE", "Runs out m30", "1.27M", "4.58M"),
], size=13, rowh=0.62)
text(s, 6.95, 5.15, 5.6, 1.2, "Downside: fewer pilots convert, 30% of trees die and prices rise slower than costs. "
     "Our answer: raise the pilot price and change species before scaling sales.", size=13, color=GREY)
source(s, "Fasility_Financial_Model.xlsx: 48 months, driver-based, from the Milestone 2 funnel, CAC, cloud and payment costs. Month 1 = January 2027.")

# 12 THE ASK -------------------------------------------------------------------------
s = new(12, "The ask", "EGP 5M to break-even, with 9 months of runway left", dark=True)
cols = [("The round", [("Amount", "EGP 5.0M (~USD 98k)"), ("Instrument", "Post-money SAFE"),
                       ("Valuation cap", "EGP 33.3M (15%)"), ("Closes", "April 2027")]),
        ("Use of funds", [("Sales and marketing", "32%"), ("Product and engineering", "23%"),
                          ("Founders' pay", "23%"), ("Operations and admin", "22%")]),
        ("By July 2029 (month 31)", [("ARR", "EGP 12.6M"), ("Company accounts", "33"),
                                     ("Verified trees", "21,650"), ("EBITDA", "Positive")])]
for i, (h, rows) in enumerate(cols):
    x = 0.75 + i * 4.05
    text(s, x, 2.3, 3.8, 0.35, h, size=15, bold=True, color=WHITE)
    for j, (k, v) in enumerate(rows):
        y = 2.8 + j * 0.62
        text(s, x, y, 2.2, 0.4, k, size=14, color=RGBColor(0xC9, 0xD8, 0xCF))
        text(s, x + 1.6, y, 2.2, 0.4, v, size=14, bold=True, color=WHITE, align=PP_ALIGN.RIGHT)
        hline(s, x, y + 0.48, 3.8, color=DCARD)
box(s, 0.75, 5.5, 11.8, 1.05, DCARD)
text(s, 1.05, 5.5, 11.3, 1.05, [[("Every tree a company pays for, verified alive.  ", {"bold": True, "color": WHITE, "size": 22})],
                                [("Talk to us about a 100-tree pilot:  ", {"color": MINT}),
                                 ("[email · phone]", {"bold": True, "color": RGBColor(0xF0, 0x9A, 0x5E)})]],
     size=16, anchor=MSO_ANCHOR.MIDDLE)

prs.save(OUT)
print("saved", OUT)
