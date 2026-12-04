from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import Flowable

# Strict Print-Ready Black & White / Grayscale Palette
BLACK = colors.HexColor("#000000")
DARK_GRAY = colors.HexColor("#222222")
HEADER_BG = colors.HexColor("#D9D9D9")
BOX_BG = colors.HexColor("#F8F8F8")


class MarkerFlowable(Flowable):
    """Zero-height marker to record exact Arabic page number (relative to Chapter 1 = 1) during Pass 1."""
    def __init__(self, kind, key, label=None):
        super().__init__()
        self.kind = kind   # 'chap_start', 'toc', 'fig', 'tab'
        self.key = key
        self.label = label
        self.width = 0
        self.height = 0

    def wrap(self, availWidth, availHeight):
        return (0, 0)

    def draw(self):
        pass


class DotLeaderRow(Flowable):
    """Draws a TOC / LOF / LOT line with crisp right-aligned dot leaders matching Defect X."""
    def __init__(self, text, page_num, font_name='Times-Roman', font_size=10.5, left_indent=0, width=460):
        super().__init__()
        self.text = text
        self.page_num = str(page_num)
        self.font_name = font_name
        self.font_size = font_size
        self.left_indent = left_indent
        self.width = width
        self.height = 14.5

    def wrap(self, availWidth, availHeight):
        self.width = availWidth
        return (self.width, self.height)

    def draw(self):
        c = self.canv
        c.saveState()
        c.setFillColor(BLACK)
        c.setFont(self.font_name, self.font_size)

        y = 3.5
        max_text_w = self.width - self.left_indent - 36
        txt = self.text
        while c.stringWidth(txt, self.font_name, self.font_size) > max_text_w and len(txt) > 10:
            txt = txt[:-4] + "..."

        c.drawString(self.left_indent, y, txt)
        text_end = self.left_indent + c.stringWidth(txt, self.font_name, self.font_size)

        c.setFont('Times-Roman', self.font_size)
        page_w = c.stringWidth(self.page_num, 'Times-Roman', self.font_size)
        page_start = self.width - page_w
        c.drawRightString(self.width, y, self.page_num)

        # Draw spaced dots between text_end and page_start
        dot_gap_start = text_end + 4
        dot_gap_end = page_start - 4
        if dot_gap_end > dot_gap_start:
            dot_str = "."
            step = c.stringWidth(". ", 'Times-Roman', self.font_size)
            if step <= 0:
                step = 5.0
            # Align dots on a fixed grid so columns of dots look vertical like Word!
            first_x = ((int(dot_gap_start / step)) + 1) * step
            x = first_x
            while x < dot_gap_end - 2:
                c.drawString(x, y, dot_str)
                x += step
        c.restoreState()


