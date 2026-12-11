"""One definition of the customer survey -> (1) Google Apps Script that creates the Google Form and its
response sheet, (2) printable questionnaire (markdown), (3) Survey_Analysis.xlsx whose formulas read
the pasted responses. Question titles are bilingual so Google Sheets column headers match."""
import json, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter as L

OUTDIR = sys.argv[1]; MDOUT = sys.argv[2]

AREAS = ["التجمع الخامس / Fifth Settlement", "التجمع الأول / First Settlement", "الرحاب / Al Rehab", "النرجس / El Narges",
         "الياسمين / El Yasmeen", "القطامية / Katameya", "مدينتي / Madinaty", "الشروق / El Shorouk",
         "المستقبل / Mostakbal City", "مدينة نصر / مصر الجديدة – Nasr City / Heliopolis", "المعادي / Maadi",
         "الشيخ زايد / ٦ أكتوبر – Sheikh Zayed / 6th of October", "مكان آخر / Somewhere else"]
GROUPS = ["أ. صاحب فيلا أو تاون هاوس أو توين هاوس / A. Villa, townhouse or twin-house owner",
          "ب. صاحب شقة بجنينة أو روف أو رصيف قدامها / B. Apartment owner with a garden, roof or sidewalk strip",
          "ج. إدارة كمبوند أو فاسيليتي أو لاندسكيب / C. Compound, facility or landscape management",
          "د. جنايني أو مشتل أو شركة لاندسكيب / D. Gardener, nursery or landscaping company",
          "هـ. شركة (استدامة/CSR) أو مدرسة / E. Company (sustainability/CSR) or school",
          "و. حي أو جمعية أو مبادرة تشجير / F. District, NGO or greening initiative"]
VW = "جنايني يزور بيتك مرتين في الشهر ويرعى لحد ٥ شجرات، ويبعتلك صورة بعد كل زيارة، ولو شجرة ماتت تتزرع غيرها ببلاش. / A gardener visits your home twice a month to care for up to 5 trees, sends you a photo after every visit, and replaces any tree that dies for free."

