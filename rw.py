"""Small python-docx writing helpers used to build the VehicleGPT report."""
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

FONT = "Times New Roman"


def set_run_font(run, size=12, bold=None, italic=None, name=FONT):
    run.font.name = name
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), name)


def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    tcPr.append(shd)


def add_field(paragraph, instr, size=10.5, bold=False):
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr_el = OxmlElement("w:instrText")
    instr_el.set(qn("xml:space"), "preserve")
    instr_el.text = instr
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr_el)
    run._r.append(fld_sep)
    run._r.append(fld_end)
    set_run_font(run, size=size, bold=bold)


def set_page_number_format(section, fmt="decimal", start=1):
    sectPr = section._sectPr
    pg = sectPr.find(qn("w:pgNumType"))
    if pg is None:
        pg = OxmlElement("w:pgNumType")
        sectPr.append(pg)
    pg.set(qn("w:start"), str(start))
    pg.set(qn("w:fmt"), fmt)


class ReportWriter:
    def __init__(self, doc):
        self.doc = doc

    # ------------------------------------------------------------- headings
    def h1(self, text, page_break=True):
        p = self.doc.add_paragraph(text, style="Heading 1")
        p.paragraph_format.page_break_before = page_break
        return p

    def h2(self, text):
        return self.doc.add_paragraph(text, style="Heading 2")

    def h3(self, text):
        return self.doc.add_paragraph(text, style="Heading 3")

    # ------------------------------------------------------------- text
    def p(self, text, bold=False, italic=False, size=12, align="justify",
          space_after=6, first_line=None, line=1.5):
        para = self.doc.add_paragraph()
        run = para.add_run(text)
        set_run_font(run, size=size, bold=bold, italic=italic)
        pf = para.paragraph_format
        pf.alignment = {"justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
                        "left": WD_ALIGN_PARAGRAPH.LEFT,
                        "center": WD_ALIGN_PARAGRAPH.CENTER,
                        "right": WD_ALIGN_PARAGRAPH.RIGHT}[align]
        pf.line_spacing = line
        pf.space_after = Pt(space_after)
        pf.space_before = Pt(0)
        if first_line:
            pf.first_line_indent = Inches(first_line)
        return para

    def bullet(self, text, level=0, char="\u2022"):
        para = self.doc.add_paragraph(style="List Bullet" if level == 0 else "List Bullet 2")
        parts = text.split(":", 1)
        if len(parts) == 2 and len(parts[0]) <= 45 and "|" not in text:
            r1 = para.add_run(parts[0] + ":")
            set_run_font(r1, size=12, bold=True)
            r2 = para.add_run(parts[1])
            set_run_font(r2, size=12)
        else:
            r = para.add_run(text)
            set_run_font(r, size=12)
        pf = para.paragraph_format
        pf.line_spacing = 1.35
        pf.space_after = Pt(3)
        pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        return para

    def numbered(self, text):
        para = self.doc.add_paragraph()
        r = para.add_run(text)
        set_run_font(r, size=12)
        pf = para.paragraph_format
        pf.left_indent = Inches(0.35)
        pf.first_line_indent = Inches(-0.35)
        pf.line_spacing = 1.35
        pf.space_after = Pt(4)
        pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        return para

    # ------------------------------------------------------------- media
    def figure(self, path, caption, width=6.0):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(str(path), width=Inches(width))
        cap = self.doc.add_paragraph()
        run = cap.add_run(caption)
        set_run_font(run, size=10, italic=True)
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.space_after = Pt(10)
        return cap

    def table_caption(self, caption):
        cap = self.doc.add_paragraph()
        run = cap.add_run(caption)
        set_run_font(run, size=10, italic=True)
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.space_before = Pt(4)
        cap.paragraph_format.space_after = Pt(3)
        cap.paragraph_format.keep_with_next = True

    def table(self, headers, rows, widths=None, font_size=10, caption=None):
        if caption:
            self.table_caption(caption)
        t = self.doc.add_table(rows=1, cols=len(headers))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        hdr = t.rows[0].cells
        for i, text in enumerate(headers):
            hdr[i].text = ""
            para = hdr[i].paragraphs[0]
            run = para.add_run(text)
            set_run_font(run, size=font_size, bold=True)
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            para.paragraph_format.space_after = Pt(1)
            para.paragraph_format.line_spacing = 1.05
            shade(hdr[i], "D9E2F3")
        for row in rows:
            cells = t.add_row().cells
            for i, text in enumerate(row):
                cells[i].text = ""
                para = cells[i].paragraphs[0]
                run = para.add_run(str(text))
                set_run_font(run, size=font_size)
                para.paragraph_format.space_after = Pt(1)
                para.paragraph_format.line_spacing = 1.05
                if i > 0 and len(str(text)) < 22:
                    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if widths:
            for row in t.rows:
                for i, w in enumerate(widths):
                    row.cells[i].width = Inches(w)
        # small spacer after the table
        sp = self.doc.add_paragraph()
        sp.paragraph_format.space_after = Pt(2)
        sp.paragraph_format.line_spacing = 1.0
        return t
