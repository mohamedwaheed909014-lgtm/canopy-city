"""Builds Financials/Fasilty_Financial_Model.xlsx: a driver-based, 48-month model with
three scenarios (Downside / Base / Upside). Every output cell is a live Excel formula
that points back to the Assumptions sheet, so changing an assumption updates everything."""
import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation

OUT = sys.argv[1]
MONTHS = 48
wb = Workbook()

H = Font(bold=True, color="FFFFFF")
HFILL = PatternFill("solid", fgColor="1F5E3B")
SFILL = PatternFill("solid", fgColor="E8F3EC")
INFILL = PatternFill("solid", fgColor="FFF7D6")   # yellow = input you can change
B = Font(bold=True)
thin = Side(style="thin", color="BBBBBB")

# ---------------------------------------------------------------- Assumptions
A = wb.active
A.title = "Assumptions"
A["A1"] = "Fasilty – Financial model assumptions (EGP)"; A["A1"].font = Font(bold=True, size=14)
A["A2"] = ("Yellow cells are inputs. Columns C/D/E are the Downside / Base / Upside scenarios; each scenario "
           "has its own model sheet. Source column says where each number comes from (M1 = Milestone 1 memo, "
           "M2 = Milestone 2 report, site = fasilty.vercel.app prices). Numbers marked 'to validate' must be "
           "replaced with survey / experiment results before submission.")
A["A2"].alignment = Alignment(wrap_text=True); A.merge_cells("A2:G2"); A.row_dimensions[2].height = 60
hdr = ["Key", "Assumption", "Downside", "Base", "Upside", "Unit", "Source / rationale"]
for i, h in enumerate(hdr, 1):
    c = A.cell(row=4, column=i, value=h); c.font = H; c.fill = HFILL