# (id, page, type, title, help, choices, required)
Q = [
 ("Q0", "start", "mc", "موافقة / Consent",
  "الاستبيان ده لمشروع جامعي في الجامعة الألمانية بالقاهرة (CSEN1096). الإجابات مجهّلة وبتتخزن بأمان، وتقدر تطلب مسحها في أي وقت (قانون حماية البيانات الشخصية ١٥١ لسنة ٢٠٢٠). / This survey is for a German University in Cairo course project (CSEN1096). Answers are anonymised and stored securely; you can ask for deletion at any time (Personal Data Protection Law 151/2020).",
  ["موافق، أكمل / I agree, continue", "غير موافق / I do not agree"], True),
 ("Q1", "start", "mc", "١. أي وصف ينطبق عليك أكتر؟ / 1. Which describes you best?", "", GROUPS, True),
 ("Q2", "start", "list", "٢. في أي منطقة؟ / 2. Which area?", "", AREAS, True),
 ("Q3", "start", "mc", "٣. نوع السكن / 3. Type of home", "",
  ["فيلا / تاون هاوس / توين هاوس – Villa / townhouse / twin house", "شقة بجنينة أرضي – Ground-floor apartment with garden",
   "شقة بروف أو رصيف قدامها – Apartment with roof or sidewalk strip", "شقة من غير أي مساحة خارجية – Apartment with no outdoor space",
   "لا ينطبق (جهة/شركة) – Not applicable (organisation)"], True),
 ("Q4", "start", "mc", "٤. بقالك قد إيه في السكن ده؟ / 4. How long have you lived there?", "",
  ["أقل من سنة / < 1 year", "١–٣ سنين / 1–3 years", "٣–٥ سنين / 3–5 years", "أكتر من ٥ / > 5 years", "لا ينطبق / N/A"], False),
 # Homeowner page
 ("Q5", "home", "mc", "٥. في آخر سنتين، زرعت شجرة أو نبات كبير عند بيتك؟ / 5. In the last 2 years, did you plant a tree or large plant at your home?", "",
  ["أيوه، جوه البيت (جنينة/روف/مدخل) / Yes, inside (garden/roof/entrance)", "أيوه، بره على الرصيف / Yes, outside on the sidewalk",
   "الاتنين / Both", "لأ / No"], True),
 ("Q6", "home", "text", "٦. كام شجرة تقريبًا؟ (رقم) / 6. Roughly how many trees? (number)", "اكتب ٠ لو مفيش / Write 0 if none", None, False),
 ("Q7", "home", "mc", "٧. جبت الشتلة منين؟ / 7. Where did you get the sapling?", "",
  ["مشتل / Nursery", "شركة لاندسكيب / Landscaping company", "الكمبوند أو الحي / Compound or district", "هدية أو مبادرة / Gift or initiative",
   "مكانش فيه / Not applicable"], False),
 ("Q8", "home", "mc", "٨. إيه اللي حصل لآخر شجرة زرعتها؟ / 8. What happened to the last tree you planted?", "",
  ["عايشة وكويسة / Alive and healthy", "عايشة بس ضعيفة / Alive but weak", "ماتت في أول سنة / Died within the first year",
   "ماتت بعد كده / Died later", "مش عارف / Don't know", "مزرعتش / Didn't plant"], True),
 ("Q9", "home", "cb", "٩. مين بيرعى الجنينة أو الشجر دلوقتي؟ (اختار كل اللي ينطبق) / 9. Who looks after your garden or trees today? (all that apply)", "",
  ["أنا أو العيلة / Me or family", "البواب / The doorman (bawab)", "جنايني باليومية أو بالشهر / A freelance gardener",
   "شركة لاندسكيب / A landscaping company", "الكمبوند / The compound", "محدش / Nobody"], True),
 ("Q10", "home", "mc", "١٠. بتدفع كام في الشهر لحد يرعى الجنينة؟ / 10. How much do you pay per month for someone to look after your garden?", "",
  ["مبدفعش / I don't pay anyone", "أقل من ٥٠٠ ج / < EGP 500", "٥٠٠–١٠٠٠ ج / EGP 500–1,000", "١٠٠٠–٢٠٠٠ ج / EGP 1,000–2,000",
   "٢٠٠٠–٤٠٠٠ ج / EGP 2,000–4,000", "أكتر من ٤٠٠٠ ج / > EGP 4,000"], True),
 ("Q11", "home", "mc", "١١. في آخر ٦ شهور، كام مرة الجنايني مجاش أو الشغل كان وحش؟ / 11. In the last 6 months, how many times did the gardener not show up or do poor work?", "",
  ["ولا مرة / Never", "١–٢ / 1–2 times", "٣–٥ / 3–5 times", "أكتر من ٥ / More than 5", "لا ينطبق / N/A"], False),
 ("Q12", "home", "num", "١٢. بكام في الشهر هتحس إن الخدمة دي رخيصة لدرجة إنك تشك في جودتها؟ (جنيه) / 12. At what monthly price would this be so cheap you'd doubt its quality? (EGP)", VW, None, False),
 ("Q13", "home", "num", "١٣. بكام في الشهر هتعتبرها لقطة (سعر كويس)؟ (جنيه) / 13. At what monthly price would it be a bargain? (EGP)", VW, None, False),
 ("Q14", "home", "num", "١٤. بكام في الشهر تبتدي تحس إنها غالية بس ممكن تفكر فيها؟ (جنيه) / 14. At what monthly price would it start to feel expensive, but you'd still consider it? (EGP)", VW, None, False),
 ("Q15", "home", "num", "١٥. بكام في الشهر هتكون غالية جدًا ومش هتشتريها؟ (جنيه) / 15. At what monthly price would it be too expensive to consider? (EGP)", VW, None, False),
 ("Q16", "home", "cb", "١٦. بتحب تدفع إزاي؟ / 16. How do you prefer to pay?", "",
  ["كارت بنك / Bank card", "إنستاباي / InstaPay", "فوري / Fawry", "محفظة موبايل / Mobile wallet", "كاش / Cash"], False),
 ("Q17", "home", "para", "١٧. آخر مرة شجرة أو نبات مات عندك، إيه اللي حصل وإيه أكتر حاجة ضايقتك؟ / 17. The last time a tree or plant died at your home, what happened and what frustrated you most?", "", None, False),
 # Organisation page
 ("Q18", "org", "para", "١٨. الشجر واللاندسكيب بيترعى إزاي عندكم دلوقتي؟ (مين، كل قد إيه، بكام) / 18. How are trees and landscaping looked after in your organisation today? (who, how often, cost)", "", None, False),
 ("Q19", "org", "mc", "١٩. ميزانية رعاية الشجر واللاندسكيب في السنة تقريبًا / 19. Approximate yearly budget for tree and landscape care", "",
  ["أقل من ١٠٠ ألف / < EGP 100k", "١٠٠–٥٠٠ ألف / EGP 100–500k", "٥٠٠ ألف – ٢ مليون / EGP 0.5–2M", "أكتر من ٢ مليون / > EGP 2M", "مش عارف / Don't know"], False),
 ("Q20", "org", "para", "٢٠. إيه أكبر مشكلة في رعاية الشجر عندكم؟ آخر مرة حصلت إمتى؟ / 20. What is the biggest problem with tree care for you? When did it last happen?", "", None, False),
 # Follow-up page
 ("Q21", "follow", "mc", "٢١. تحب نتواصل معاك لمعاينة مجانية لما نبدأ في منطقتك؟ / 21. Would you like a free site visit when we start in your area?", "",
  ["أيوه، احجزلي / Yes, book me", "ممكن / Maybe", "لأ / No"], False),
 ("Q22", "follow", "mc", "٢٢. مستعد لمكالمة ١٥ دقيقة مع مؤسس المشروع؟ / 22. Are you open to a 15-minute call with the founder?", "", ["أيوه / Yes", "لأ / No"], False),
 ("Q23", "follow", "text", "٢٣. رقم واتساب (اختياري) / 23. WhatsApp number (optional)", "هيُستخدم للتواصل بخصوص المشروع بس / Used only to contact you about this project", None, False),
 ("Q24", "follow", "mc", "٢٤. توافق إن دكتورة المادة تتواصل معاك للتأكد إن الاستبيان ده حقيقي؟ / 24. Do you agree that the course instructor may contact you to verify this response is real?", "",
  ["أيوه / Yes", "لأ / No"], True),
]

