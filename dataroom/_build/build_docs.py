"""Markdown sources -> styled .docx (pandoc + python-docx) -> .pdf (LibreOffice)."""
import subprocess, os, sys, shutil
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = os.path.abspath(sys.argv[1]); B = os.path.join(ROOT, "_build"); MD = os.path.join(B, "md")
REF = os.path.join(B, "reference.docx")
GREEN = RGBColor(0x1F, 0x5E, 0x3B)

# reference doc with house styles
with open(REF, "wb") as f:
    f.write(subprocess.run(["pandoc", "--print-default-data-file", "reference.docx"], capture_output=True, check=True).stdout)
d = Document(REF)
for st in d.styles:
    try:
        if st.type == 1 and st.font is not None:
            st.font.name = "DejaVu Sans"
            rpr = st.element.get_or_add_rPr(); rf = rpr.find(qn("w:rFonts"))
            if rf is None: rf = OxmlElement("w:rFonts"); rpr.append(rf)
            for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"): rf.set(qn(a), "DejaVu Sans")
    except Exception: pass
sizes = {"Normal": 9.5, "Body Text": 9.5, "First Paragraph": 9.5, "Compact": 9, "Title": 20, "Subtitle": 12, "Author": 10,
         "Heading 1": 15, "Heading 2": 12, "Heading 3": 10.5, "Block Text": 9.5}
for name, sz in sizes.items():
    try:
        st = d.styles[name]; st.font.size = Pt(sz)
        if name.startswith("Heading") or name == "Title": st.font.color.rgb = GREEN; st.font.bold = True
        if name in ("Body Text", "First Paragraph"): st.paragraph_format.space_after = Pt(5)
    except KeyError: pass
for sec in d.sections:
    sec.left_margin = sec.right_margin = Cm(1.9); sec.top_margin = sec.bottom_margin = Cm(1.7)
d.save(REF)

def border_tables(path):
    doc = Document(path)
    for t in doc.tables:
        tblPr = t._tbl.tblPr
        borders = OxmlElement("w:tblBorders")
        for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
            e = OxmlElement(f"w:{edge}"); e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:color"), "BBBBBB"); borders.append(e)
        tblPr.append(borders)
        for i, row in enumerate(t.rows):
            for cell in row.cells:
                if i == 0:
                    tcPr = cell._tc.get_or_add_tcPr(); shd = OxmlElement("w:shd")
                    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), "E8F3EC"); tcPr.append(shd)
                for p in cell.paragraphs:
                    p.paragraph_format.space_after = Pt(1)
                    for r in p.runs: r.font.size = Pt(8.5)
    doc.save(path)

DOCS = [
    ("M1_Founding_Memo.md", "01_Milestone1/Fasilty_M1_Founding_Memo", True),
    ("M1_BMC_Pricing_Risks.md", "01_Milestone1/Fasilty_M1_Pricing_and_Riskiest_Assumptions", False),
    ("M1_Investor_One_Pager.md", "01_Milestone1/Fasilty_M1_Investor_One_Pager", False),
    ("Contribution_M1.md", "01_Milestone1/Fasilty_M1_Contribution_Table", False),
    ("M2_Report.md", "02_Milestone2/Fasilty_M2_Architecture_GTM_Experiment", True),
    ("Contribution_M2.md", "02_Milestone2/Fasilty_M2_Contribution_Table", False),
    ("M3_Report.md", "03_Milestone3/Fasilty_M3_Growth_Monetization_Fundraising", True),
    ("Contribution_M3.md", "03_Milestone3/Fasilty_M3_Contribution_Table", False),
    ("Founders_Agreement.md", "Legal/Fasilty_Founders_Agreement", True),
    ("Interview_Guide.md", "Evidence/Interview_Guide", False),
    ("Outreach_Messages.md", "Evidence/Outreach_Messages", False),
    ("Survey_Questionnaire.md", "Evidence/Survey_Questionnaire", False),
    ("../../README.md", "README", False),
]
tmp = os.path.join(B, "tmp"); os.makedirs(tmp, exist_ok=True)
for src, out, keep_docx in DOCS:
    docx = os.path.join(ROOT, out + ".docx") if keep_docx else os.path.join(tmp, os.path.basename(out) + ".docx")
    subprocess.run(["pandoc", os.path.join(MD, src), "-o", docx, "--reference-doc", REF, "--resource-path", os.path.join(B, "md"),
                    "-f", "markdown+pipe_tables+implicit_figures"], check=True)
    border_tables(docx)
    outdir = os.path.dirname(os.path.join(ROOT, out))
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", outdir, docx], capture_output=True, check=True)
    if not keep_docx:
        produced = os.path.join(outdir, os.path.basename(out) + ".pdf")
    print("built", out)
for pp in ("Pitch/Fasilty_Pitch_Deck.pptx", "01_Milestone1/Fasilty_Business_Model_Canvas.pptx"):
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", os.path.dirname(os.path.join(ROOT, pp)), os.path.join(ROOT, pp)], capture_output=True, check=True)
    print("built", pp)
shutil.rmtree(tmp)
