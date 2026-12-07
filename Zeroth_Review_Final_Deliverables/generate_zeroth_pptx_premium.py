"""
Generates the upgraded 8-slide Zeroth Review presentation with:
- +10% brighter deep midnight-slate palette (#161B26 background, #1E2534 cards, #262F42 panels)
- Larger, crisp Segoe UI / Segoe UI Semibold typography (+1 to +2pt across all tiers)
- Restrained semantic color hierarchy across all 8 slides
- Full compliance with all 9 items of Circular KITS/CSE/CIR/2026/213:
  1. Title of the Project work (Slide 1)
  2. Problem Statement(s) (Slide 2)
  3. Literature review (Slide 2)
  4. Objective(s) (Slide 3)
  5. Proposed Methodology (Slide 3)
  6. Implementation Tools & Experimental Prototype (Slides 4-7)
  7. Action Plan (Slide 3 top-right, concise phase milestones)
  8. Outcome envisaged (Slide 8 Left)
  9. Outcome attained during project preparation (Slide 8 Right)
- Action Plan & Scope removed from Slide 8 per user request, replaced by Outcomes Envisaged & Attained + Thank You.
Outputs to a separate PPTX file while preserving all prior PPTX versions untouched.
"""

import os
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
OUT_PPTX = os.path.join(
    BASE_DIR,
    "Explainable_AI_Powered_Self_Healing_Cloud_Applications_Zeroth_Review_Updated.pptx",
)

# +10% Brighter Executive Deep-Slate Palette
BG = RGBColor(0x16, 0x1B, 0x26)        # #161B26 (~10% brighter than #0B0D12)
CARD = RGBColor(0x1E, 0x25, 0x34)      # #1E2534
PANEL = RGBColor(0x26, 0x2F, 0x42)     # #262F42
ROW_ALT = RGBColor(0x19, 0x20, 0x2D)   # #19202D
BORDER = RGBColor(0x36, 0x41, 0x56)    # #364156

HEADING = RGBColor(0xF8, 0xFA, 0xFC)   # #F8FAFC
BODY = RGBColor(0xD5, 0xDC, 0xE6)      # #D5DCE6
SECONDARY = RGBColor(0xB3, 0xBD, 0xCF) # #B3BDCF
MUTED = RGBColor(0x93, 0xA0, 0xB5)     # #93A0B5

BLUE = RGBColor(0x6A, 0xA6, 0xFF)      # #6AA6FF Primary accent
GREEN = RGBColor(0x42, 0xD6, 0x9C)     # #42D69C Recovery / attained / completed
PURPLE = RGBColor(0xC1, 0xAA, 0xFF)    # #C1AAFF Explainable AI
AMBER = RGBColor(0xF5, 0xC4, 0x5E)     # #F5C45E Warning / key leads
CORAL = RGBColor(0xF4, 0x7B, 0x82)     # #F47B82 Critical risk

FONT_REG = "Segoe UI"
FONT_SEMI = "Segoe UI Semibold"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


def img_path(name: str) -> str:
    p = os.path.join(ASSETS_DIR, name)
    if not os.path.exists(p):
        raise FileNotFoundError(f"Missing asset: {p}")
    return p


def add_fitted_image(slide, fname: str, box_x: float, box_y: float, box_w: float, box_h: float,
                     center_v: bool = True, border_color=None):
    p = img_path(fname)
    with Image.open(p) as im:
        iw, ih = im.size
    aspect = iw / ih
    target_aspect = box_w / box_h
    if aspect >= target_aspect:
        draw_w = box_w
        draw_h = box_w / aspect
    else:
        draw_h = box_h
        draw_w = box_h * aspect
    x = box_x + (box_w - draw_w) / 2.0
    y = box_y + ((box_h - draw_h) / 2.0 if center_v else 0.0)
    pic = slide.shapes.add_picture(p, Inches(x), Inches(y), width=Inches(draw_w), height=Inches(draw_h))
    if border_color is not None:
        pic.line.color.rgb = border_color
        pic.line.width = Pt(0.75)
    return pic