TITLE = "فسيلتي – استبيان زراعة الأشجار ورعايتها عند البيوت | Fasilty – Home Tree Planting & Care Survey"
DESC = ("استبيان قصير (٥ دقايق) لمشروع في الجامعة الألمانية بالقاهرة عن تجربة الناس مع زراعة الأشجار ورعايتها في القاهرة الكبرى. مفيش إجابات صح وغلط، يهمنا اللي حصل فعلًا.\n"
        "A short (5-minute) survey for a German University in Cairo project about people's real experience planting and caring for trees in Greater Cairo. There are no right or wrong answers; we care about what actually happened.")

# ------------------------------------------------------------ Apps Script
def js(s): return json.dumps(s, ensure_ascii=False)
gs = [
 "/**",
 " * Fasilty survey: creates the Google Form AND its linked response spreadsheet in your Google Drive.",
 " * How to use (2 minutes):",
 " *  1. Go to https://script.google.com and click 'New project'.",
 " *  2. Delete everything in the editor and paste this whole file.",
 " *  3. Click Save, choose the function 'createFasiltySurvey' and click Run.",
 " *  4. Approve the permissions (it only creates a form and a sheet in your Drive).",
 " *  5. Open 'Execution log': it prints the link to share and the edit link.",
 " */",
 "function createFasiltySurvey() {",
 f"  var form = FormApp.create({js(TITLE)});",
 f"  form.setDescription({js(DESC)});",
 "  form.setCollectEmail(false);",
 "  form.setLimitOneResponsePerUser(false);",
 "  form.setProgressBar(true);",
 "  form.setConfirmationMessage('شكرًا جدًا! 🌳 Thank you very much!');",
 "",
 "  // Pages (sections)",
]
body = []
def add_item(q, var):
    qid, page, typ, title, help_, choices, req = q
    lines = []
    if typ in ("mc", "list", "cb"):
        meth = {"mc": "addMultipleChoiceItem", "list": "addListItem", "cb": "addCheckboxItem"}[typ]
        lines.append(f"  var {var} = form.{meth}().setTitle({js(title)}).setRequired({str(req).lower()});")
    elif typ == "text" or typ == "num":
        lines.append(f"  var {var} = form.addTextItem().setTitle({js(title)}).setRequired({str(req).lower()});")
        if typ == "num":
            lines.append(f"  {var}.setValidation(FormApp.createTextValidation().requireNumberBetween(0, 100000).setHelpText('اكتب رقم بالجنيه / Enter a number in EGP').build());")
    elif typ == "para":
        lines.append(f"  var {var} = form.addParagraphTextItem().setTitle({js(title)}).setRequired({str(req).lower()});")
    if help_:
        lines.append(f"  {var}.setHelpText({js(help_)});")
    return lines

