import re, sys
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

src, out = sys.argv[1], sys.argv[2]
BODY = float(sys.argv[3]) if len(sys.argv) > 3 else 10
BLUE = RGBColor(0x0B, 0x53, 0x94)

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.5), Inches(11)
for side in ("left_margin", "right_margin"):
    setattr(sec, side, Inches(0.75))
sec.top_margin = sec.bottom_margin = Inches(0.7)

st = doc.styles["Normal"]
st.font.name = "Calibri"; st.font.size = Pt(BODY)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
st.paragraph_format.space_after = Pt(4)
st.paragraph_format.line_spacing = 1.08

for name, size in (("Heading 1", 16), ("Heading 2", 12.5)):
    h = doc.styles[name]
    h.font.name = "Calibri"; h.font.size = Pt(size); h.font.bold = True
    h.font.color.rgb = BLUE
    h.element.rPr.rFonts.set(qn("w:asciiTheme"), "") if False else None
    rf = h.element.rPr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts"); h.element.rPr.append(rf)
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rf.set(qn(a), "Calibri")
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rf.get(qn(a)) is not None:
            del rf.attrib[qn(a)]
    h.paragraph_format.space_before = Pt(10 if name == "Heading 2" else 0)
    h.paragraph_format.space_after = Pt(4)

TOK = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*)")

def add_runs(p, text, bold_all=False, size=None):
    for part in TOK.split(text):
        if not part:
            continue
        if part.startswith("**"):
            r = p.add_run(part[2:-2]); r.bold = True
        elif part.startswith("*"):
            r = p.add_run(part[1:-1]); r.italic = True
            if bold_all: r.bold = True
        else:
            r = p.add_run(part); r.bold = bold_all or None
        if size: r.font.size = Pt(size)

def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hexcolor)
    tcPr.append(sh)

def cell_margins(table, top=40, bottom=40, left=70, right=70):
    tblPr = table._tbl.tblPr
    m = OxmlElement("w:tblCellMar")
    for k, v in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        e = OxmlElement(f"w:{k}"); e.set(qn("w:w"), str(v)); e.set(qn("w:type"), "dxa"); m.append(e)
    tblPr.append(m)

def add_table(rows):
    rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    rows = [r for r in rows if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)]
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell_margins(t)
    for i, r in enumerate(rows):
        for j, c in enumerate(r):
            cell = t.cell(i, j); cell.text = ""
            p = cell.paragraphs[0]; p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.0
            add_runs(p, c, bold_all=(i == 0), size=BODY - 1)
            if i == 0:
                shade(cell, "DCE6F2")
    # widths proportional to content length
    total = 7.0
    lens = [max(min(len(re.sub(r"\*", "", r[j])), 60) for r in rows) + 6 for j in range(len(rows[0]))]
    ws = [total * l / sum(lens) for l in lens]
    ws = [max(w, 0.7) for w in ws]; k = total / sum(ws); ws = [w * k for w in ws]
    t.autofit = False
    for j, w in enumerate(ws):
        for cell in t.columns[j].cells:
            cell.width = Inches(w)
    # widths proportional to content length
    total = 7.0
    lens = [max(min(len(re.sub(r"\*", "", r[j])), 60) for r in rows) + 6 for j in range(len(rows[0]))]
    ws = [total * l / sum(lens) for l in lens]
    ws = [max(w, 0.7) for w in ws]; k = total / sum(ws); ws = [w * k for w in ws]
    t.autofit = False
    for j, w in enumerate(ws):
        for cell in t.columns[j].cells:
            cell.width = Inches(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)

lines = open(src, encoding="utf-8").read().splitlines()
i = 0
while i < len(lines):
    ln = lines[i]
    if ln.startswith("|"):
        block = []
        while i < len(lines) and lines[i].startswith("|"):
            block.append(lines[i]); i += 1
        add_table(block); continue
    if ln.startswith("# "):
        doc.add_heading(ln[2:], level=1)
    elif ln.startswith("## "):
        doc.add_heading(ln[3:], level=2)
    elif ln.startswith("- "):
        p = doc.add_paragraph(style="List Bullet"); add_runs(p, ln[2:])
        p.paragraph_format.space_after = Pt(2)
    elif re.match(r"\d+\. ", ln):
        p = doc.add_paragraph(style="List Number"); add_runs(p, re.sub(r"^\d+\. ", "", ln))
        p.paragraph_format.space_after = Pt(2)
    elif ln.strip():
        p = doc.add_paragraph(); add_runs(p, ln)
    i += 1

# footer page numbers
fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
r = fp.add_run("Chloe Tan · Pebl case study · page "); r.font.size = Pt(8); r.font.color.rgb = RGBColor(0x80, 0x80, 0x80)
for kind, txt in (("begin", None), (None, "PAGE"), ("end", None)):
    run = fp.add_run(); run.font.size = Pt(8); run.font.color.rgb = RGBColor(0x80, 0x80, 0x80)
    if kind:
        f = OxmlElement("w:fldChar"); f.set(qn("w:fldCharType"), kind); run._r.append(f)
    else:
        it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = txt; run._r.append(it)
doc.save(out)
print("saved", out)