rows = [
    ("sec", "Demand & acquisition"),
    ("mkt_y1", "Marketing spend per month – Year 1", 30000, 30000, 30000, "EGP/mo", "M2 90-day plan budget, kept flat across scenarios so differences come from performance"),
    ("mkt_y2", "Marketing spend per month – Year 2", 60000, 60000, 60000, "EGP/mo", "M2 channel plan"),
    ("mkt_y3", "Marketing spend per month – Year 3", 100000, 100000, 100000, "EGP/mo", "M2 channel plan"),
    ("mkt_y4", "Marketing spend per month – Year 4", 150000, 150000, 150000, "EGP/mo", "M2 channel plan"),
    ("cac", "Paid CAC (cost per new paying household)", 700, 450, 320, "EGP", "M2 channel CAC table (blended compound groups / ads / champions) – to validate with experiment"),
    ("ref", "Referral: new households per active subscriber per month", 0.01, 0.02, 0.03, "%/mo", "Street bundle (3 homes = 15% off) + street champions; M3 growth loop – to validate"),
    ("home", "Share of new households choosing in-home care plan", 0.40, 0.55, 0.65, "%", "Survey Q: who looks after the tree today – to validate"),
    ("repeat", "Repeat planting orders per active subscriber per month", 0.01, 0.015, 0.02, "orders/mo", "Assumption: subscribers add trees seasonally"),
    ("sec", "Planting order (one-time)"),
    ("trees", "Trees per order", 2.5, 3, 3.5, "trees", "Site cart average – to validate"),
    ("sapling", "Average sapling price (customer pays)", 430, 430, 430, "EGP/tree", "Avg of the 11 'home' trees on site, madmoon.net nursery list (Nov 2026)"),
    ("svc", "Average service fee per order (M3 pricing)", 340, 380, 420, "EGP/order", "M3 final pricing: EGP 350 / 450 / 550 by order size (site today: 200 / 250 / 300)"),
    ("disc", "Average discount (street bundle 15% x share of orders)", 0.06, 0.05, 0.04, "%", "Assumes ~1/3 of orders use the street code"),
    ("sap_cost", "Sapling wholesale cost as % of retail", 0.85, 0.80, 0.75, "%", "Nursery bulk discount 15-25% – to confirm with 2 nurseries"),
    ("plant_fix", "Planting direct cost per order (crew trip)", 140, 120, 110, "EGP/order", "2 workers x half day, transport"),
    ("plant_var", "Planting direct cost per tree (soil, fertiliser, guard, QR tag)", 70, 60, 55, "EGP/tree", "Local market prices – to confirm"),
    ("sec", "Home care subscription"),
    ("arpu", "Care fee per home per month (gross, VAT incl., M3 pricing)", 300, 330, 360, "EGP/mo", "M3 final tiers: EGP 300 / 380 / 480 per home (site today: 200 / 250 / 300) – to validate with survey WTP"),
    ("churn", "Monthly subscriber churn", 0.07, 0.05, 0.035, "%/mo", "M3 retention targets"),
    ("visits", "Gardener visits per home per month", 2, 2, 2, "visits", "Site promise"),
    ("visit_cost", "Labour + transport per visit", 50, 42, 36, "EGP/visit", "Gardener EGP 9,000/mo / 22 days / ~10-12 visits a day on a dense route (M2 routing)"),
    ("consum", "Consumables per visit (fertiliser, water, ties)", 12, 10, 9, "EGP/visit", "Assumption"),
    ("trees_home", "Trees per subscribed home", 2.5, 2.5, 2.5, "trees", "Same as trees per order (base)"),
    ("mort", "Monthly tree mortality on care plan (replaced free)", 0.015, 0.01, 0.006, "%/mo", "Survival guarantee; Base = ~11%/yr"),
    ("sec", "Payments, cloud, tax"),
    ("vat", "VAT (prices on the site include VAT)", 0.14, 0.14, 0.14, "%", "Egypt VAT Law 67/2016"),
    ("pay_pct", "Card fee %", 0.0275, 0.0275, 0.0275, "%", "Paymob pricing page: 2.75% + EGP 3"),
    ("pay_fix", "Card fee fixed per transaction", 3, 3, 3, "EGP", "Paymob pricing page"),
    ("cloud_base", "Cloud & tools base cost", 2500, 2000, 2000, "EGP/mo", "M2 cloud cost model (100 users)"),
    ("cloud_user", "Cloud + WhatsApp messages per active home", 5, 4, 3.5, "EGP/mo", "M2 cloud cost model"),
    ("tax", "Corporate income tax on positive EBITDA", 0.225, 0.225, 0.225, "%", "Egypt Income Tax Law 91/2005"),
    ("sec", "B2B (compounds & companies)"),
    ("b2b_start", "First B2B contract month", 10, 7, 6, "month #", "M2 launch sequencing: phase 3"),
    ("b2b_new", "New B2B contracts per month after start", 0.17, 0.33, 0.5, "contracts/mo", "Base = 1 per quarter"),
    ("b2b_fee", "Monthly fee per B2B contract (gross)", 12000, 15000, 18000, "EGP/mo", "Compound of ~80 street trees; M3 pricing"),
    ("b2b_margin", "B2B gross margin", 0.35, 0.45, 0.50, "%", "Same gardener model, higher density"),
    ("b2b_churn", "B2B contract churn per month", 0.03, 0.02, 0.01, "%/mo", "Annual contracts"),
    ("sec", "Inflation & pricing"),
    ("price_up", "Annual price increase (from month 13)", 0.10, 0.15, 0.15, "%/yr", "Egyptian inflation pass-through"),
    ("cost_up", "Annual cost / salary inflation", 0.18, 0.15, 0.13, "%/yr", "CBE inflation trend 2025-26"),
    ("sec", "Team (monthly gross salary, start month)"),
    ("s_ceo", "Founder & CEO (Mohamed Waheed) salary", 10000, 10000, 10000, "EGP/mo", "Below-market founder salary"),
    ("m_ceo", "  start month", 1, 1, 1, "month #", ""),
    ("s_ops", "Agricultural engineer / Head of Operations", 18000, 18000, 18000, "EGP/mo", "Wuzzuf ranges, Cairo 2026"),
    ("m_ops", "  start month", 1, 1, 1, "month #", ""),
    ("s_cs", "Customer success & WhatsApp coordinator", 9000, 9000, 9000, "EGP/mo", ""),
    ("m_cs", "  start month", 4, 4, 4, "month #", ""),
    ("s_dev", "Full-stack developer", 25000, 25000, 25000, "EGP/mo", ""),
    ("m_dev", "  start month", 7, 7, 7, "month #", ""),
    ("s_sales", "B2B sales & partnerships lead", 20000, 20000, 20000, "EGP/mo", ""),
    ("m_sales", "  start month", 10, 10, 10, "month #", ""),
    ("s_ops2", "Second operations supervisor (new area)", 18000, 18000, 18000, "EGP/mo", ""),
    ("m_ops2", "  start month", 19, 19, 19, "month #", ""),
    ("benefits", "Social insurance & benefits on salaries", 0.1875, 0.1875, 0.1875, "%", "Employer share, Social Insurance Law 148/2019"),
    ("sec", "Other operating expenses & funding"),
    ("opex", "Other opex (accountant, legal, PDPL licence, tools, storage)", 14000, 12000, 12000, "EGP/mo", ""),
    ("cash0", "Founder starting cash", 200000, 200000, 200000, "EGP", ""),
    ("raise", "Pre-seed raise (SAFE)", 3000000, 3000000, 3000000, "EGP", "M3 fundraising strategy"),
    ("raise_m", "Month the pre-seed arrives", 3, 3, 3, "month #", ""),
]
REF = {}
r = 5
for row in rows:
    if row[0] == "sec":
        c = A.cell(row=r, column=1, value=row[1]); c.font = B
        for col in range(1, 8): A.cell(row=r, column=col).fill = SFILL
    else:
        key, label, d, b, u, unit, src = row
        A.cell(row=r, column=1, value=key)
        A.cell(row=r, column=2, value=label)
        for j, v in enumerate((d, b, u)):
            c = A.cell(row=r, column=3 + j, value=v); c.fill = INFILL
            if unit.startswith("%"): c.number_format = "0.0%"
            elif isinstance(v, (int, float)) and v >= 1000: c.number_format = "#,##0"
        A.cell(row=r, column=6, value=unit)
        A.cell(row=r, column=7, value=src)
        REF[key] = r
    r += 1