# page 1 items
for q in Q:
    if q[1] == "start" and q[0] not in ("Q0", "Q1"):
        pass
body.append("  var q0 = form.addMultipleChoiceItem().setTitle(" + js(Q[0][3]) + ").setHelpText(" + js(Q[0][4]) + ").setRequired(true);")
body.append("  var q1 = form.addMultipleChoiceItem().setTitle(" + js(Q[1][3]) + ").setRequired(true);")
for q in Q[2:]:
    if q[1] == "start": body += add_item(q, q[0].lower())
body.append(f"  var pHome = form.addPageBreakItem().setTitle({js('تجربتك مع الشجر في البيت / Your experience with trees at home')});")
for q in Q:
    if q[1] == "home": body += add_item(q, q[0].lower())
body.append(f"  var pOrg = form.addPageBreakItem().setTitle({js('أسئلة للجهات والشركات / Questions for organisations')});")
for q in Q:
    if q[1] == "org": body += add_item(q, q[0].lower())
body.append(f"  var pFollow = form.addPageBreakItem().setTitle({js('خطوة أخيرة / One last step')});")
for q in Q:
    if q[1] == "follow": body += add_item(q, q[0].lower())
body += [
 "",
 "  // Branching: consent 'No' ends the form; groups A-B go to the homeowner page, C-F to the organisation page.",
 "  q0.setChoices([q0.createChoice(" + js(Q[0][5][0]) + ", FormApp.PageNavigationType.CONTINUE), q0.createChoice(" + js(Q[0][5][1]) + ", FormApp.PageNavigationType.SUBMIT)]);",
 "  q1.setChoices([",
]
for i, g in enumerate(GROUPS):
    body.append(f"    q1.createChoice({js(g)}, {'pHome' if i < 2 else 'pOrg'}){',' if i < len(GROUPS) - 1 else ''}")
body += [
 "  ]);",
 "  pOrg.setGoToPage(pFollow);   // after the homeowner page, skip the organisation page",
 "",
 "  // Choices for the other questions",
]
for q in Q:
    if q[2] in ("mc", "list", "cb") and q[0] not in ("Q0", "Q1"):
        body.append(f"  {q[0].lower()}.setChoiceValues({js(q[5])});")
