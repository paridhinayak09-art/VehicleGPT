"""Build the VehicleGPT SmartFab internship report (Word .docx)."""
import sys
from pathlib import Path

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from rw import ReportWriter, set_run_font, add_field, set_page_number_format, FONT

TITLE = "VEHICLEGPT: AN AI-POWERED VEHICLE TELEMETRY AND VIRTUAL CAN BUS ANALYSIS ASSISTANT"
INTERN = "UDBHAV SHRIVASTAVA"
STUDENT_ID = "\u2026\u2026\u2026\u2026\u2026\u2026\u2026\u2026\u2026\u2026\u2026\u2026\u2026\u2026\u2026"
GUIDE_NAME = "____________________"
GUIDE_DESIGNATION = "____________________"


def setup_styles(doc):
    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(12)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    specs = {
        "Heading 1": (14, True, False, WD_ALIGN_PARAGRAPH.CENTER),
        "Heading 2": (13, True, False, WD_ALIGN_PARAGRAPH.LEFT),
        "Heading 3": (12, True, True, WD_ALIGN_PARAGRAPH.LEFT),
    }
    for name, (size, bold, italic, align) in specs.items():
        st = doc.styles[name]
        st.font.name = FONT
        st.font.size = Pt(size)
        st.font.bold = bold
        st.font.italic = italic
        st.font.color.rgb = RGBColor(0, 0, 0)
        rpr = st.element.get_or_add_rPr()
        rfonts = rpr.find(qn("w:rFonts"))
        if rfonts is None:
            rfonts = OxmlElement("w:rFonts")
            rpr.append(rfonts)
        for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rfonts.set(qn(attr), FONT)
        # remove theme font references that override the explicit font
        for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme",
                     "w:themeColor", "w:themeShade", "w:themeTint"):
            if rfonts.get(qn(attr)) is not None:
                del rfonts.attrib[qn(attr)]
        st.paragraph_format.space_before = Pt(12 if name != "Heading 1" else 0)
        st.paragraph_format.space_after = Pt(6)
        st.paragraph_format.keep_with_next = True
        st.paragraph_format.alignment = align
        st.paragraph_format.line_spacing = 1.2

    for name in ("List Bullet", "List Bullet 2"):
        st = doc.styles[name]
        st.font.name = FONT
        st.font.size = Pt(12)


def setup_page(section):
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)
    section.top_margin = Inches(0.9)
    section.bottom_margin = Inches(0.9)
    section.footer_distance = Inches(0.5)


def line(doc, text, size=12, bold=False, italic=False, align="center",
         space_before=0, space_after=0, spacing=1.15):
    p = doc.add_paragraph()
    r = p.add_run(text)
    set_run_font(r, size=size, bold=bold, italic=italic)
    p.alignment = {"center": WD_ALIGN_PARAGRAPH.CENTER, "left": WD_ALIGN_PARAGRAPH.LEFT,
                   "justify": WD_ALIGN_PARAGRAPH.JUSTIFY}[align]
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = spacing
    return p


def cover_page(doc):
    line(doc, TITLE, size=16, bold=True, space_before=12, space_after=30)
    line(doc, "INTERNSHIP PROJECT REPORT", size=16, bold=True, space_after=10)
    line(doc, "SUBMITTED IN THE PARTIAL FULFILLMENT FOR", size=12)
    line(doc, "COMPLETION OF INTERNSHIP", size=12)
    line(doc, "UNDER", size=12, space_before=8)
    line(doc, "AICTE INTERNSHIP SCHEME", size=12, bold=True)
    line(doc, "IN", size=12, space_before=6)
    line(doc, "SmartFab Internship", size=14, bold=True, space_after=14)
    line(doc, "SUBMITTED TO", size=12, space_before=8)
    line(doc, "AICTE IDEA LAB", size=12, bold=True)
    line(doc, "LNCT BHOPAL (M.P.)", size=12, bold=True, space_after=22)
    line(doc, "SUBMITTED BY", size=12, space_before=10)
    line(doc, INTERN, size=14, bold=True)
    line(doc, "IDEA LAB STUDENT ID: " + STUDENT_ID, size=12, space_after=16)
    line(doc, "UNDER THE GUIDANCE OF", size=12, space_before=6)
    line(doc, "Guide Name", size=12, bold=True)
    line(doc, "Designation", size=12)
    line(doc, "AICTE IDEA LAB LNCT BHOPAL", size=12, space_after=28)
    line(doc, "LAKSHMI NARAIN COLLEGE OF TECHNOLOGY", size=14, bold=True, space_before=16)
    line(doc, "BHOPAL (M.P.)", size=14, bold=True)
    line(doc, "AICTE IDEA LAB LNCT BHOPAL (M.P.)", size=12, bold=True, space_before=18)