def get_defectx_styles():
    base = getSampleStyleSheet()
    S = {}

    # Cover Page Styles (Times New Roman uniformly)
    S['CoverTitle'] = ParagraphStyle(
        'CoverTitle', parent=base['Normal'], fontName='Times-Bold', fontSize=16, leading=21,
        textColor=BLACK, alignment=1, spaceAfter=12
    )
    S['CoverSubBold'] = ParagraphStyle(
        'CoverSubBold', parent=base['Normal'], fontName='Times-Bold', fontSize=13, leading=18,
        textColor=BLACK, alignment=1, spaceAfter=6
    )
    S['CoverMeta'] = ParagraphStyle(
        'CoverMeta', parent=base['Normal'], fontName='Times-Bold', fontSize=11, leading=15,
        textColor=BLACK, alignment=1, spaceAfter=4
    )
    S['CoverNorm'] = ParagraphStyle(
        'CoverNorm', parent=base['Normal'], fontName='Times-Roman', fontSize=11, leading=15,
        textColor=BLACK, alignment=1, spaceAfter=4
    )

    # Front Matter Centered Headings (CERTIFICATE, DECLARATION, ACKNOWLEDGEMENT, ABSTRACT, TOC, LOF, LOT)
    S['FrontHeading'] = ParagraphStyle(
        'FrontHeading', parent=base['Normal'], fontName='Times-Bold', fontSize=14, leading=18,
        textColor=BLACK, alignment=1, spaceBefore=6, spaceAfter=14, keepWithNext=True
    )

    # Chapter Headings matching Defect X: "CHAPTER 1" centered bold, then "1. INTRODUCTION" left bold
    S['ChapterBanner'] = ParagraphStyle(
        'ChapterBanner', parent=base['Normal'], fontName='Times-Bold', fontSize=14, leading=18,
        textColor=BLACK, alignment=1, spaceBefore=2, spaceAfter=10, keepWithNext=True
    )
    S['ChapterTitle'] = ParagraphStyle(
        'ChapterTitle', parent=base['Normal'], fontName='Times-Bold', fontSize=13, leading=17,
        textColor=BLACK, alignment=0, spaceBefore=0, spaceAfter=8, keepWithNext=True
    )
    S['SecHeading'] = ParagraphStyle(
        'SecHeading', parent=base['Normal'], fontName='Times-Bold', fontSize=11.5, leading=15,
        textColor=BLACK, alignment=0, spaceBefore=10, spaceAfter=4, keepWithNext=True
    )
    S['SubSecHeading'] = ParagraphStyle(
        'SubSecHeading', parent=base['Normal'], fontName='Times-BoldItalic', fontSize=11, leading=14.5,
        textColor=BLACK, alignment=0, spaceBefore=7, spaceAfter=3, keepWithNext=True
    )

    # Uniform Body Paragraph Style (11pt Times-Roman, 15pt leading, Justified)
    S['Body'] = ParagraphStyle(
        'Body', parent=base['Normal'], fontName='Times-Roman', fontSize=11, leading=15,
        textColor=BLACK, alignment=4, spaceAfter=6
    )
    S['BodyLeft'] = ParagraphStyle(
        'BodyLeft', parent=base['Normal'], fontName='Times-Roman', fontSize=11, leading=15,
        textColor=BLACK, alignment=0, spaceAfter=5
    )
    S['BodyBold'] = ParagraphStyle(
        'BodyBold', parent=base['Normal'], fontName='Times-Bold', fontSize=11, leading=15,
        textColor=BLACK, alignment=0, spaceAfter=4
    )
    S['BulletItem'] = ParagraphStyle(
        'BulletItem', parent=base['Normal'], fontName='Times-Roman', fontSize=11, leading=15,
        textColor=BLACK, alignment=4, leftIndent=18, firstLineIndent=-10, spaceAfter=4
    )
    S['NumberItem'] = ParagraphStyle(
        'NumberItem', parent=base['Normal'], fontName='Times-Roman', fontSize=11, leading=15,
        textColor=BLACK, alignment=4, leftIndent=20, firstLineIndent=-14, spaceAfter=4
    )

    # Captions (centered italic matching Defect X Table X.Y / Figure X.Y / Algorithm X.Y)
    S['TableTitle'] = ParagraphStyle(
        'TableTitle', parent=base['Normal'], fontName='Times-Italic', fontSize=10.5, leading=13.5,
        textColor=BLACK, alignment=1, spaceBefore=6, spaceAfter=3, keepWithNext=True
    )
    S['FigCaption'] = ParagraphStyle(
        'FigCaption', parent=base['Normal'], fontName='Times-Italic', fontSize=10, leading=13,
        textColor=BLACK, alignment=1, spaceBefore=3, spaceAfter=8
    )
    S['AlgoTitle'] = ParagraphStyle(
        'AlgoTitle', parent=base['Normal'], fontName='Times-Italic', fontSize=10.5, leading=13.5,
        textColor=BLACK, alignment=1, spaceBefore=6, spaceAfter=3, keepWithNext=True
    )

    # Equations centered with right label handled via table
    S['EqText'] = ParagraphStyle(
        'EqText', parent=base['Normal'], fontName='Times-Roman', fontSize=11, leading=14,
        textColor=BLACK, alignment=1
    )
    S['EqNum'] = ParagraphStyle(
        'EqNum', parent=base['Normal'], fontName='Times-Roman', fontSize=11, leading=14,
        textColor=BLACK, alignment=2
    )

    # Algorithm Box Monospace Font (uniform Courier 9pt matching Defect X bordered box)
    S['AlgoCode'] = ParagraphStyle(
        'AlgoCode', parent=base['Normal'], fontName='Courier', fontSize=9, leading=12,
        textColor=BLACK, alignment=0, spaceAfter=2
    )

    # Table cell styles (Times New Roman 9pt)
    S['TblHdr'] = ParagraphStyle(
        'TblHdr', parent=base['Normal'], fontName='Times-Bold', fontSize=9.5, leading=12,
        textColor=BLACK, alignment=1
    )
    S['TblCell'] = ParagraphStyle(
        'TblCell', parent=base['Normal'], fontName='Times-Roman', fontSize=9.2, leading=12,
        textColor=BLACK, alignment=0
    )
    S['TblCellBold'] = ParagraphStyle(
        'TblCellBold', parent=base['Normal'], fontName='Times-Bold', fontSize=9.2, leading=12,
        textColor=BLACK, alignment=0
    )
    S['TblCellCenter'] = ParagraphStyle(
        'TblCellCenter', parent=base['Normal'], fontName='Times-Roman', fontSize=9.2, leading=12,
        textColor=BLACK, alignment=1
    )

    # TOC / LOF / LOT lines
    S['TocChap'] = ParagraphStyle(
        'TocChap', parent=base['Normal'], fontName='Times-Bold', fontSize=10.5, leading=14,
        textColor=BLACK, alignment=0
    )
    S['TocSec'] = ParagraphStyle(
        'TocSec', parent=base['Normal'], fontName='Times-Roman', fontSize=10.5, leading=14,
        textColor=BLACK, alignment=0, leftIndent=18
    )
    S['TocPage'] = ParagraphStyle(
        'TocPage', parent=base['Normal'], fontName='Times-Roman', fontSize=10.5, leading=14,
        textColor=BLACK, alignment=2
    )

    # Bibliography Numbered Citation Style (Times New Roman 10.5pt, justified, NO bullets)
    S['BibNum'] = ParagraphStyle(
        'BibNum', parent=base['Normal'], fontName='Times-Roman', fontSize=10.5, leading=14.5,
        textColor=BLACK, alignment=0
    )
    S['BibText'] = ParagraphStyle(
        'BibText', parent=base['Normal'], fontName='Times-Roman', fontSize=10.5, leading=14.5,
        textColor=BLACK, alignment=4
    )

    return S