A.column_dimensions["A"].width = 12; A.column_dimensions["B"].width = 58
for col in "CDE": A.column_dimensions[col].width = 12
A.column_dimensions["F"].width = 13; A.column_dimensions["G"].width = 90
A.freeze_panes = "C5"

# ---------------------------------------------------------------- Model sheets
SCEN = [("Downside", "C"), ("Base", "D"), ("Upside", "E")]
FIRST = 3  # first month column = C
def mc(m): return L(FIRST + m - 1)  # month m -> column letter

def build_model(name, acol):
    S = wb.create_sheet(f"Model_{name}")
    a = lambda k: f"Assumptions!${acol}${REF[k]}"
    S["A1"] = f"Fasilty – {name} scenario – monthly model (EGP, net of VAT unless stated)"; S["A1"].font = Font(bold=True, size=13)
    S.cell(row=3, column=1, value="Line"); S.cell(row=3, column=2, value="Unit")
    for m in range(1, MONTHS + 1):
        c = S.cell(row=3, column=FIRST + m - 1, value=m); c.font = H; c.fill = HFILL
        c2 = S.cell(row=2, column=FIRST + m - 1, value=f"Y{(m - 1) // 12 + 1}"); c2.font = B
    S["A3"].font = H; S["A3"].fill = HFILL; S["B3"].font = H; S["B3"].fill = HFILL

    lines = []  # (key, label, unit, fn(m)->formula str or None, fmt, bold)
    R = {}
    def add(key, label, unit, fn, fmt="#,##0", bold=False):
        lines.append((key, label, unit, fn, fmt, bold))
    def sec(label): lines.append(("__sec", label, "", None, None, True))
    ref = lambda k, m: f"{mc(m)}{R[k]}"
    prev = lambda k, m: f"{mc(m - 1)}{R[k]}" if m > 1 else "0"

    sec("Drivers")
    add("year", "Year index (0 = year 1)", "", lambda m: f"INT(({mc(m)}$3-1)/12)", "0")
    add("pidx", "Price index", "x", lambda m: f"(1+{a('price_up')})^{ref('year', m)}", "0.00")
    add("cidx", "Cost index", "x", lambda m: f"(1+{a('cost_up')})^{ref('year', m)}", "0.00")
    sec("Funnel")
    add("mkt", "Marketing spend", "EGP", lambda m: f"CHOOSE({ref('year', m)}+1,{a('mkt_y1')},{a('mkt_y2')},{a('mkt_y3')},{a('mkt_y4')})")
    add("paid", "New households – paid channels", "#", lambda m: f"{ref('mkt', m)}/({a('cac')}*{ref('cidx', m)})", "#,##0.0")
    add("refnew", "New households – referrals & street bundles", "#", lambda m: f"{prev('subs', m)}*{a('ref')}", "#,##0.0")
    add("newc", "New households – total", "#", lambda m: f"{ref('paid', m)}+{ref('refnew', m)}", "#,##0.0", True)
    add("newsubs", "New care subscribers", "#", lambda m: f"{ref('newc', m)}*{a('home')}", "#,##0.0")
    add("churned", "Churned subscribers", "#", lambda m: f"{prev('subs', m)}*{a('churn')}", "#,##0.0")
    add("subs", "Active care subscribers (end of month)", "#", lambda m: f"{prev('subs', m)}+{ref('newsubs', m)}-{ref('churned', m)}", "#,##0", True)
    add("orders", "Planting orders (new + repeat)", "#", lambda m: f"{ref('newc', m)}+{prev('subs', m)}*{a('repeat')}", "#,##0.0")
    add("treesp", "Trees planted", "#", lambda m: f"{ref('orders', m)}*{a('trees')}", "#,##0")
    add("b2b", "Active B2B contracts", "#", lambda m: (f"IF({mc(m)}$3>={a('b2b_start')},{prev('b2b', m)}*(1-{a('b2b_churn')})+IF({mc(m)}$3={a('b2b_start')},1,{a('b2b_new')}),0)"), "#,##0.0")
    sec("Revenue (gross, VAT incl.)")
    add("g_plant", "Planting revenue (gross)", "EGP", lambda m: f"{ref('orders', m)}*({a('trees')}*{a('sapling')}+{a('svc')})*(1-{a('disc')})*{ref('pidx', m)}")
    add("g_care", "Care subscription revenue (gross)", "EGP", lambda m: f"{ref('subs', m)}*{a('arpu')}*{ref('pidx', m)}")
    add("g_b2b", "B2B revenue (gross)", "EGP", lambda m: f"{ref('b2b', m)}*{a('b2b_fee')}*{ref('pidx', m)}")
    add("g_tot", "Total gross billings", "EGP", lambda m: f"{ref('g_plant', m)}+{ref('g_care', m)}+{ref('g_b2b', m)}", "#,##0", True)
    sec("Revenue (net of VAT)")
    add("r_plant", "Planting revenue", "EGP", lambda m: f"{ref('g_plant', m)}/(1+{a('vat')})")
    add("r_care", "Care subscription revenue", "EGP", lambda m: f"{ref('g_care', m)}/(1+{a('vat')})")
    add("r_b2b", "B2B revenue", "EGP", lambda m: f"{ref('g_b2b', m)}/(1+{a('vat')})")
    add("rev", "TOTAL REVENUE", "EGP", lambda m: f"{ref('r_plant', m)}+{ref('r_care', m)}+{ref('r_b2b', m)}", "#,##0", True)
    add("mrr", "MRR (care + B2B)", "EGP", lambda m: f"{ref('r_care', m)}+{ref('r_b2b', m)}", "#,##0", True)
    add("arr", "ARR (MRR x 12)", "EGP", lambda m: f"{ref('mrr', m)}*12")
    sec("Cost of revenue")
    add("c_sap", "Saplings (wholesale)", "EGP", lambda m: f"{ref('treesp', m)}*{a('sapling')}*{a('sap_cost')}*{ref('pidx', m)}/(1+{a('vat')})")
    add("c_plant", "Planting crews & materials", "EGP", lambda m: f"({ref('orders', m)}*{a('plant_fix')}+{ref('treesp', m)}*{a('plant_var')})*{ref('cidx', m)}")
    add("c_care", "Gardener visits & consumables", "EGP", lambda m: f"{ref('subs', m)}*{a('visits')}*({a('visit_cost')}+{a('consum')})*{ref('cidx', m)}")
    add("c_repl", "Free replacements (survival guarantee)", "EGP", lambda m: f"{ref('subs', m)}*{a('trees_home')}*{a('mort')}*({a('sapling')}*{a('sap_cost')}+{a('plant_var')})*{ref('cidx', m)}")
    add("c_b2b", "B2B delivery cost", "EGP", lambda m: f"{ref('r_b2b', m)}*(1-{a('b2b_margin')})")
    add("c_pay", "Payment fees", "EGP", lambda m: f"{ref('g_tot', m)}*{a('pay_pct')}+({ref('orders', m)}+{ref('subs', m)})*{a('pay_fix')}")
    add("c_cloud", "Cloud, WhatsApp & software", "EGP", lambda m: f"({a('cloud_base')}+({ref('subs', m)}+{ref('orders', m)})*{a('cloud_user')})*{ref('cidx', m)}")
    add("cogs", "TOTAL COST OF REVENUE", "EGP", lambda m: "+".join(ref(k, m) for k in ["c_sap", "c_plant", "c_care", "c_repl", "c_b2b", "c_pay", "c_cloud"]), "#,##0", True)
    add("gp", "GROSS PROFIT", "EGP", lambda m: f"{ref('rev', m)}-{ref('cogs', m)}", "#,##0", True)
    add("gm", "Gross margin", "%", lambda m: f"IF({ref('rev', m)}=0,0,{ref('gp', m)}/{ref('rev', m)})", "0.0%")
    sec("Operating expenses")
    for k in ["ceo", "ops", "cs", "dev", "sales", "ops2"]:
        add(f"sal_{k}", f"Salary – {k}", "EGP", lambda m, k=k: f"IF({mc(m)}$3>={a('m_' + k)},{a('s_' + k)}*{ref('cidx', m)},0)")
    add("sal", "Salaries incl. social insurance", "EGP", lambda m: f"SUM({mc(m)}{R['sal_ceo']}:{mc(m)}{R['sal_ops2']})*(1+{a('benefits')})", "#,##0", True)
    add("headcount", "Headcount (excl. gardeners)", "#", lambda m: "+".join(f"IF({mc(m)}$3>={a('m_' + k)},1,0)" for k in ["ceo", "ops", "cs", "dev", "sales", "ops2"]), "0")
    add("mkt2", "Marketing", "EGP", lambda m: ref('mkt', m))
    add("opex_o", "Other opex", "EGP", lambda m: f"{a('opex')}*{ref('cidx', m)}")
    add("opex", "TOTAL OPEX", "EGP", lambda m: f"{ref('sal', m)}+{ref('mkt2', m)}+{ref('opex_o', m)}", "#,##0", True)
    sec("P&L and cash")
    add("ebitda", "EBITDA", "EGP", lambda m: f"{ref('gp', m)}-{ref('opex', m)}", "#,##0", True)
    add("taxx", "Income tax (simplified)", "EGP", lambda m: f"MAX(0,{ref('ebitda', m)})*{a('tax')}")
    add("ni", "Net income", "EGP", lambda m: f"{ref('ebitda', m)}-{ref('taxx', m)}", "#,##0", True)
    add("fund", "Equity funding in", "EGP", lambda m: (f"{a('cash0')}+" if m == 1 else "") + f"IF({mc(m)}$3={a('raise_m')},{a('raise')},0)")
    add("cash", "Cash at end of month", "EGP", lambda m: f"{prev('cash', m)}+{ref('ni', m)}+{ref('fund', m)}", "#,##0", True)
    add("burn", "Net burn (if negative net income)", "EGP", lambda m: f"MAX(0,-{ref('ni', m)})")
    add("runway", "Runway at this month's burn", "months", lambda m: f"IF({ref('burn', m)}=0,\"profitable\",{ref('cash', m)}/{ref('burn', m)})", "0.0")
    sec("Unit economics (care subscriber)")
    add("u_cac", "Blended CAC (marketing / all new households)", "EGP", lambda m: f"IF({ref('newc', m)}=0,0,{ref('mkt', m)}/{ref('newc', m)})")
    add("u_arpu", "Net care revenue per subscriber", "EGP/mo", lambda m: f"{a('arpu')}*{ref('pidx', m)}/(1+{a('vat')})")
    add("u_cost", "Direct cost per subscriber", "EGP/mo", lambda m: (f"{a('visits')}*({a('visit_cost')}+{a('consum')})*{ref('cidx', m)}+{a('trees_home')}*{a('mort')}*({a('sapling')}*{a('sap_cost')}+{a('plant_var')})*{ref('cidx', m)}"
                                                                    f"+{a('arpu')}*{ref('pidx', m)}*{a('pay_pct')}+{a('pay_fix')}+{a('cloud_user')}*{ref('cidx', m)}"))
    add("u_gm", "Care gross margin", "%", lambda m: f"({ref('u_arpu', m)}-{ref('u_cost', m)})/{ref('u_arpu', m)}", "0.0%")
    add("u_plantgp", "Gross profit on first planting order", "EGP", lambda m: (f"(({a('trees')}*{a('sapling')}+{a('svc')})*(1-{a('disc')})*{ref('pidx', m)}/(1+{a('vat')}))"
                                                                              f"-({a('trees')}*{a('sapling')}*{a('sap_cost')}*{ref('pidx', m)}/(1+{a('vat')}))-({a('plant_fix')}+{a('trees')}*{a('plant_var')})*{ref('cidx', m)}"))
    add("u_ltv", "LTV (gross profit, care / churn + first order × care share)", "EGP", lambda m: f"({ref('u_arpu', m)}-{ref('u_cost', m)})/{a('churn')}+{ref('u_plantgp', m)}/{a('home')}")
    add("u_ltvcac", "LTV : CAC (per subscriber; CAC / care share)", "x", lambda m: f"IF({ref('u_cac', m)}=0,0,{ref('u_ltv', m)}/({ref('u_cac', m)}/{a('home')}))", "0.0")
    add("u_payback", "CAC payback (months)", "months", lambda m: f"MAX(0,({ref('u_cac', m)}/{a('home')}-{ref('u_plantgp', m)}/{a('home')}))/({ref('u_arpu', m)}-{ref('u_cost', m)})", "0.0")

    row = 4
    for key, label, unit, fn, fmt, bold in lines:
        if key == "__sec":
            c = S.cell(row=row, column=1, value=label); c.font = B
            for col in range(1, FIRST + MONTHS): S.cell(row=row, column=col).fill = SFILL
        else:
            R[key] = row
        row += 1
    # second pass to write formulas (R complete now)
    row = 4
    for key, label, unit, fn, fmt, bold in lines:
        if key != "__sec":
            S.cell(row=row, column=1, value=label).font = Font(bold=bold)
            S.cell(row=row, column=2, value=unit)
            for m in range(1, MONTHS + 1):
                c = S.cell(row=row, column=FIRST + m - 1, value="=" + fn(m))
                c.number_format = fmt
                if bold: c.font = B
        row += 1
    S.column_dimensions["A"].width = 52; S.column_dimensions["B"].width = 8
    for m in range(1, MONTHS + 1): S.column_dimensions[mc(m)].width = 11
    S.freeze_panes = "C4"
    return S, R