def certificate_page(w):
    doc = w.doc
    p = doc.add_paragraph(style="Heading 1")
    p.paragraph_format.page_break_before = True
    p.paragraph_format.space_after = Pt(28)
    r = p.add_run("CERTIFICATE")
    set_run_font(r, size=16, bold=True)
    body = (
        "\u201c" + TITLE + "\u201d"
    )
    para = doc.add_paragraph()
    parts = [
        ("This is to certify that the dissertation entitled ", False),
        (body, True),
        (" is the bonafide internship project work carried out independently by ", False),
        (INTERN + " (IDEA LAB STUDENT ID: " + STUDENT_ID + ")", True),
        (", intern of ", False),
        ("SMARTFAB INTERNSHIP", True),
        (" in \u201cAICTE IDEA LAB LNCT BHOPAL\u201d for the partial fulfillment of the requirement for the completion of Internship, and this project has not formed previously the basis for the award of any degree, diploma, associate ship, fellowship or any other similar title according to our knowledge.", False),
    ]
    for text, bold in parts:
        r = para.add_run(text)
        set_run_font(r, size=12, bold=bold)
    para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    para.paragraph_format.line_spacing = 1.8
    para.paragraph_format.space_after = Pt(60)

    t = doc.add_table(rows=3, cols=2)
    t.alignment = 1
    cells_text = [
        [("Guided By:", True), ("Approved By:", True)],
        [(GUIDE_NAME, False), ("Coordinator", False)],
        [("Designation: " + GUIDE_DESIGNATION, False), ("AICTE IDEA LAB, LNCT, BHOPAL", False)],
    ]
    for ri, row in enumerate(cells_text):
        for ci, (text, bold) in enumerate(row):
            cell = t.rows[ri].cells[ci]
            cp = cell.paragraphs[0]
            cp.paragraph_format.line_spacing = 1.5
            if ri == 0:
                r = cp.add_run(text)
                set_run_font(r, size=12, bold=True)
                cp.alignment = WD_ALIGN_PARAGRAPH.LEFT if ci == 0 else WD_ALIGN_PARAGRAPH.RIGHT
            else:
                r = cp.add_run(text)
                set_run_font(r, size=12)
                cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cp.paragraph_format.space_after = Pt(16 if ri == 1 else 4)
    for row in t.rows:
        row.cells[0].width = Inches(3.15)
        row.cells[1].width = Inches(3.15)


def toc_page(w):
    doc = w.doc
    p = doc.add_paragraph()
    p.paragraph_format.page_break_before = True
    r = p.add_run("TABLE OF CONTENTS")
    set_run_font(r, size=16, bold=True)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(18)

    hdr = doc.add_paragraph()
    r = hdr.add_run("Topic")
    set_run_font(r, size=12, bold=True)
    r2 = hdr.add_run("\tPg no.")
    set_run_font(r2, size=12, bold=True)
    hdr.paragraph_format.tab_stops.add_tab_stop(Inches(6.0))
    hdr.paragraph_format.space_after = Pt(6)

    # A real Word TOC field; Word updates the page numbers when the file opens
    # (the build script also forces an update through Word automation).
    para = doc.add_paragraph()
    run = para.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = ' TOC \\o "1-2" \\h \\z \\u '
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    for el in (fld_begin, instr, fld_sep):
        run._r.append(el)
    placeholder = para.add_run("Right-click and choose Update Field to fill the table of contents.")
    set_run_font(placeholder, size=11, italic=True)
    end_run = para.add_run()
    end_run._r.append(fld_end)