body += [
 "",
 "  // Response spreadsheet",
 "  var ss = SpreadsheetApp.create('Fasilty – Survey responses (raw)');",
 "  form.setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId());",
 "  Logger.log('Share this link with respondents: ' + form.getPublishedUrl());",
 "  Logger.log('Edit the form: ' + form.getEditUrl());",
 "  Logger.log('Responses spreadsheet: ' + ss.getUrl());",
 "}",
]
open(f"{OUTDIR}/Google_Form_Script.gs", "w").write("\n".join(gs + body) + "\n")

# ------------------------------------------------------------ Printable questionnaire
md = ["---", f"title: \"Fasilty — Survey questionnaire (Google Form content)\"",
      "subtitle: \"The same questions the Apps Script creates. Use it for paper or phone interviews too.\"", "---", "",
      "**How to create the live Google Form:** open Google_Form_Script.gs and follow the 5 steps at its top. "
      "It creates the form *and* a linked response sheet in your Google Drive. Then share the form link "
      "using Outreach_Messages.pdf, aiming for 30 real respondents per Recruitment_Plan_30.xlsx.", "",
      "**Branching:** groups A–B answer *Your experience with trees at home*; groups C–F answer *Questions for organisations*; everyone ends with *One last step*. "
      "Questions 12–15 are a Van Westendorp price-sensitivity set.", "",
      f"**Intro:** {DESC}", ""]
pages = {"start": "Section 1: About you", "home": "Section 2: Your experience with trees at home (groups A–B)",
         "org": "Section 3: Questions for organisations (groups C–F)", "follow": "Section 4: One last step"}
cur = None
for qid, page, typ, title, help_, choices, req in Q:
    if page != cur:
        md += ["", f"## {pages[page]}", ""]; cur = page
    kind = {"mc": "one choice", "list": "drop-down", "cb": "tick all that apply", "text": "short answer", "num": "number (EGP)", "para": "paragraph"}[typ]
    md.append(f"**{title}**{' *(required)*' if req else ''} — _{kind}_  ")
    if help_ and qid != "Q12" and qid not in ("Q13", "Q14", "Q15"): md.append(f"_{help_}_  ")
    if qid == "Q12": md.append(f"_Service described for Q12–Q15: {VW}_  ")
    if choices:
        md.append("")
        for c in choices: md.append(f"- ☐ {c}")
    md.append("")
open(MDOUT, "w").write("\n".join(md))

# ------------------------------------------------------------ Analysis workbook
H = Font(bold=True, color="FFFFFF"); HF = PatternFill("solid", fgColor="1F5E3B"); IN = PatternFill("solid", fgColor="FFF7D6")
wb = Workbook(); R = wb.active; R.title = "Responses"
cols = ["Timestamp"] + [q[3] for q in Q]
for i, c in enumerate(cols, 1):
    cell = R.cell(row=1, column=i, value=c); cell.font = H; cell.fill = HF; cell.alignment = Alignment(wrap_text=True, vertical="top")
    R.column_dimensions[L(i)].width = 22
R.row_dimensions[1].height = 90
COL = {q[0]: L(i + 2) for i, q in enumerate(Q)}  # Q0 is column B
NROWS = 300
# helper columns
hx = len(cols) + 2
helpers = [("Range includes EGP 300? (helper)", lambda r: f'=IF(OR({COL["Q13"]}{r}="",{COL["Q14"]}{r}=""),"",IF(AND(VALUE({COL["Q13"]}{r})<=300,VALUE({COL["Q14"]}{r})>=300),1,0))'),
           ("Range includes EGP 380? (helper)", lambda r: f'=IF(OR({COL["Q13"]}{r}="",{COL["Q14"]}{r}=""),"",IF(AND(VALUE({COL["Q13"]}{r})<=380,VALUE({COL["Q14"]}{r})>=380),1,0))'),
           ("Q12 as number (helper)", lambda r: f'=IF({COL["Q12"]}{r}="","",VALUE({COL["Q12"]}{r}))'),
           ("Q13 as number (helper)", lambda r: f'=IF({COL["Q13"]}{r}="","",VALUE({COL["Q13"]}{r}))'),
           ("Q14 as number (helper)", lambda r: f'=IF({COL["Q14"]}{r}="","",VALUE({COL["Q14"]}{r}))'),
           ("Q15 as number (helper)", lambda r: f'=IF({COL["Q15"]}{r}="","",VALUE({COL["Q15"]}{r}))'),
           ("ICP? (A or B and in New Cairo/Madinaty/Shorouk) (helper)", lambda r: f'=IF({COL["Q1"]}{r}="","",IF(AND(OR(LEFT({COL["Q1"]}{r},2)="أ.",LEFT({COL["Q1"]}{r},2)="ب."),ISNUMBER(MATCH({COL["Q2"]}{r},Lists!$A$2:$A$10,0))),1,0))')]