def set_slide_bg(slide, color=BG):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_line(slide, x, y, w, h=0.012, color=BORDER):
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def add_card(slide, x, y, w, h, fill=CARD, border=BORDER, border_pt=0.75, rounded=True):
    st = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(st, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        try:
            shp.adjustments[0] = 0.03
        except Exception:
            pass
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if border is not None:
        shp.line.color.rgb = border
        shp.line.width = Pt(border_pt)
    else:
        shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def add_textbox(slide, x, y, w, h, text="", font_name=FONT_REG, font_size=14.0, bold=False,
                italic=False, color=BODY, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, line_spacing=1.22):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.01)
    tf.margin_bottom = Inches(0.01)
    if text:
        p = tf.paragraphs[0]
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run()
        r.text = text
        r.font.name = font_name
        r.font.size = Pt(font_size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
    return tb


def add_bullets(slide, x, y, w, h, items, font_size=14.2, space_after=9,
                color=BODY, lead_color=HEADING, bullet_prefix="• "):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.01)
    tf.margin_bottom = Inches(0.01)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.22
        if isinstance(item, tuple):
            lead, rest = item
            r0 = p.add_run()
            r0.text = f"{bullet_prefix}{lead} "
            r0.font.name = FONT_SEMI
            r0.font.size = Pt(font_size)
            r0.font.bold = False
            r0.font.color.rgb = lead_color
            r1 = p.add_run()
            r1.text = rest
            r1.font.name = FONT_REG
            r1.font.size = Pt(font_size)
            r1.font.bold = False
            r1.font.color.rgb = color
        else:
            r = p.add_run()
            r.text = f"{bullet_prefix}{item}"
            r.font.name = FONT_REG
            r.font.size = Pt(font_size)
            r.font.bold = False
            r.font.color.rgb = color
    return tb


def add_header_and_footer(slide, page_num: int, total: int, title: str, kicker: str, kicker_col=BLUE):
    set_slide_bg(slide, BG)
    add_textbox(slide, 0.65, 0.25, 10.8, 0.26, kicker,
                font_name=FONT_SEMI, font_size=11.5, bold=False, color=kicker_col)
    add_textbox(slide, 0.65, 0.51, 10.8, 0.46, title,
                font_name=FONT_SEMI, font_size=26.0, bold=False, color=HEADING)
    add_fitted_image(slide, "karunya_crest_clean.png", 12.08, 0.24, 0.60, 0.66)
    add_line(slide, 0.65, 1.04, 12.03, h=0.012, color=BORDER)

    add_line(slide, 0.65, 6.96, 12.03, h=0.010, color=BORDER)
    add_textbox(slide, 0.65, 7.03, 8.6, 0.28,
                "Explainable-AI-Powered Self-Healing Cloud Applications  ·  23CS2999",
                font_name=FONT_REG, font_size=10.8, color=MUTED)
    add_textbox(slide, 9.40, 7.03, 3.28, 0.28,
                f"Rahul TS (URK23CS1135)  ·  {page_num} / {total}",
                font_name=FONT_REG, font_size=10.8, color=MUTED, align=PP_ALIGN.RIGHT)


def _set_cell_borders(cell, is_header=False, is_last_col=False, is_last_row=False):
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ("lnL", "lnR", "lnT", "lnB"):
        for el in tcPr.findall(f"{{http://schemas.openxmlformats.org/drawingml/2006/main}}{tag}"):
            tcPr.remove(el)

    tcPr.append(parse_xml(f'<a:lnL {nsdecls("a")}><a:noFill/></a:lnL>'))
    if is_header:
        tcPr.append(parse_xml(
            f'<a:lnT {nsdecls("a")} w="9525" cap="flat" cmpd="sng" algn="ctr">'
            f'<a:solidFill><a:srgbClr val="364156"/></a:solidFill></a:lnT>'
        ))
    else:
        tcPr.append(parse_xml(f'<a:lnT {nsdecls("a")}><a:noFill/></a:lnT>'))

    if is_last_col:
        tcPr.append(parse_xml(f'<a:lnR {nsdecls("a")}><a:noFill/></a:lnR>'))
    else:
        tcPr.append(parse_xml(
            f'<a:lnR {nsdecls("a")} w="6350" cap="flat" cmpd="sng" algn="ctr">'
            f'<a:solidFill><a:srgbClr val="2D374B"/></a:solidFill></a:lnR>'
        ))

    b_w = 15875 if is_header else 6350
    b_col = "6AA6FF" if is_header else "364156"
    tcPr.append(parse_xml(
        f'<a:lnB {nsdecls("a")} w="{b_w}" cap="flat" cmpd="sng" algn="ctr">'
        f'<a:solidFill><a:srgbClr val="{b_col}"/></a:solidFill></a:lnB>'
    ))


