"""Cap table (live formulas), 30-respondent recruitment tracker and interview log template."""
import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
ROOT = sys.argv[1]
H = Font(bold=True, color="FFFFFF"); HF = PatternFill("solid", fgColor="1F5E3B"); IN = PatternFill("solid", fgColor="FFF7D6"); B = Font(bold=True)
def header(ws, row, vals, widths=None):
    for i, v in enumerate(vals, 1):
        c = ws.cell(row=row, column=i, value=v); c.font = H; c.fill = HF; c.alignment = Alignment(wrap_text=True, vertical="top")
    if widths:
        for i, w in enumerate(widths): ws.column_dimensions[chr(65 + i)].width = w

# ---------------- Cap table
wb = Workbook(); ws = wb.active; ws.title = "Cap table"
ws["A1"] = "Fasilty – capitalisation table (pre-seed SAFE conversion + illustrative seed)"; ws["A1"].font = Font(bold=True, size=14)
ws["A3"] = "Inputs"; ws["A3"].font = B
inputs = [("Founder shares (Mohamed Waheed)", 9000000), ("Option pool created pre-money", 1000000),
          ("Pre-seed SAFE amount (EGP)", 3000000), ("SAFE post-money valuation cap (EGP)", 15000000),
          ("Seed round amount (EGP, illustrative)", 15000000), ("Seed pre-money valuation (EGP, illustrative)", 60000000),
          ("Option pool top-up target after seed (% post)", 0.10)]
for i, (k, v) in enumerate(inputs, 4):
    ws.cell(row=i, column=1, value=k); c = ws.cell(row=i, column=2, value=v); c.fill = IN
    c.number_format = "0%" if v < 1 else "#,##0"
# rows 4..10 -> B4 founder, B5 pool, B6 safe amt, B7 cap, B8 seed amt, B9 seed pre, B10 pool target
ws["A12"] = "Pre-seed (SAFE converts at the post-money cap)"; ws["A12"].font = B
header(ws, 13, ["Holder", "Shares pre-money", "% pre", "Shares post pre-seed", "% post pre-seed"], [52, 20, 12, 22, 16])
ws["A14"] = "Mohamed Waheed (founder; 4-yr vesting, 1-yr cliff)"; ws["B14"] = "=B4"; ws["D14"] = "=B14"
ws["A15"] = "Employee option pool"; ws["B15"] = "=B5"; ws["D15"] = "=B15"
ws["A16"] = "Pre-seed SAFE investors"; ws["B16"] = 0
ws["D16"] = "=(B14+B15)*(B6/B7)/(1-B6/B7)"   # post-money SAFE: investor % = amount / post cap
ws["A17"] = "Total"; ws["A17"].font = B; ws["B17"] = "=SUM(B14:B16)"; ws["D17"] = "=SUM(D14:D16)"
for r in range(14, 18):
    ws[f"C{r}"] = f"=B{r}/B$17"; ws[f"E{r}"] = f"=D{r}/D$17"
    for col in "BD": ws[f"{col}{r}"].number_format = "#,##0"
    for col in "CE": ws[f"{col}{r}"].number_format = "0.0%"
ws["A18"] = "Pre-money valuation (EGP)"; ws["B18"] = "=B7-B6"; ws["B18"].number_format = "#,##0"
ws["A19"] = "Price per share at conversion (EGP)"; ws["B19"] = "=B7/D17"; ws["B19"].number_format = "0.000"
ws["A20"] = "Check: SAFE value at conversion = amount"; ws["B20"] = "=D16*B19"; ws["B20"].number_format = "#,##0"

ws["A22"] = "Seed round (illustrative, priced; pool topped up pre-money)"; ws["A22"].font = B
header(ws, 23, ["Holder", "Shares before seed", "New shares", "Shares post seed", "% post seed"])
ws["A24"] = "Mohamed Waheed"; ws["B24"] = "=D14"
ws["A25"] = "Employee option pool (incl. top-up)"; ws["B25"] = "=D15"
ws["A26"] = "Pre-seed investors"; ws["B26"] = "=D16"
ws["A27"] = "Seed investors"; ws["B27"] = 0
ws["A28"] = "Total"; ws["A28"].font = B
# seed price = pre-money / (pre-seed fully diluted + pool top-up). Pool top-up X so pool = target of post.
# post total T = (S0 + X) / (1 - seedpct) where seedpct = amt/(pre+amt); pool target: (P + X) = target*T
ws["F23"] = "Workings"; ws["F23"].font = B
ws["F24"] = "Seed investor % post"; ws["G24"] = "=B8/(B9+B8)"
ws["F25"] = "Shares before seed (S0)"; ws["G25"] = "=D17"
ws["F26"] = "Pool top-up shares (X)"; ws["G26"] = "=MAX(0,(B10*G25/(1-G24)-D15)/(1-B10/(1-G24)))"
ws["F27"] = "Post-seed total shares"; ws["G27"] = "=(G25+G26)/(1-G24)"
ws["F28"] = "Seed price per share (EGP)"; ws["G28"] = "=B9/(G25+G26)"
ws["C24"] = 0; ws["C25"] = "=G26"; ws["C26"] = 0; ws["C27"] = "=G27-G25-G26"
for r in range(24, 28): ws[f"D{r}"] = f"=B{r}+C{r}"
ws["B28"] = "=SUM(B24:B27)"; ws["C28"] = "=SUM(C24:C27)"; ws["D28"] = "=SUM(D24:D27)"
for r in range(24, 29):
    ws[f"E{r}"] = f"=D{r}/D$28"; ws[f"E{r}"].number_format = "0.0%"
    for col in "BCD": ws[f"{col}{r}"].number_format = "#,##0"
