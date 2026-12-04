import io
import os
import re
import shutil
import pypdf
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph as RLParagraph, PageBreak, Spacer,
    Table as RLTable, Image as RLImage
)
from reportlab.pdfgen import canvas

from defectx_report_styles import get_defectx_styles, MarkerFlowable, DotLeaderRow
from defectx_sections_p1 import build_defectx_part1
from defectx_sections_p2 import build_defectx_part2
from defectx_sections_p3 import build_defectx_part3


class TrackingDocTemplate(SimpleDocTemplate):
    """Records exact PDF page numbers of chapters, sections, figures, and tables during Pass 1."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.markers = {}
        self.chap1_pdf_page = None

    def afterFlowable(self, flowable):
        if isinstance(flowable, MarkerFlowable):
            if flowable.kind == 'chap_start':
                self.chap1_pdf_page = self.page
            self.markers[flowable.key] = self.page


class NumberedFromChap1Canvas(canvas.Canvas):
    """Canvas that suppresses page numbers before Chapter 1 and prints 1, 2, ... from Chapter 1 onwards."""
    def __init__(self, *args, chap1_start_page=10, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []
        self._chap1_start_page = chap1_start_page

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total_pdf_pages = len(self._saved_page_states)
        print(f"Total compiled PDF pages: {total_pdf_pages} (Chapter 1 starts on PDF page {self._chap1_start_page})")
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._draw_page_number()
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def _draw_page_number(self):
        # Strictly NO page number on 1st page or anything before Chapter 1!
        if self._pageNumber < self._chap1_start_page:
            return
        arabic_num = self._pageNumber - self._chap1_start_page + 1
        self.saveState()
        self.setFont("Times-Roman", 10)
        self.setFillColorRGB(0, 0, 0)
        self.drawCentredString(A4[0] / 2.0, 32, str(arabic_num))
        self.restoreState()


def build_story(S, page_map=None):
    story = []
    build_defectx_part1(story, S, page_map=page_map)
    build_defectx_part2(story, S)
    build_defectx_part3(story, S)
    return story


def compile_two_pass_pdf(out_pdf_path):
    S = get_defectx_styles()

    # Pass 1: Measure exact PDF page numbers of every chapter, section, figure, and table
    buf = io.BytesIO()
    doc1 = TrackingDocTemplate(
        buf, pagesize=A4,
        leftMargin=72, rightMargin=58, topMargin=60, bottomMargin=60
    )
    story1 = build_story(S, page_map=None)
    doc1.build(story1)

    chap1_pdf = doc1.chap1_pdf_page or 10
    page_map = {}
    for key, pdf_pg in doc1.markers.items():
        page_map[key] = max(1, pdf_pg - chap1_pdf + 1)

    print(f"Pass 1 complete. Chapter 1 PDF page = {chap1_pdf}. Recorded {len(page_map)} dynamic bookmarks.")

    # Pass 2: Compile final PDF with exact TOC / LOF / LOT numbers & Chapter-1 page numbering
    doc2 = SimpleDocTemplate(
        out_pdf_path, pagesize=A4,
        leftMargin=72, rightMargin=58, topMargin=60, bottomMargin=60
    )
    story2 = build_story(S, page_map=page_map)

    def canvas_factory(*args, **kwargs):
        return NumberedFromChap1Canvas(*args, chap1_start_page=chap1_pdf, **kwargs)

    doc2.build(story2, canvasmaker=canvas_factory)
    # Build a fresh untouched story so RLImage objects retain clean file references for python-docx
    story_word = build_story(S, page_map=page_map)
    return story_word, page_map, chap1_pdf


# =============================================================================
# NATIVE WORD (.DOCX) BUILDER MATCHING DEFECT X STYLE & PAGE NUMBERING
# =============================================================================
def set_cell_margins(cell, top=70, bottom=70, left=90, right=90):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)


def set_cell_shading(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    tcPr.append(shd)


def set_table_borders(table, sz="4", color="000000"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def remove_table_borders(table):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'<w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'<w:bottom w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'<w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'<w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'<w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def add_page_number_field(run):
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls('w'))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls('w'))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls('w'))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls('w'))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def set_section_page_start_1(section):
    sectPr = section._sectPr
    pgNumType = parse_xml(f'<w:pgNumType {nsdecls("w")} w:start="1"/>')
    sectPr.append(pgNumType)


def parse_html_runs(raw):
    clean = (raw.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')
                .replace('&quot;', '"').replace('&nbsp;', ' ')
                .replace('&radic;', '√').replace('&minus;', '−')
                .replace('&Delta;', 'Δ').replace('&phi;', 'φ')
                .replace('&lambda;', 'λ').replace('&theta;', 'θ')
                .replace('&delta;', 'δ').replace('&le;', '≤'))
    tokens = re.split(r'(<[^>]+>)', clean)
    runs = []
    b = i = u = sub = sup = False
    for tok in tokens:
        if not tok:
            continue
        low = tok.lower().strip()
        if low in ('<br>', '<br/>', '<br />'):
            runs.append(('\n', b, i, u, sub, sup))
        elif low == '<b>':
            b = True
        elif low == '</b>':
            b = False
        elif low == '<i>':
            i = True
        elif low == '</i>':
            i = False
        elif low == '<u>':
            u = True
        elif low == '</u>':
            u = False
        elif low == '<sub>':
            sub = True
        elif low == '</sub>':
            sub = False
        elif low == '<sup>':
            sup = True
        elif low == '</sup>':
            sup = False
        elif tok.startswith('<') and tok.endswith('>'):
            pass
        else:
            runs.append((tok, b, i, u, sub, sup))
    return runs


def append_runs(p, runs, font_name='Times New Roman', font_size=11, force_bold=False, force_italic=False):
    for text, b, i, u, sub, sup in runs:
        r = p.add_run(text)
        r.bold = b or force_bold
        r.italic = i or force_italic
        r.underline = u
        r.font.name = font_name
        r.font.size = Pt(font_size)
        r.font.color.rgb = RGBColor(0, 0, 0)
        if sub:
            r.font.subscript = True
        if sup:
            r.font.superscript = True


def render_paragraph_into(p, rlp):
    st = rlp.style.name
    runs = parse_html_runs(rlp.text)

    if st == 'CoverTitle':
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(10)
        append_runs(p, runs, 'Times New Roman', 16, force_bold=True)
    elif st == 'CoverSubBold':
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(5)
        append_runs(p, runs, 'Times New Roman', 13, force_bold=True)
    elif st == 'CoverMeta':
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(4)
        append_runs(p, runs, 'Times New Roman', 11, force_bold=True)
    elif st == 'CoverNorm':
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(4)
        append_runs(p, runs, 'Times New Roman', 11)
    elif st in ('FrontHeading', 'ChapterBanner'):
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(10)
        append_runs(p, runs, 'Times New Roman', 14, force_bold=True)
    elif st == 'ChapterTitle':
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_after = Pt(8)
        append_runs(p, runs, 'Times New Roman', 13, force_bold=True)
    elif st == 'SecHeading':
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(9)
        p.paragraph_format.space_after = Pt(4)
        append_runs(p, runs, 'Times New Roman', 11.5, force_bold=True)
    elif st == 'SubSecHeading':
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(3)
        append_runs(p, runs, 'Times New Roman', 11, force_bold=True, force_italic=True)
    elif st in ('TableTitle', 'AlgoTitle'):
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(3)
        append_runs(p, runs, 'Times New Roman', 10.5, force_italic=True)
    elif st == 'FigCaption':
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(8)
        append_runs(p, runs, 'Times New Roman', 10, force_italic=True)
    elif st == 'AlgoCode':
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(2)
        append_runs(p, runs, 'Courier New', 8.5)
    elif st in ('TblHdr',):
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(1)
        append_runs(p, runs, 'Times New Roman', 9.5, force_bold=True)
    elif st in ('TblCell', 'TblCellBold', 'TblCellCenter'):
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if st == 'TblCellCenter' else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_after = Pt(1)
        append_runs(p, runs, 'Times New Roman', 9.0, force_bold=(st == 'TblCellBold'))
    elif st in ('TocChap', 'TocSec', 'TocPage', 'BibNum', 'BibText'):
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if st == 'TocPage' else (WD_ALIGN_PARAGRAPH.JUSTIFY if st == 'BibText' else WD_ALIGN_PARAGRAPH.LEFT)
        if st == 'TocSec':
            p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.space_after = Pt(2)
        append_runs(p, runs, 'Times New Roman', 10.5, force_bold=(st == 'TocChap'))
    elif st == 'BodyBold':
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_after = Pt(4)
        append_runs(p, runs, 'Times New Roman', 11, force_bold=True)
    elif st in ('BulletItem', 'NumberItem'):
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Inches(0.32)
        p.paragraph_format.first_line_indent = Inches(-0.18)
        p.paragraph_format.line_spacing = 1.3
        p.paragraph_format.space_after = Pt(4)
        append_runs(p, runs, 'Times New Roman', 11)
    elif st in ('EqText', 'EqNum'):
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if st == 'EqNum' else WD_ALIGN_PARAGRAPH.CENTER
        append_runs(p, runs, 'Times New Roman', 11)
    else:
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT if st == 'BodyLeft' else WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.3
        p.paragraph_format.space_after = Pt(6)
        append_runs(p, runs, 'Times New Roman', 11)


def configure_a4_margins(section):
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.left_margin = Inches(1.0)    # 1 inch binding margin for black binding
    section.right_margin = Inches(0.8)
    section.top_margin = Inches(0.8)
    section.bottom_margin = Inches(0.8)


def build_word_from_story(story, out_docx_paths):
    doc = docx.Document()
    s1 = doc.sections[0]
    configure_a4_margins(s1)
    s1.header.paragraphs[0].text = ""
    s1.footer.paragraphs[0].text = ""  # Strictly NO page number on front matter!

    normal = doc.styles['Normal']
    normal.font.name = 'Times New Roman'
    normal.font.size = Pt(11)
    normal.font.color.rgb = RGBColor(0, 0, 0)

    total_pt_w = 460.0
    in_chapter_section = False

    # Look ahead: when we hit MarkerFlowable('chap_start', 'c1'), remove trailing PageBreak before it and insert Section Break instead!
    chap_marker_idx = None
    for idx, f in enumerate(story):
        if isinstance(f, MarkerFlowable) and f.kind == 'chap_start':
            chap_marker_idx = idx
            break

    for idx, f in enumerate(story):
        if isinstance(f, MarkerFlowable):
            if f.kind == 'chap_start' and not in_chapter_section:
                s2 = doc.add_section(WD_SECTION.NEW_PAGE)
                configure_a4_margins(s2)
                s2.header.is_linked_to_previous = False
                s2.header.paragraphs[0].text = ""
                s2.footer.is_linked_to_previous = False
                fp = s2.footer.paragraphs[0]
                fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
                fr = fp.add_run()
                fr.font.name = 'Times New Roman'
                fr.font.size = Pt(10)
                add_page_number_field(fr)
                set_section_page_start_1(s2)
                in_chapter_section = True
            continue

        if isinstance(f, PageBreak):
            # If the VERY next item is chap_start marker, let add_section(NEW_PAGE) do the break cleanly!
            if chap_marker_idx is not None and idx + 1 == chap_marker_idx:
                continue
            doc.add_page_break()
            continue

        if isinstance(f, Spacer):
            if f.height >= 20:
                sp = doc.add_paragraph()
                sp.paragraph_format.space_before = Pt(0)
                sp.paragraph_format.space_after = Pt(min(18, f.height * 0.4))
            continue

        if isinstance(f, DotLeaderRow):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(f.left_indent / 72.0)
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.tab_stops.add_tab_stop(Inches(6.47), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
            is_bold = ('Bold' in f.font_name)
            r1 = p.add_run(f.text + "\t")
            r1.bold = is_bold
            r1.font.name = 'Times New Roman'
            r1.font.size = Pt(f.font_size)
            r2 = p.add_run(f.page_num)
            r2.font.name = 'Times New Roman'
            r2.font.size = Pt(f.font_size)
            continue

        if isinstance(f, RLParagraph):
            p = doc.add_paragraph()
            render_paragraph_into(p, f)
            continue

        if isinstance(f, RLImage):
            if hasattr(f, 'filename') and os.path.exists(f.filename):
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                w_in = max(1.0, min(6.1, f.drawWidth / 72.0))
                p.add_run().add_picture(f.filename, width=Inches(w_in))
            continue

        if isinstance(f, RLTable):
            rows_data = f._cellvalues
            if not rows_data:
                continue
            nrows = len(rows_data)
            ncols = len(rows_data[0])
            tbl = doc.add_table(rows=nrows, cols=ncols)
            tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

            # Determine table style type
            is_algo = (nrows == 1 and ncols == 1)
            is_grid_table = (not is_algo) and nrows > 1 and isinstance(rows_data[0][0], RLParagraph) and rows_data[0][0].style.name == 'TblHdr'

            if is_algo or is_grid_table:
                set_table_borders(tbl)
            else:
                remove_table_borders(tbl)

            col_widths = getattr(f, '_argW', None)
            if col_widths:
                total_w = sum(col_widths) or total_pt_w
                w_inches = [6.3 * (cw / total_w) for cw in col_widths]
            else:
                w_inches = [6.3 / ncols] * ncols

            for r_i, row in enumerate(rows_data):
                for c_i, cell_val in enumerate(row):
                    cell = tbl.cell(r_i, c_i)
                    cell.width = Inches(w_inches[c_i])
                    if is_grid_table or is_algo:
                        set_cell_margins(cell, top=55, bottom=55, left=80, right=80)
                    else:
                        set_cell_margins(cell, top=20, bottom=20, left=20, right=20)
                    if is_grid_table and r_i == 0:
                        set_cell_shading(cell, "D9D9D9")

                    p = cell.paragraphs[0]
                    if isinstance(cell_val, RLParagraph):
                        render_paragraph_into(p, cell_val)
                    elif isinstance(cell_val, RLImage):
                        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        if hasattr(cell_val, 'filename') and os.path.exists(cell_val.filename):
                            w_in = max(1.0, min(2.4, cell_val.drawWidth / 72.0))
                            p.add_run().add_picture(cell_val.filename, width=Inches(w_in))
                    else:
                        p.add_run(str(cell_val))

    for out_p in out_docx_paths:
        try:
            os.makedirs(os.path.dirname(os.path.abspath(out_p)), exist_ok=True)
            doc.save(out_p)
            print(f"Saved Word report: {out_p} ({os.path.getsize(out_p):,} bytes)")
        except PermissionError as e:
            print(f"Skipped locked file {out_p}: {e}")


def main():
    main_pdf = "Project_Reports/SecureHer_Comprehensive_70Page_Project_Report.pdf"
    story, page_map, chap1_pdf = compile_two_pass_pdf(main_pdf)

    reader = pypdf.PdfReader(main_pdf)
    print(f"Verified PDF pages via pypdf: {len(reader.pages)}")

    pdf_targets = [
        "Project_Reports/SecureHer_Project_Report_Live.pdf",
        "SecureHer_Comprehensive_70Page_Project_Report.pdf",
        "SecureHer_Project_Report_Live.pdf",
        "public/SecureHer_Comprehensive_70Page_Project_Report.pdf",
        "public/SecureHer_Project_Report_Live.pdf",
        "videos/SecureHer_Comprehensive_70Page_Project_Report.pdf",
        "videos/SecureHer_Project_Report_DefectX_Format.pdf",
        r"C:\Users\DINESH 07\Videos\SecureHer_Comprehensive_70Page_Project_Report.pdf",
        r"C:\Users\DINESH 07\Videos\SecureHer_Project_Report_DefectX_Format.pdf",
        r"C:\Users\DINESH 07\Documents\SecureHer_Comprehensive_70Page_Project_Report.pdf",
        r"C:\Users\DINESH 07\Documents\SecureHer_Project_Report_DefectX_Format.pdf",
        r"C:\Users\DINESH 07\Documents\SecureHer_Report\SecureHer_Comprehensive_70Page_Project_Report.pdf",
        r"C:\Users\DINESH 07\Documents\SecureHer_Report\SecureHer_Project_Report_DefectX_Format.pdf",
        r"C:\Users\DINESH 07\Desktop\SecureHer_Project_Report_Final.pdf" if os.path.exists(r"C:\Users\DINESH 07\Desktop") else None,
        r"C:\Users\DINESH 07\.gemini\antigravity\brain\6e86a8e7-2bfd-406a-8186-a1947d709462\SecureHer_Comprehensive_70Page_Project_Report.pdf",
    ]
    for tgt in pdf_targets:
        if tgt:
            try:
                os.makedirs(os.path.dirname(os.path.abspath(tgt)), exist_ok=True)
                shutil.copy2(main_pdf, tgt)
                print(f"Copied PDF -> {tgt}")
            except Exception as e:
                print(f"Could not copy PDF to {tgt}: {e}")

    docx_targets = [
        "Project_Reports/SecureHer_Comprehensive_70Page_Project_Report.docx",
        "Project_Reports/SecureHer_College_Project_Report.docx",
        "Project_Reports/SecureHer_Final_Project_Report.docx",
        "Project_Reports/SecureHer_Project_Report_Live.docx",
        "SecureHer_College_Project_Report.docx",
        "SecureHer_Final_Project_Report.docx",
        "SecureHer_Comprehensive_70Page_Project_Report.docx",
        "public/SecureHer_Comprehensive_70Page_Project_Report.docx",
        "public/SecureHer_College_Project_Report.docx",
        "public/SecureHer_Final_Project_Report.docx",
        "videos/SecureHer_Comprehensive_70Page_Project_Report.docx",
        "videos/SecureHer_Project_Report_DefectX_Format.docx",
        r"C:\Users\DINESH 07\Videos\SecureHer_Comprehensive_70Page_Project_Report_Final.docx",
        r"C:\Users\DINESH 07\Videos\SecureHer_Comprehensive_70Page_Project_Report.docx",
        r"C:\Users\DINESH 07\Videos\SecureHer_Project_Report_DefectX_Format.docx",
        r"C:\Users\DINESH 07\Videos\SecureHer_Comprehensive_70Page_Project_Report_Updated.docx",
        r"C:\Users\DINESH 07\Videos\SecureHer_Comprehensive_70Page_University_Report.docx",
        r"C:\Users\DINESH 07\Documents\SecureHer_Comprehensive_70Page_Project_Report.docx",
        r"C:\Users\DINESH 07\Documents\SecureHer_Project_Report_DefectX_Format.docx",
        r"C:\Users\DINESH 07\Documents\SecureHer_Final_Project_Report.docx",
        r"C:\Users\DINESH 07\Documents\SecureHer_Project_Report_Live.docx",
        r"C:\Users\DINESH 07\Documents\SecureHer_Report\SecureHer_Comprehensive_70Page_Project_Report.docx",
        r"C:\Users\DINESH 07\Documents\SecureHer_Report\SecureHer_Project_Report_DefectX_Format.docx",
        r"C:\Users\DINESH 07\.gemini\antigravity\brain\6e86a8e7-2bfd-406a-8186-a1947d709462\SecureHer_Comprehensive_70Page_Project_Report.docx",
    ]
    build_word_from_story(story, docx_targets)


if __name__ == "__main__":
    main()