def style_table(table, col_widths_in, rows_data, font_size=12.8,
                col_aligns=None, first_col_semi=True,
                highlight_row_idx=None, critical_cell=None,
                row_height_in=None, pad_v_in=0.075):
    tblPr = table._tbl.tblPr
    for child in list(tblPr):
        if child.tag.endswith("tableStyleId"):
            tblPr.remove(child)

    num_rows = len(rows_data)
    num_cols = len(col_widths_in)
    for ci, w in enumerate(col_widths_in):
        table.columns[ci].width = Inches(w)

    for ri, row in enumerate(rows_data):
        if row_height_in is not None:
            table.rows[ri].height = Inches(row_height_in)
        is_hdr = (ri == 0)
        is_hi = (highlight_row_idx is not None and ri == highlight_row_idx)
        bg = PANEL if is_hdr else (PANEL if is_hi else (CARD if ri % 2 == 1 else ROW_ALT))

        for ci, val in enumerate(row):
            cell = table.cell(ri, ci)
            _set_cell_borders(
                cell,
                is_header=is_hdr,
                is_last_col=(ci == num_cols - 1),
                is_last_row=(ri == num_rows - 1),
            )
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.11)
            cell.margin_right = Inches(0.11)
            cell.margin_top = Inches(pad_v_in)
            cell.margin_bottom = Inches(pad_v_in)

            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = col_aligns[ci] if (col_aligns and ci < len(col_aligns)) else PP_ALIGN.LEFT

            r = p.add_run()
            r.text = str(val)
            r.font.name = FONT_SEMI if (is_hdr or (is_hi and ci in (0, 3, 4)) or (first_col_semi and ci == 0) or (critical_cell and (ri, ci) == critical_cell)) else FONT_REG
            r.font.size = Pt(font_size + 0.5 if is_hdr else font_size)
            r.font.bold = False
            if is_hdr:
                r.font.color.rgb = HEADING
            elif is_hi:
                if ci in (3, 4):
                    r.font.color.rgb = GREEN
                elif ci == 0:
                    r.font.color.rgb = BLUE
                else:
                    r.font.color.rgb = HEADING
            elif critical_cell is not None and (ri, ci) == critical_cell:
                r.font.color.rgb = CORAL
            elif first_col_semi and ci == 0:
                r.font.color.rgb = SECONDARY
            else:
                r.font.color.rgb = BODY