def abstract_page(w):
    w.h1("ABSTRACT", page_break=True)
    w.p(
        "Vehicle telemetry is the set of time-stamped measurements produced by a vehicle, such as speed, "
        "engine speed, acceleration, pedal position, brake pressure and battery temperature. Teams that "
        "study traffic or test vehicle software need fast answers from this data. Most available tools "
        "are either expensive commercial analysers or require the user to write SQL or Python before any "
        "insight can be obtained."
    )
    w.p(
        "This internship project, VehicleGPT, is a local and offline-first assistant that answers "
        "natural-language questions about simulated vehicle telemetry. It was built on the SmartFab "
        "internship platform at AICTE IDEA LAB, LNCT Bhopal. The system has three parts. A FastAPI "
        "backend receives questions and turns them into a validated query plan. A read-only execution "
        "layer converts each valid plan into parameterized SQL over a local SQLite database. A React "
        "and Vite dashboard shows the chat, vehicle explorer, simulation controls and CAN frame monitor."
    )
    w.p(
        "The telemetry comes from an Eclipse SUMO traffic scenario with 300 simulated vehicles, "
        "157,013 recorded rows and 95 road or lane pairs. A central software simulation engine also "
        "produces live virtual CAN and CAN-FD frames and SOME/IP notifications for up to 20 simulated "
        "vehicles. Each frame is encoded, decoded, validated and stored through the same ingestion "
        "endpoint that real adapters would use. All data is synthetic, and every answer states this: "
        "the project does not claim to use real CAN bus or ECU measurements."
    )
    w.p(
        "The assistant is honest by design. Every question is mapped to an allowlisted intent, no model "
        "output is ever sent to SQLite as SQL, and answers are built only from rows retrieved from the "
        "database. An optional model provider supports local OpenAI-compatible models, but it is disabled "
        "by default, and a numeric guard rejects any rephrased answer that introduces numbers not present "
        "in the grounded result. The complete test suite of 75 automated tests passes. The report "
        "describes the literature survey, problem formulation, objectives, system design, hardware and "
        "software implementation, test results, conclusion and future scope of the work."
    )
    w.p("Keywords: vehicle telemetry, CAN bus, CAN-FD, SOME/IP, SUMO, natural language interface, "
        "SQLite, FastAPI, React, local large language model.", italic=True, size=11)


def main():
    doc = Document()
    setup_styles(doc)
    sec0 = doc.sections[0]
    setup_page(sec0)
    w = ReportWriter(doc)

    cover_page(doc)

    # Front matter section: certificate, TOC, abstract (roman numerals)
    sec1 = doc.add_section(WD_SECTION.NEW_PAGE)
    setup_page(sec1)
    set_page_number_format(sec1, "lowerRoman", 1)

    certificate_page(w)
    toc_page(w)
    abstract_page(w)

    # Main body section: arabic numerals starting at 1
    sec2 = doc.add_section(WD_SECTION.NEW_PAGE)
    setup_page(sec2)
    set_page_number_format(sec2, "decimal", 1)

    import part_ch1_4
    import part_ch5_6
    import part_ch7_refs

    part_ch1_4.build(w)
    part_ch5_6.build(w)
    part_ch7_refs.build(w)

    # Footer page numbers for front matter and main body (cover has none).
    for section in (sec1, sec2):
        footer = section.footer
        footer.is_linked_to_previous = False
        fp = footer.paragraphs[0]
        fp.text = ""
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_field(fp, " PAGE ", size=10.5)

    out = HERE.parent / "VehicleGPT_SmartFab_Internship_Report.docx"
    doc.save(out)
    print("Saved", out)


if __name__ == "__main__":
    main()