for r in range(24, 29): ws[f"G{r}"].number_format = "#,##0.000" if r in (24, 28) else "#,##0"
ws["G24"].number_format = "0.0%"; ws.column_dimensions["F"].width = 28; ws.column_dimensions["G"].width = 16
ws["A30"] = ("Notes: a post-money SAFE fixes the investor's percentage at amount ÷ cap (EGP 3M ÷ 15M = 20%) before any later round. "
             "Founder shares are subject to reverse vesting (Legal/Founders_Agreement). The seed round is illustrative only.")
ws["A30"].alignment = Alignment(wrap_text=True); ws.merge_cells("A30:G31"); ws.row_dimensions[30].height = 40
wb.save(f"{ROOT}/Financials/Fasilty_Cap_Table.xlsx")

# ---------------- Recruitment tracker (30 slots, names left blank on purpose)
wb = Workbook(); ws = wb.active; ws.title = "Recruitment (30)"
ws["A1"] = "Fasilty – survey & interview recruitment tracker (30 real respondents)"; ws["A1"].font = Font(bold=True, size=14)
ws["A2"] = ("Fill in one row per REAL person you contact. Keep the full name and phone here privately; in the data room share "
            "only the anonymised ID. Never invent a respondent: the instructor may contact them (with consent) to verify.")
ws["A2"].alignment = Alignment(wrap_text=True); ws.merge_cells("A2:L2"); ws.row_dimensions[2].height = 40
cols = ["ID", "Group (quota)", "Target profile", "Where to find", "Name (private)", "Phone / contact (private)", "Area",
        "Date contacted", "Channel used", "Survey done?", "Interview done?", "Consent to verify?", "Notes"]
header(ws, 4, cols, [7, 30, 44, 40, 20, 20, 16, 13, 16, 12, 13, 13, 30])
plan = ([("A. Villa/townhouse owner", "Owner-occupier, villa/townhouse/twin house, has planted before", "Compound WhatsApp/Facebook groups")] * 12 +
        [("B. Apartment with garden/roof/sidewalk", "Ground-floor or roof apartment owner in New Cairo", "Neighbourhood Facebook groups")] * 6 +
        [("C. Compound / facility management", "Facility manager or landscape supervisor of a New Cairo compound", "Compound office, LinkedIn")] * 4 +
        [("D. Gardener / nursery / landscaper", "Freelance gardener, nursery owner or landscaping company", "Nurseries in New Cairo; gardeners in compounds")] * 3 +
        [("E. Company CSR / school", "Sustainability/CSR lead or school administrator", "LinkedIn, GUC alumni")] * 3 +
        [("F. District / NGO / initiative", "Greening NGO, 100 Million Trees volunteer, district staff", "NGOs, university environment clubs")] * 2)
yn = DataValidation(type="list", formula1='"Yes,No,Pending"', allow_blank=True); ws.add_data_validation(yn)
for i, (g, prof, where) in enumerate(plan, 1):
    r = 4 + i
    ws.cell(row=r, column=1, value=f"R{i:02d}"); ws.cell(row=r, column=2, value=g); ws.cell(row=r, column=3, value=prof); ws.cell(row=r, column=4, value=where)
    for col in range(5, 14): ws.cell(row=r, column=col).fill = IN
    for col in ("J", "K", "L"): yn.add(f"{col}{r}")
ws.cell(row=36, column=2, value="Surveys done").font = B; ws["J36"] = '=COUNTIF(J5:J34,"Yes")'
ws.cell(row=37, column=2, value="Interviews done").font = B; ws["K37"] = '=COUNTIF(K5:K34,"Yes")'
ws.freeze_panes = "B5"
wb.save(f"{ROOT}/Evidence/Recruitment_Plan_30.xlsx")

# ---------------- Interview log template
wb = Workbook(); ws = wb.active; ws.title = "Interview log"
ws["A1"] = "Fasilty – customer interview log (anonymised) · The Mom Test"; ws["A1"].font = Font(bold=True, size=14)
ws["A2"] = "One row per real interview. IDs match Recruitment_Plan_30. Facts and numbers about PAST behaviour, plus exact quotes."
cols = ["ID", "Date", "Interviewer", "Segment", "Area", "Home type", "Last tree planted (when, what, cost)",
        "What happened to it", "Who cares for garden now / monthly cost", "Last time it went wrong", "Exact quote(s)",
        "Surprise / assumption changed", "Commitment (site visit, deposit, intro)", "Consent to verify"]
header(ws, 4, cols, [7, 12, 16, 22, 16, 16, 30, 24, 30, 30, 40, 30, 26, 14])
for r in range(5, 25):
    for c in range(1, 15): ws.cell(row=r, column=c).fill = IN
ws.freeze_panes = "B5"
wb.save(f"{ROOT}/Evidence/Interview_Log.xlsx")
print("sheets built")