def build_premium_presentation():
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank = prs.slide_layouts[6]
    TOTAL = 8

    # =========================================================================
    # SLIDE 1: TITLE SLIDE (Circular 213 Item 1: Title of the Project work)
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, BG)
    add_fitted_image(s1, "karunya_crest_clean.png", 11.74, 0.36, 0.90, 0.98)

    add_textbox(s1, 0.85, 0.44, 10.6, 0.34,
                "Karunya Institute of Technology and Sciences  ·  Division of CSE",
                font_name=FONT_REG, font_size=14.5, color=SECONDARY)
    add_textbox(s1, 0.85, 0.84, 10.6, 0.38,
                "23CS2999 – Project  |  Zeroth Review (December 2026)",
                font_name=FONT_SEMI, font_size=15.5, color=BLUE)

    add_card(s1, 0.85, 1.70, 11.63, 2.46, fill=CARD, border=BORDER, border_pt=0.75)
    add_textbox(s1, 1.20, 1.92, 10.93, 1.40,
                "Explainable-AI-Powered\nSelf-Healing Cloud Applications",
                font_name=FONT_REG, font_size=38.0, bold=True, color=HEADING, line_spacing=1.12)
    add_textbox(s1, 1.20, 3.46, 10.93, 0.48,
                "Early failure prediction, transparent root-cause analysis, and recovery verification",
                font_name=FONT_REG, font_size=17.0, color=BODY)

    add_card(s1, 0.85, 4.46, 5.65, 1.82, fill=CARD, border=BORDER, border_pt=0.75)
    add_textbox(s1, 1.15, 4.66, 5.05, 0.34, "Submitted By",
                font_name=FONT_SEMI, font_size=14.0, color=SECONDARY)
    add_textbox(s1, 1.15, 5.04, 5.05, 0.44, "Rahul TS",
                font_name=FONT_SEMI, font_size=22.5, color=HEADING)
    add_textbox(s1, 1.15, 5.56, 5.05, 0.54,
                "Register No.: URK23CS1135  ·  IV Year B.Tech CSE",
                font_name=FONT_REG, font_size=14.5, color=BODY)

    add_card(s1, 6.83, 4.46, 5.65, 1.82, fill=PANEL, border=BORDER, border_pt=0.75)
    add_textbox(s1, 7.13, 4.66, 5.05, 0.34, "Project Guide",
                font_name=FONT_SEMI, font_size=14.0, color=SECONDARY)
    add_textbox(s1, 7.13, 5.04, 5.05, 0.44, "Dr. S. Shirly",
                font_name=FONT_SEMI, font_size=22.5, color=HEADING)
    add_textbox(s1, 7.13, 5.56, 5.05, 0.54,
                "Assistant Professor, CSE  ·  Dec 2026 – Apr 2027",
                font_name=FONT_REG, font_size=14.5, color=BODY)

    add_textbox(s1, 0.85, 6.62, 11.63, 0.36,
                "Live Demo: https://xai-cloud-platform.onrender.com    |    GitHub: github.com/Rahullts/xai_cloud_dashboard_updated",
                font_name=FONT_REG, font_size=12.5, color=MUTED, align=PP_ALIGN.CENTER)

    # =========================================================================
    # SLIDE 2: PROBLEM STATEMENT & LITERATURE REVIEW (Circular 213 Items 2 & 3)
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_header_and_footer(s2, 2, TOTAL, "Problem Statement & Literature Review",
                          "Motivation", kicker_col=BLUE)

    add_card(s2, 0.65, 1.24, 5.42, 1.68, fill=CARD, border=BORDER, border_pt=0.75)
    add_textbox(s2, 0.88, 1.40, 4.96, 0.36, "Problem Statement",
                font_name=FONT_SEMI, font_size=18.0, color=HEADING)
    add_textbox(s2, 0.88, 1.82, 4.96, 0.96,
                "Conventional monitors alert after limits break and rarely explain why, making automated recovery risky.",
                font_name=FONT_REG, font_size=14.8, color=BODY, line_spacing=1.22)

    add_card(s2, 0.65, 3.12, 5.42, 3.64, fill=CARD, border=BORDER, border_pt=0.75)
    add_textbox(s2, 0.88, 3.28, 4.96, 0.36, "Core Gaps",
                font_name=FONT_SEMI, font_size=18.0, color=CORAL)
    add_bullets(s2, 0.88, 3.74, 4.96, 2.86, [
        ("Late threshold alerts:", "Static >85% limits miss gradual faults (0.086 recall)."),
        ("Single snapshots:", "Point checks ignore multi-step slopes and jitter."),
        ("Black-box models:", "Complex predictors hide per-metric causes."),
        ("No fix audit:", "Automated restarts rarely verify recovery afterward.")
    ], font_size=13.8, space_after=11, lead_color=HEADING)

    add_textbox(s2, 6.36, 1.24, 6.32, 0.38, "Literature Reviewed (20 Papers)",
                font_name=FONT_SEMI, font_size=18.0, color=HEADING)
    tbl_lit = s2.shapes.add_table(5, 3, Inches(6.36), Inches(1.72), Inches(6.32), Inches(5.04))
    style_table(
        tbl_lit.table, [1.56, 2.42, 2.34],
        [
            ["Area", "Key Studies", "Open Gap"],
            ["Cloud AIOps", "Aceto (2013), Lin (2019), Notaro (2021)", "No unified open-source loop"],
            ["Time-Series ML", "DeepLog (2017), OmniAnomaly (2019)", "Heavy, black-box detectors"],
            ["Explainable AI", "LIME (2016), SHAP (2017)", "Approximation & latency cost"],
            ["Auto-Healing", "CauseInfer (2014), Samir (2019)", "No post-recovery risk audit"]
        ],
        font_size=12.8,
        row_height_in=1.00,
        pad_v_in=0.09,
    )

    # =========================================================================
    # SLIDE 3: OBJECTIVES, ACTION PLAN & PROPOSED METHODOLOGY (Circular 213 Items 4, 5 & 7)
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_header_and_footer(s3, 3, TOTAL, "Objectives, Action Plan & Methodology",
                          "Approach", kicker_col=BLUE)

    add_card(s3, 0.65, 1.20, 5.86, 1.94, fill=CARD, border=BORDER, border_pt=0.75)
    add_textbox(s3, 0.88, 1.34, 5.40, 0.36, "Objectives (Completed Baseline)",
                font_name=FONT_SEMI, font_size=17.5, color=GREEN)
    add_bullets(s3, 0.88, 1.76, 5.40, 1.28, [
        "Unified 10-stage Flask closed-loop pipeline",
        "45 rolling features predicting 1–10 steps ahead",
        "Linear XAI weights and 3-state recovery check"
    ], font_size=13.8, space_after=7)

    add_card(s3, 6.82, 1.20, 5.86, 1.94, fill=CARD, border=BORDER, border_pt=0.75)
    add_textbox(s3, 7.05, 1.34, 5.40, 0.36, "Action Plan (Dec 2026 – Apr 2027)",
                font_name=FONT_SEMI, font_size=17.5, color=BLUE)
    add_bullets(s3, 7.05, 1.74, 5.40, 1.34, [
        ("Dec–Jan:", "Baseline freeze & Alibaba/Google/Azure trace prep"),
        ("Jan–Feb:", "LSTM & Transformer tests; First Review (Draft I)"),
        ("Feb–Mar:", "Docker rollback testbed & Second Review"),
        ("Mar–Apr:", "Scopus / WoS journal submission & Final Viva")
    ], font_size=13.2, space_after=4, lead_color=BLUE)

    add_textbox(s3, 0.65, 3.28, 12.03, 0.36, "Proposed Methodology: 10-Stage System Workflow",
                font_name=FONT_SEMI, font_size=17.5, color=HEADING)

    row1 = [
        ("1", "Telemetry", "5 live streams"),
        ("2", "Anomaly Filter", "Isolation Forest"),
        ("3", "Sliding Buffer", "10-step window"),
        ("4", "45 Features", "Mean, delta, slope"),
        ("5", "Risk Model", "LR [t+1, t+10]")
    ]
    row2 = [
        ("6", "Linear XAI", "c_i = z_i · w_i"),
        ("7", "Root Cause", "Resource shares"),
        ("8", "Risk Policy", "Tier thresholds"),
        ("9", "Healing Action", "Simulated log fix"),
        ("10", "Verification", "Re-score risk")
    ]

    def draw_workflow_row(items, y_top, node_fill, is_xai_row=False):
        bw, bh, gap, x0 = 2.18, 1.26, 0.28, 0.65
        arrow_col = BORDER
        for i, (num, ttl, sub) in enumerate(items):
            bx = x0 + i * (bw + gap)
            if num in ("6", "7"):
                st_c = PURPLE
            elif num in ("9", "10"):
                st_c = GREEN
            else:
                st_c = BLUE
            add_card(s3, bx, y_top, bw, bh, fill=node_fill, border=BORDER, border_pt=0.75)
            add_textbox(s3, bx + 0.08, y_top + 0.12, bw - 0.16, 0.26,
                        f"Stage {num}", font_name=FONT_SEMI, font_size=11.6, color=st_c, align=PP_ALIGN.CENTER)
            add_textbox(s3, bx + 0.08, y_top + 0.41, bw - 0.16, 0.36,
                        ttl, font_name=FONT_SEMI, font_size=14.2, color=HEADING, align=PP_ALIGN.CENTER)
            add_textbox(s3, bx + 0.08, y_top + 0.80, bw - 0.16, 0.34,
                        sub, font_name=FONT_REG, font_size=12.2, color=SECONDARY, align=PP_ALIGN.CENTER)
            if i < len(items) - 1:
                arr = s3.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW,
                                          Inches(bx + bw + 0.05), Inches(y_top + 0.54),
                                          Inches(0.18), Inches(0.18))
                arr.fill.solid()
                arr.fill.fore_color.rgb = arrow_col
                arr.line.fill.background()

    draw_workflow_row(row1, 3.76, CARD, is_xai_row=False)
    add_line(s3, 11.64, 5.02, 0.02, h=0.14, color=BORDER)
    add_line(s3, 1.74, 5.16, 9.92, h=0.02, color=BORDER)
    darr = s3.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(1.65), Inches(5.18), Inches(0.18), Inches(0.16))
    darr.fill.solid()
    darr.fill.fore_color.rgb = BORDER
    darr.line.fill.background()
    draw_workflow_row(row2, 5.38, PANEL, is_xai_row=True)

    # =========================================================================
    # SLIDE 4: IMPLEMENTATION TOOLS & DEPLOYMENT (Circular 213 Item 6)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_header_and_footer(s4, 4, TOTAL, "Implementation Tools & Deployment",
                          "Implementation", kicker_col=BLUE)

    tbl_tools = s4.shapes.add_table(6, 2, Inches(0.65), Inches(1.28), Inches(7.45), Inches(5.40))
    style_table(
        tbl_tools.table, [2.25, 5.20],
        [
            ["Layer", "Technologies Used"],
            ["Data & Features", "Python 3.11, NumPy, psutil (10-step rolling stats)"],
            ["ML Models", "Scikit-learn (Isolation Forest, Logistic Regression)"],
            ["Explainability", "Linear weight attribution & domain evidence shares"],
            ["Web App & API", "Flask, Gunicorn, HTML / CSS / SVG / JavaScript"],
            ["Tests & Hosting", "Unittest suites, GitHub, Render HTTPS PaaS"]
        ],
        font_size=13.4,
        row_height_in=0.90,
        pad_v_in=0.11,
    )

    add_card(s4, 8.40, 1.28, 4.28, 2.58, fill=CARD, border=BORDER, border_pt=0.75)
    add_textbox(s4, 8.66, 1.46, 3.76, 0.38, "Live Deployment",
                font_name=FONT_SEMI, font_size=18.0, color=HEADING)
    add_bullets(s4, 8.66, 1.96, 3.76, 1.72, [
        ("URL:", "xai-cloud-platform.onrender.com"),
        ("Model:", "Cached Seed-42 weights (~2 ms)"),
        ("Lab:", "6 interactive cloud scenarios")
    ], font_size=14.0, space_after=10, lead_color=SECONDARY)

    add_card(s4, 8.40, 4.10, 4.28, 2.58, fill=PANEL, border=BORDER, border_pt=0.75)
    add_textbox(s4, 8.66, 4.28, 3.76, 0.38, "Next-Phase Tooling",
                font_name=FONT_SEMI, font_size=18.0, color=AMBER)
    add_bullets(s4, 8.66, 4.78, 3.76, 1.72, [
        ("Current:", "Safe log simulation only"),
        ("Next:", "PyTorch models & Docker sandbox")
    ], font_size=14.0, space_after=12, lead_color=SECONDARY)

    # =========================================================================
    # SLIDE 5: LIVE PROTOTYPE: OVERVIEW & TELEMETRY
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_header_and_footer(s5, 5, TOTAL, "Live Prototype: Overview & Telemetry",
                          "Dashboard UI  ·  https://xai-cloud-platform.onrender.com",
                          kicker_col=BLUE)

    shots_p1 = [
        ("1. System Overview & Metrics",
         "dash_overview_panel.png",
         "CPU Spike recovered state: LOW Risk (0.2997), RECOVERED verdict, 5 live telemetry cards.",
         HEADING),
        ("2. 10-Step Trajectory & Risk Model",
         "dash_temporal_prediction.png",
         "10-step trend chart paired with Logistic Regression score and Seed-42 configuration.",
         HEADING)
    ]
    sw, gap = 5.90, 0.23
    for i, (st, fn, cap, col) in enumerate(shots_p1):
        bx = 0.65 + i * (sw + gap)
        add_card(s5, bx, 1.22, sw, 5.56, fill=CARD, border=BORDER, border_pt=0.75)
        add_card(s5, bx, 1.22, sw, 0.50, fill=PANEL, border=BORDER, border_pt=0.75, rounded=False)
        add_textbox(s5, bx + 0.16, 1.29, sw - 0.32, 0.36, st,
                    font_name=FONT_SEMI, font_size=16.5, color=col, valign=MSO_ANCHOR.MIDDLE)
        add_fitted_image(s5, fn, bx + 0.10, 1.80, sw - 0.20, 4.02, center_v=True, border_color=BORDER)
        add_card(s5, bx, 5.90, sw, 0.88, fill=PANEL, border=BORDER, border_pt=0.75, rounded=False)
        add_textbox(s5, bx + 0.16, 5.96, sw - 0.32, 0.76, cap,
                    font_name=FONT_REG, font_size=13.2, color=SECONDARY, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.18)

    # =========================================================================
    # SLIDE 6: LIVE PROTOTYPE: XAI & VERIFICATION
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_header_and_footer(s6, 6, TOTAL, "Live Prototype: XAI & Verification",
                          "Dashboard UI  ·  https://xai-cloud-platform.onrender.com",
                          kicker_col=BLUE)

    shots_p2 = [
        ("3. Feature Attributions & Root Cause",
         "dash_xai_rootcause.png",
         "Top Memory Leak weights (+1.5015 avg, +0.6479 trend) and domain evidence shares.",
         PURPLE),
        ("4. Recovery Verification & Timeline",
         "dash_verify_panel.png",
         "Re-evaluation dropping risk from CRITICAL (0.9035) to LOW (0.1026) with audit log.",
         GREEN)
    ]
    for i, (st, fn, cap, col) in enumerate(shots_p2):
        bx = 0.65 + i * (sw + gap)
        add_card(s6, bx, 1.22, sw, 5.56, fill=CARD, border=BORDER, border_pt=0.75)
        add_card(s6, bx, 1.22, sw, 0.50, fill=PANEL, border=BORDER, border_pt=0.75, rounded=False)
        add_textbox(s6, bx + 0.16, 1.29, sw - 0.32, 0.36, st,
                    font_name=FONT_SEMI, font_size=16.5, color=col, valign=MSO_ANCHOR.MIDDLE)
        add_fitted_image(s6, fn, bx + 0.10, 1.80, sw - 0.20, 4.02, center_v=True, border_color=BORDER)
        add_card(s6, bx, 5.90, sw, 0.88, fill=PANEL, border=BORDER, border_pt=0.75, rounded=False)
        add_textbox(s6, bx + 0.16, 5.96, sw - 0.32, 0.76, cap,
                    font_name=FONT_REG, font_size=13.2, color=SECONDARY, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.18)

    # =========================================================================
    # SLIDE 7: EXPERIMENTAL RESULTS
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_header_and_footer(s7, 7, TOTAL, "Experimental Results",
                          "5-Seed Evaluation", kicker_col=BLUE)

    add_textbox(s7, 0.65, 1.22, 6.32, 0.38, "10-Step Early-Warning Benchmark",
                font_name=FONT_SEMI, font_size=18.0, color=HEADING)
    tbl_res = s7.shapes.add_table(6, 5, Inches(0.65), Inches(1.66), Inches(6.32), Inches(2.94))
    style_table(
        tbl_res.table, [1.92, 1.10, 1.10, 1.10, 1.10],
        [
            ["Model", "Precision", "Recall", "F1", "ROC-AUC"],
            ["Majority", "0.380", "0.800", "0.514", "—"],
            ["Threshold >85%", "0.997", "0.086", "0.156", "—"],
            ["Logistic Reg.", "0.730", "0.661", "0.692", "0.813"],
            ["Random Forest", "0.805", "0.620", "0.696", "0.819"],
            ["Grad. Boosting", "0.747", "0.701", "0.699", "0.826"]
        ],
        font_size=12.8,
        col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER],
        highlight_row_idx=3,
        critical_cell=(2, 2),
        row_height_in=0.49,
        pad_v_in=0.05,
    )

    add_card(s7, 0.65, 4.78, 6.32, 1.98, fill=CARD, border=BORDER, border_pt=0.75)
    add_textbox(s7, 0.88, 4.92, 5.86, 0.36, "Key Highlights",
                font_name=FONT_SEMI, font_size=17.5, color=HEADING)
    add_bullets(s7, 0.88, 5.34, 5.86, 1.32, [
        "180 sequences (7,380 rows); 18.06-step mean warning lead",
        "Disk F1 = 0.864, Memory F1 = 0.787, Isolation Forest F1 = 0.760",
        "6 scenarios tested live; IEEE ICRICE conference paper submitted"
    ], font_size=13.5, space_after=7)

    add_card(s7, 7.22, 1.22, 5.46, 5.54, fill=CARD, border=BORDER, border_pt=0.75)
    add_textbox(s7, 7.46, 1.38, 4.98, 0.38, "Model Comparison (5-Seed Mean)",
                font_name=FONT_SEMI, font_size=17.5, color=HEADING)
    add_fitted_image(s7, "fig4_model_comparison_premium.png", 7.36, 1.88, 5.18, 4.70, center_v=True)

    # =========================================================================
    # SLIDE 8: OUTCOMES ENVISAGED & ATTAINED (Circular 213 Items 8 & 9; Action Plan & Scope removed)
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_header_and_footer(s8, 8, TOTAL, "Outcomes Envisaged & Attained",
                          "Project Outcomes", kicker_col=BLUE)

    # Left Card: Outcome Envisaged (Circular 213 Item 8)
    add_card(s8, 0.65, 1.26, 5.86, 4.78, fill=CARD, border=BORDER, border_pt=0.75)
    add_textbox(s8, 0.94, 1.44, 5.28, 0.40, "Outcome Envisaged (Target)",
                font_name=FONT_SEMI, font_size=19.0, color=BLUE)
    add_textbox(s8, 0.94, 1.88, 5.28, 0.30,
                "Even-semester deliverables (December 2026 – April 2027)",
                font_name=FONT_REG, font_size=13.0, color=SECONDARY)
    add_line(s8, 0.94, 2.26, 5.28, h=0.010, color=BORDER)
    add_bullets(s8, 0.94, 2.46, 5.28, 3.40, [
        ("Journal Publication:", "Submit extended study to a Scopus / WoS-indexed journal."),
        ("Cloud Trace Evaluation:", "Compare LR, RF, GB, LSTM, and Transformer on real traces."),
        ("Safe Auto-Healing:", "Deploy containerized Docker remediation with rollback checks."),
        ("Academic Reviews:", "Complete 3 intermittent reviews, Log Book, and final Viva-Voce.")
    ], font_size=14.0, space_after=13, lead_color=HEADING)

    # Right Card: Outcome Attained During Preparation (Circular 213 Item 9)
    add_card(s8, 6.82, 1.26, 5.86, 4.78, fill=PANEL, border=BORDER, border_pt=0.75)
    add_textbox(s8, 7.11, 1.44, 5.28, 0.40, "Outcome Attained During Preparation",
                font_name=FONT_SEMI, font_size=19.0, color=GREEN)
    add_textbox(s8, 7.11, 1.88, 5.28, 0.30,
                "Verified Odd-Sem results & Zeroth Review milestones",
                font_name=FONT_REG, font_size=13.0, color=SECONDARY)
    add_line(s8, 7.11, 2.26, 5.28, h=0.010, color=BORDER)
    add_bullets(s8, 7.11, 2.46, 5.28, 3.40, [
        ("Live Deployed Platform:", "10-stage Flask + XAI UI at xai-cloud-platform.onrender.com."),
        ("5-Seed Early Warning:", "LR achieved 0.692 F1, 0.813 ROC-AUC, and 18.06-step lead."),
        ("XAI & Recovery Audit:", "Linear attributions & 3-state check verified on 6 scenarios."),
        ("Conference Paper:", "IEEE 11th ICRICE paper prepared and submitted.")
    ], font_size=14.0, space_after=13, lead_color=HEADING)

    # Clean bottom Thank You strip
    add_card(s8, 0.65, 6.24, 12.03, 0.52, fill=CARD, border=BORDER, border_pt=0.75)
    add_textbox(s8, 0.85, 6.31, 11.63, 0.38,
                "Thank You   ·   Live Prototype: https://xai-cloud-platform.onrender.com   ·   Rahul TS (URK23CS1135)",
                font_name=FONT_SEMI, font_size=14.2, color=HEADING, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    os.makedirs(os.path.dirname(OUT_PPTX), exist_ok=True)
    prs.save(OUT_PPTX)
    print(f"Saved updated 8-slide PPTX: {OUT_PPTX}")


if __name__ == "__main__":
    build_premium_presentation()