for j, (name, fn) in enumerate(helpers):
    c = R.cell(row=1, column=hx + j, value=name); c.font = H; c.fill = PatternFill("solid", fgColor="257DE0"); c.alignment = Alignment(wrap_text=True)
    R.column_dimensions[L(hx + j)].width = 18
    for r in range(2, NROWS + 2):
        R.cell(row=r, column=hx + j, value=fn(r))
HCOL = [L(hx), L(hx + 1), L(hx + 6)]
NUMCOL = {"Q12": L(hx + 2), "Q13": L(hx + 3), "Q14": L(hx + 4), "Q15": L(hx + 5)}
R.freeze_panes = "B2"

Lst = wb.create_sheet("Lists")
Lst["A1"] = "ICP areas (East Cairo new cities)"; Lst["A1"].font = Font(bold=True)
for i, a in enumerate(AREAS[:9], 2): Lst.cell(row=i, column=1, value=a)

A = wb.create_sheet("Analysis", 0)
A["A1"] = "Fasilty – survey analysis (fills in automatically from the Responses sheet)"; A["A1"].font = Font(bold=True, size=14)
A["A2"] = ("How to use: in the Google Sheet the form created, select all rows (File → Download → .xlsx or copy), then paste the "
           "data rows under the header in 'Responses' starting at A2. Don't type answers yourself: only real responses count.")
A["A2"].alignment = Alignment(wrap_text=True); A.merge_cells("A2:D2"); A.row_dimensions[2].height = 45
rng = lambda q: f"Responses!{COL[q]}$2:{COL[q]}${NROWS + 1}"
r = 4
def head(t):
    global r
    for col in range(1, 5):
        A.cell(row=r, column=col).fill = HF
    c = A.cell(row=r, column=1, value=t); c.font = H
    A.cell(row=r, column=2, value="Count / value").font = H; A.cell(row=r, column=3, value="% of answered / n").font = H
    r += 1
A.cell(row=r, column=1, value="Total responses").font = Font(bold=True)
A.cell(row=r, column=2, value=f"=COUNTA(Responses!A$2:A${NROWS + 1})"); TOT = f"$B${r}"; r += 1
A.cell(row=r, column=1, value="Consented").font = Font(bold=True)
A.cell(row=r, column=2, value=f'=COUNTIF({rng("Q0")},"موافق*")'); r += 1
A.cell(row=r, column=1, value="ICP respondents (groups A–B in East Cairo new cities)").font = Font(bold=True)
A.cell(row=r, column=2, value=f"=SUM(Responses!{HCOL[2]}$2:{HCOL[2]}${NROWS + 1})"); r += 2

def dist(qid, label, contains=False):
    global r
    head(label)
    q = next(x for x in Q if x[0] == qid)
    start = r
    for ch in q[5]:
        A.cell(row=r, column=1, value=ch)
        crit = f'"*{ch.split(" / ")[-1]}*"' if contains else f'"{ch}"'
        A.cell(row=r, column=2, value=f"=COUNTIF({rng(qid)},{crit})")
        A.cell(row=r, column=3, value=f"=IF(COUNTA({rng(qid)})=0,0,B{r}/COUNTA({rng(qid)}))").number_format = "0%"
        r += 1
    r += 1