# Helpers for creating uniform tables, algorithms, figures, and equations
from reportlab.platypus import Paragraph, Spacer, Table, TableStyle, Image as RLImage


def make_data_table(headers, rows, col_widths, S, repeat_rows=1):
    tbl_rows = [[Paragraph(h, S['TblHdr']) for h in headers]]
    for row in rows:
        formatted = []
        for idx, val in enumerate(row):
            if idx == 0 and len(row) > 1 and len(str(val)) <= 22:
                formatted.append(Paragraph(str(val), S['TblCellBold']))
            else:
                formatted.append(Paragraph(str(val), S['TblCell']))
        tbl_rows.append(formatted)

    t = Table(tbl_rows, colWidths=col_widths, repeatRows=repeat_rows)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), HEADER_BG),
        ('TEXTCOLOR', (0, 0), (-1, -1), BLACK),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('GRID', (0, 0), (-1, -1), 0.6, BLACK),
        ('BOX', (0, 0), (-1, -1), 0.8, BLACK),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
    ]))
    return t


def make_algo_box(title_text, body_lines, S, width=460):
    elements = [Paragraph(title_text, S['AlgoTitle'])]
    html_code = "<br/>".join(
        line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("  ", "&nbsp;&nbsp;")
        for line in body_lines
    )
    p = Paragraph(html_code, S['AlgoCode'])
    t = Table([[p]], colWidths=[width])
    t.setStyle(TableStyle([
        ('BOX', (0, 0), (-1, -1), 0.8, BLACK),
        ('BACKGROUND', (0, 0), (-1, -1), colors.white),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 6))
    return elements


def make_equation(eq_text, eq_label, S, total_width=460):
    t = Table([[Paragraph(eq_text, S['EqText']), Paragraph(eq_label, S['EqNum'])]],
              colWidths=[total_width - 70, 70])
    t.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    return t


def add_figure(story, fig_key, caption, img_path, max_w, max_h, S):
    story.append(MarkerFlowable('fig', fig_key, caption))
    import os
    from PIL import Image as PILImage
    if os.path.exists(img_path):
        with PILImage.open(img_path) as im:
            iw, ih = im.size
        ratio = min(max_w / float(iw), max_h / float(ih))
        w = iw * ratio
        h = ih * ratio
        img = RLImage(img_path, width=w, height=h)
        img.hAlign = 'CENTER'
        story.append(img)
    story.append(Paragraph(f"<i>{caption}</i>", S['FigCaption']))