MODELS = {}
for name, col in SCEN:
    MODELS[name] = build_model(name, col)

# ---------------------------------------------------------------- Annual summary
Y = wb.create_sheet("Summary", 1)
Y["A1"] = "Fasilty – annual summary by scenario (EGP, net of VAT)"; Y["A1"].font = Font(bold=True, size=14)
metrics = [("rev", "Revenue", "sum"), ("r_care", "  of which care subscriptions", "sum"), ("r_plant", "  of which planting", "sum"),
           ("r_b2b", "  of which B2B", "sum"), ("gp", "Gross profit", "sum"), ("gm", "Gross margin", "ratio:gp/rev"),
           ("opex", "Operating expenses", "sum"), ("ebitda", "EBITDA", "sum"), ("ni", "Net income", "sum"),
           ("cash", "Cash at year end", "end"), ("subs", "Active care subscribers (year end)", "end"),
           ("b2b", "Active B2B contracts (year end)", "end"), ("treesp", "Trees planted in year", "sum"),
           ("arr", "ARR at year end", "end"), ("headcount", "Headcount at year end", "end"),
           ("u_cac", "Blended CAC (avg)", "avg"), ("u_ltv", "LTV (avg)", "avg"), ("u_ltvcac", "LTV:CAC (avg)", "avg"),
           ("u_payback", "CAC payback months (avg)", "avg"), ("u_gm", "Care gross margin (avg)", "avg")]