dist("Q1", "Stakeholder group (Q1) – quota check: A 12, B 6, C 4, D 3, E 3, F 2")
dist("Q2", "Area (Q2)")
dist("Q5", "Planted in the last 2 years (Q5)")
dist("Q8", "What happened to the last tree (Q8) – RISK #2: died within first year")
dist("Q9", "Who looks after the garden today (Q9, multi-select)", contains=True)
dist("Q10", "Monthly spend on garden care (Q10) – price anchor")
dist("Q11", "Gardener no-shows / poor work, last 6 months (Q11)")
dist("Q16", "Preferred payment (Q16, multi-select)", contains=True)
dist("Q21", "Free site visit request (Q21) – commitment signal")

head("Willingness to pay – Van Westendorp (Q12–Q15), EGP per month")
for qid, lab in [("Q12", "Too cheap (median)"), ("Q13", "Bargain (median)"), ("Q14", "Getting expensive (median)"), ("Q15", "Too expensive (median)")]:
    A.cell(row=r, column=1, value=lab)
    nr = f"Responses!{NUMCOL[qid]}$2:{NUMCOL[qid]}${NROWS + 1}"
    A.cell(row=r, column=2, value=f'=IFERROR(MEDIAN({nr}),"")'); A.cell(row=r, column=3, value=f"=COUNT({nr})"); r += 1
A.cell(row=r, column=1, value="Share whose acceptable range (bargain → expensive) includes EGP 300 – RISK #1 threshold ≥ 60%")
A.cell(row=r, column=2, value=f"=SUM(Responses!{HCOL[0]}$2:{HCOL[0]}${NROWS + 1})")
A.cell(row=r, column=3, value=f"=IF(COUNT(Responses!{HCOL[0]}$2:{HCOL[0]}${NROWS + 1})=0,0,B{r}/COUNT(Responses!{HCOL[0]}$2:{HCOL[0]}${NROWS + 1}))").number_format = "0%"; r += 1
A.cell(row=r, column=1, value="Share whose acceptable range includes EGP 380 (Care Plus)")
A.cell(row=r, column=2, value=f"=SUM(Responses!{HCOL[1]}$2:{HCOL[1]}${NROWS + 1})")
A.cell(row=r, column=3, value=f"=IF(COUNT(Responses!{HCOL[1]}$2:{HCOL[1]}${NROWS + 1})=0,0,B{r}/COUNT(Responses!{HCOL[1]}$2:{HCOL[1]}${NROWS + 1}))").number_format = "0%"; r += 2

head("Key numbers to copy into the reports")
A.cell(row=r, column=1, value="% whose last tree died within the first year (Q8) – RISK #2 threshold ≥ 35% incl. 'weak'")
A.cell(row=r, column=3, value=f'=IF(COUNTA({rng("Q8")})-COUNTIF({rng("Q8")},"*Didn\'t plant*")=0,0,(COUNTIF({rng("Q8")},"*Died within*")+COUNTIF({rng("Q8")},"*weak*"))/(COUNTA({rng("Q8")})-COUNTIF({rng("Q8")},"*Didn\'t plant*")))').number_format = "0%"; r += 1
A.cell(row=r, column=1, value="% who pay someone monthly for garden care (Q10)")
A.cell(row=r, column=3, value=f'=IF(COUNTA({rng("Q10")})=0,0,1-COUNTIF({rng("Q10")},"*don\'t pay*")/COUNTA({rng("Q10")}))').number_format = "0%"; r += 1
A.cell(row=r, column=1, value="% who asked to book a free site visit (Q21)")
A.cell(row=r, column=3, value=f'=IF(COUNTA({rng("Q21")})=0,0,COUNTIF({rng("Q21")},"*book me*")/COUNTA({rng("Q21")}))').number_format = "0%"; r += 1
A.column_dimensions["A"].width = 95; A.column_dimensions["B"].width = 12; A.column_dimensions["C"].width = 16
wb.save(f"{OUTDIR}/Survey_Analysis.xlsx")
print("survey built", len(Q), "questions")