r = 3
SUMROW = {}
for name, _ in SCEN:
    S, R = MODELS[name]
    sn = S.title
    c = Y.cell(row=r, column=1, value=f"{name} scenario"); c.font = H; c.fill = HFILL
    for yi in range(4):
        cc = Y.cell(row=r, column=2 + yi, value=f"Year {yi + 1}"); cc.font = H; cc.fill = HFILL
    r += 1
    for key, label, how in metrics:
        Y.cell(row=r, column=1, value=label)
        for yi in range(4):
            c1, c2 = mc(yi * 12 + 1), mc(yi * 12 + 12)
            if how == "sum": f = f"=SUM('{sn}'!{c1}{R[key]}:{c2}{R[key]})"
            elif how == "end": f = f"='{sn}'!{c2}{R[key]}"
            elif how == "avg": f = f"=AVERAGE('{sn}'!{c1}{R[key]}:{c2}{R[key]})"
            else: f = f"=IF(SUM('{sn}'!{c1}{R['rev']}:{c2}{R['rev']})=0,0,SUM('{sn}'!{c1}{R['gp']}:{c2}{R['gp']})/SUM('{sn}'!{c1}{R['rev']}:{c2}{R['rev']}))"
            cell = Y.cell(row=r, column=2 + yi, value=f)
            cell.number_format = "0.0%" if key in ("gm", "u_gm") else ("0.0" if key in ("u_ltvcac", "u_payback") else "#,##0")
        SUMROW[(name, key)] = r
        r += 1
    # lowest cash point and month
    Y.cell(row=r, column=1, value="Lowest cash balance (48 months)").font = B
    Y.cell(row=r, column=2, value=f"=MIN('{sn}'!{mc(1)}{R['cash']}:{mc(MONTHS)}{R['cash']})").number_format = "#,##0"
    SUMROW[(name, "mincash")] = r; r += 1
    Y.cell(row=r, column=1, value="First month with positive EBITDA").font = B
    Y.cell(row=r, column=2, value=f"=IFERROR(INDEX('{sn}'!{mc(1)}3:{mc(MONTHS)}3,MATCH(TRUE,INDEX('{sn}'!{mc(1)}{R['ebitda']}:{mc(MONTHS)}{R['ebitda']}>0,0),0)),\"after month 48\")")
    SUMROW[(name, "be")] = r; r += 2
Y.column_dimensions["A"].width = 42
for col in "BCDE": Y.column_dimensions[col].width = 16

# ---------------------------------------------------------------- Cohort retention sheet
C = wb.create_sheet("Retention")
C["A1"] = "Target retention curve for a monthly cohort of care subscribers (feeds M3 report)"; C["A1"].font = Font(bold=True, size=13)
C["A2"] = "Curve = floor + (1 - floor) * decay^month. The floor is where the curve must flatten for the business to work."
C["A4"] = "Parameter"; C["B4"] = "Downside"; C["C4"] = "Base"; C["D4"] = "Upside"
for cell in ("A4", "B4", "C4", "D4"): C[cell].font = H; C[cell].fill = HFILL
C["A5"] = "Floor (share that stays long-term)"; C["B5"] = 0.30; C["C5"] = 0.45; C["D5"] = 0.55
C["A6"] = "Monthly decay of the non-floor part"; C["B6"] = 0.80; C["C6"] = 0.78; C["D6"] = 0.75
for rr in (5, 6):
    for col in "BCD": C[f"{col}{rr}"].fill = INFILL; C[f"{col}{rr}"].number_format = "0%"
C["A8"] = "Month"; C["B8"] = "Downside"; C["C8"] = "Base"; C["D8"] = "Upside"
for cell in ("A8", "B8", "C8", "D8"): C[cell].font = H; C[cell].fill = HFILL
for mth in range(0, 25):
    rr = 9 + mth
    C[f"A{rr}"] = mth
    for col in "BCD":
        C[f"{col}{rr}"] = f"={col}$5+(1-{col}$5)*{col}$6^A{rr}"; C[f"{col}{rr}"].number_format = "0%"
C.column_dimensions["A"].width = 40

wb.save(OUT)
print("saved", OUT, "rows:", {k: v for k, v in list(MODELS['Base'][1].items())[:3]})
