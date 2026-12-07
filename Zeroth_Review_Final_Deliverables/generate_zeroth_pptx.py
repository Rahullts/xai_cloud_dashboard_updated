"""
Generator for the minimal, spacious 8-slide Zeroth Review presentation.
Course: 23CS2999 - Project | Karunya Institute of Technology and Sciences
Minimal content per slide, clean whitespace, distinct table headers,
bold reserved for titles/topics/headers, and top-right Karunya crest.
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
DEC_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "Zeroth_Review_December_2026"))

NAMED_PPTX = os.path.join(
    BASE_DIR, "Explainable_AI_Powered_Self_Healing_Cloud_Applications_Zeroth_Review.pptx"
)
ALIAS_PPTX = os.path.join(BASE_DIR, "Zeroth_Review_Final.pptx")
DEC_PPTX = os.path.join(
    DEC_DIR, "Explainable_AI_Powered_Self_Healing_Cloud_Applications_Zeroth_Review.pptx"
)

# Deep Navy-Slate Academic Palette
BG = RGBColor(0x12, 0x16, 0x1F)
ZONE_BLUE = RGBColor(0x18, 0x20, 0x30)
ZONE_TEAL = RGBColor(0x15, 0x24, 0x29)
TBL_HDR = RGBColor(0x1F, 0x32, 0x4D)
TBL_EVEN = RGBColor(0x17, 0x1D, 0x29)
TBL_ODD = RGBColor(0x13, 0x18, 0x23)
TBL_HILITE = RGBColor(0x1C, 0x2D, 0x42)
LINE = RGBColor(0x2A, 0x34, 0x46)

TEXT_PRI = RGBColor(0xF4, 0xF7, 0xFC)
TEXT_BODY = RGBColor(0xD8, 0xE0, 0xEC)
TEXT_MUTED = RGBColor(0x8D, 0x99, 0xAF)
LEAD_TINT = RGBColor(0x9C, 0xBC, 0xEC)

TOPIC_BLUE = RGBColor(0x7E, 0xB0, 0xF2)
TOPIC_TEAL = RGBColor(0x63, 0xC7, 0xA4)
TOPIC_AMBER = RGBColor(0xE5, 0xB5, 0x67)
TOPIC_CORAL = RGBColor(0xE6, 0x8E, 0x96)

FONT_FAMILY = "Segoe UI"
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
        pic.line.width = Pt(0.6)
    return pic


def set_slide_bg(slide, color=BG):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_line(slide, x, y, w, h=0.014, color=LINE):
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def add_tonal_panel(slide, x, y, w, h, fill=ZONE_BLUE, border=None, border_pt=0.6):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    try:
        shp.adjustments[0] = 0.04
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


def add_textbox(slide, x, y, w, h, text="", font_size=13.5, bold=False, italic=False,
                color=TEXT_BODY, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, line_spacing=1.24):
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
        r.font.name = FONT_FAMILY
        r.font.size = Pt(font_size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
    return tb


def add_bullets(slide, x, y, w, h, items, font_size=13.5, space_after=10,
                color=TEXT_BODY, lead_color=LEAD_TINT, bullet_prefix="• "):
    """Body text stays normal weight; only titles, topic headings, and table headers are bold."""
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
        p.line_spacing = 1.24
        if isinstance(item, tuple):
            lead, rest = item
            r0 = p.add_run()
            r0.text = f"{bullet_prefix}{lead} "
            r0.font.name = FONT_FAMILY
            r0.font.size = Pt(font_size)
            r0.font.bold = False
            r0.font.color.rgb = lead_color
            r1 = p.add_run()
            r1.text = rest
            r1.font.name = FONT_FAMILY
            r1.font.size = Pt(font_size)
            r1.font.bold = False
            r1.font.color.rgb = color
        else:
            r = p.add_run()
            r.text = f"{bullet_prefix}{item}"
            r.font.name = FONT_FAMILY
            r.font.size = Pt(font_size)
            r.font.bold = False
            r.font.color.rgb = color
    return tb


def add_header_and_footer(slide, slide_num: int, total_slides: int, title: str, kicker: str,
                          accent_col=TOPIC_BLUE):
    set_slide_bg(slide, BG)
    add_textbox(slide, 0.65, 0.22, 11.1, 0.26, kicker,
                font_size=11.0, bold=True, color=accent_col)
    add_textbox(slide, 0.65, 0.48, 11.1, 0.50, title,
                font_size=26.0, bold=True, color=TEXT_PRI)
    add_fitted_image(slide, "karunya_crest_clean.png", 12.08, 0.20, 0.60, 0.68)
    add_line(slide, 0.65, 1.04, 12.03, h=0.014, color=LINE)

    add_line(slide, 0.65, 7.06, 12.03, h=0.012, color=LINE)
    add_textbox(slide, 0.65, 7.12, 8.6, 0.28,
                "Explainable-AI-Powered Self-Healing Cloud Applications  ·  23CS2999",
                font_size=10.5, bold=False, color=TEXT_MUTED)
    add_textbox(slide, 9.4, 7.12, 3.28, 0.28,
                f"Rahul TS (URK23CS1135)  ·  {slide_num} / {total_slides}",
                font_size=10.5, bold=False, color=TOPIC_BLUE, align=PP_ALIGN.RIGHT)


def _set_table_cell_borders(cell, is_header=False, is_last_col=False):
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        old = tcPr.find(f"{{{tcPr.nsmap['a']}}}{tag.split(':')[1]}")
        if old is not None:
            tcPr.remove(old)

    for tag in ("a:lnL", "a:lnT"):
        tcPr.append(parse_xml(f'<{tag} {nsdecls("a")}><a:noFill/></{tag}>'))

    if is_last_col:
        tcPr.append(parse_xml(f'<a:lnR {nsdecls("a")}><a:noFill/></a:lnR>'))
    else:
        r_col = "354C6E" if is_header else "232B3B"
        tcPr.append(parse_xml(
            f'<a:lnR {nsdecls("a")} w="6350" cap="flat" cmpd="sng" algn="ctr">'
            f'<a:solidFill><a:srgbClr val="{r_col}"/></a:solidFill></a:lnR>'
        ))

    b_w = 15875 if is_header else 6350
    b_col = "5684C4" if is_header else "273041"
    tcPr.append(parse_xml(
        f'<a:lnB {nsdecls("a")} w="{b_w}" cap="flat" cmpd="sng" algn="ctr">'
        f'<a:solidFill><a:srgbClr val="{b_col}"/></a:solidFill></a:lnB>'
    ))


def style_structured_table(table, col_widths_in, rows_data, font_size=12.0,
                           col_aligns=None, center_ticks=False,
                           first_col_tint=False, highlight_row_idx=None,
                           row_height_in=None, pad_v_in=0.065):
    tblPr = table._tbl.tblPr
    for child in list(tblPr):
        if child.tag.endswith("tableStyleId"):
            tblPr.remove(child)

    num_cols = len(col_widths_in)
    for ci, w in enumerate(col_widths_in):
        table.columns[ci].width = Inches(w)

    for ri, row in enumerate(rows_data):
        if row_height_in is not None:
            table.rows[ri].height = Inches(row_height_in)
        is_hdr = (ri == 0)
        is_hi = (highlight_row_idx is not None and ri == highlight_row_idx)
        bg = TBL_HDR if is_hdr else (TBL_HILITE if is_hi else (TBL_EVEN if ri % 2 == 1 else TBL_ODD))

        for ci, val in enumerate(row):
            cell = table.cell(ri, ci)
            _set_table_cell_borders(cell, is_header=is_hdr, is_last_col=(ci == num_cols - 1))
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.12)
            cell.margin_right = Inches(0.12)
            cell.margin_top = Inches(pad_v_in)
            cell.margin_bottom = Inches(pad_v_in)

            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            if col_aligns and ci < len(col_aligns):
                p.alignment = col_aligns[ci]
            else:
                p.alignment = PP_ALIGN.LEFT

            r = p.add_run()
            r.text = str(val)
            r.font.name = FONT_FAMILY
            r.font.size = Pt(font_size + 0.5 if is_hdr else font_size)
            r.font.bold = is_hdr
            if is_hdr:
                r.font.color.rgb = TEXT_PRI
            elif center_ticks and str(val).strip() == "✓":
                r.font.color.rgb = TOPIC_TEAL
                r.font.size = Pt(font_size + 2.5)
            elif is_hi:
                r.font.color.rgb = TOPIC_TEAL if ci in (3, 4) else TEXT_PRI
            elif first_col_tint and ci == 0:
                r.font.color.rgb = TOPIC_BLUE
            else:
                r.font.color.rgb = TEXT_BODY


def add_notes(slide, text: str):
    notes = slide.notes_slide
    notes.notes_text_frame.text = text


def build_presentation():
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank = prs.slide_layouts[6]
    TOTAL = 8

    # =========================================================================
    # SLIDE 1: TITLE SLIDE (Spacious, Clear Hierarchy, Top-Right Crest)
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, BG)
    add_fitted_image(s1, "karunya_crest_clean.png", 11.74, 0.40, 0.90, 0.98)

    add_textbox(s1, 0.85, 0.50, 10.6, 0.34,
                "Karunya Institute of Technology and Sciences  ·  Division of CSE",
                font_size=14.0, bold=False, color=TEXT_MUTED)
    add_textbox(s1, 0.85, 0.90, 10.6, 0.36,
                "23CS2999 – Project  |  Zeroth Review (December 2026)",
                font_size=15.0, bold=True, color=TOPIC_BLUE)

    add_tonal_panel(s1, 0.85, 1.82, 11.63, 2.34, fill=ZONE_BLUE)
    add_textbox(s1, 1.15, 2.04, 11.03, 1.32,
                "Explainable-AI-Powered\nSelf-Healing Cloud Applications",
                font_size=38.0, bold=True, color=TEXT_PRI, line_spacing=1.12)
    add_textbox(s1, 1.15, 3.48, 11.03, 0.50,
                "Early failure prediction, transparent root-cause analysis, and recovery verification",
                font_size=16.5, bold=False, color=TEXT_BODY)

    add_tonal_panel(s1, 0.85, 4.52, 5.65, 1.76, fill=TBL_EVEN)
    add_textbox(s1, 1.10, 4.70, 5.15, 0.32, "Submitted By", font_size=14.0, bold=True, color=TOPIC_BLUE)
    add_textbox(s1, 1.10, 5.08, 5.15, 0.42, "Rahul TS", font_size=22.0, bold=True, color=TEXT_PRI)
    add_textbox(s1, 1.10, 5.54, 5.15, 0.60,
                "Register No.: URK23CS1135  ·  IV Year B.Tech CSE",
                font_size=14.0, bold=False, color=TEXT_BODY)

    add_tonal_panel(s1, 6.83, 4.52, 5.65, 1.76, fill=TBL_EVEN)
    add_textbox(s1, 7.08, 4.70, 5.15, 0.32, "Project Guide", font_size=14.0, bold=True, color=TOPIC_TEAL)
    add_textbox(s1, 7.08, 5.08, 5.15, 0.42, "Dr. S. Shirly", font_size=22.0, bold=True, color=TEXT_PRI)
    add_textbox(s1, 7.08, 5.54, 5.15, 0.60,
                "Assistant Professor, CSE  ·  Dec 2026 – Apr 2027",
                font_size=14.0, bold=False, color=TEXT_BODY)

    add_textbox(s1, 0.85, 6.66, 11.63, 0.36,
                "Live Demo: https://xai-cloud-platform.onrender.com    |    GitHub: github.com/Rahullts/xai_cloud_dashboard_updated",
                font_size=12.5, bold=False, color=TOPIC_AMBER, align=PP_ALIGN.CENTER)
    add_notes(s1, "Introduce the project title, student/guide info, and live HTTPS link.")

    # =========================================================================
    # SLIDE 2: PROBLEM STATEMENT & RELATED WORK (CLEAN & CONCISE)
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_header_and_footer(s2, 2, TOTAL, "Problem & Literature Summary",
                          "Motivation", accent_col=TOPIC_BLUE)

    add_tonal_panel(s2, 0.65, 1.28, 5.45, 1.56, fill=ZONE_BLUE)
    add_textbox(s2, 0.88, 1.42, 5.00, 0.34, "Problem Statement",
                font_size=17.5, bold=True, color=TOPIC_BLUE)
    add_textbox(s2, 0.88, 1.84, 5.00, 0.88,
                "Conventional monitors alert after limits break and rarely explain why, making automated recovery risky.",
                font_size=14.0, bold=False, color=TEXT_BODY, line_spacing=1.25)

    add_textbox(s2, 0.65, 3.16, 5.45, 0.36, "Core Gaps",
                font_size=17.5, bold=True, color=TOPIC_CORAL)
    add_bullets(s2, 0.65, 3.64, 5.45, 3.10, [
        ("Late threshold alerts:", "Static >85% limits miss gradual faults (0.086 recall)."),
        ("Single snapshots:", "Point checks ignore multi-step slopes and jitter."),
        ("Black-box models:", "Complex predictors hide per-metric causes."),
        ("No fix audit:", "Automated restarts rarely verify recovery afterward.")
    ], font_size=13.5, space_after=14, lead_color=TOPIC_AMBER)

    add_textbox(s2, 6.45, 1.28, 6.23, 0.36, "Literature Reviewed (20 Papers)",
                font_size=17.5, bold=True, color=TOPIC_TEAL)
    tbl_lit = s2.shapes.add_table(5, 3, Inches(6.45), Inches(1.76), Inches(6.23), Inches(4.55))
    style_structured_table(tbl_lit.table, [1.55, 2.38, 2.30], [
        ["Area", "Key Studies", "Open Gap"],
        ["Cloud AIOps", "Aceto (2013), Lin (2019), Notaro (2021)", "No unified open-source loop"],
        ["Time-Series ML", "DeepLog (2017), OmniAnomaly (2019)", "Heavy, black-box detectors"],
        ["Explainable AI", "LIME (2016), SHAP (2017)", "Approximation & latency cost"],
        ["Auto-Healing", "CauseInfer (2014), Samir (2019)", "No post-recovery risk audit"]
    ], font_size=12.0, first_col_tint=True, pad_v_in=0.12)
    add_notes(s2, "Keep verbal focus on why 0.086 static recall motivates 10-step forecasting + linear XAI + verification.")

    # =========================================================================
    # SLIDE 3: OBJECTIVES & WORKFLOW (DRAMATICALLY DE-CLUTTERED)
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_header_and_footer(s3, 3, TOTAL, "Objectives & System Architecture",
                          "Approach", accent_col=TOPIC_BLUE)

    add_textbox(s3, 0.65, 1.26, 5.75, 0.36, "Completed Baseline",
                font_size=17.5, bold=True, color=TOPIC_TEAL)
    add_bullets(s3, 0.65, 1.70, 5.75, 1.40, [
        "Unified 10-stage Flask closed-loop pipeline",
        "45 rolling features predicting 1–10 steps ahead",
        "Linear XAI weights and 3-state recovery check"
    ], font_size=13.5, space_after=8)

    add_textbox(s3, 6.85, 1.26, 5.83, 0.36, "Next-Semester Plan (Dec – Apr)",
                font_size=17.5, bold=True, color=TOPIC_BLUE)
    add_bullets(s3, 6.85, 1.70, 5.83, 1.40, [
        "Validate on public Alibaba / Google / Azure traces",
        "Compare LSTM & Transformer with LR, RF, and GB",
        "Add Docker container healing with safe rollback"
    ], font_size=13.5, space_after=8)

    add_line(s3, 0.65, 3.22, 12.03, h=0.012, color=LINE)
    add_textbox(s3, 0.65, 3.36, 12.03, 0.36, "10-Stage System Workflow",
                font_size=17.5, bold=True, color=TOPIC_AMBER)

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

    def draw_simple_flow(items, y_top, node_fill, num_col):
        bw, bh, gap, x0 = 2.15, 1.24, 0.32, 0.65
        for i, (num, ttl, sub) in enumerate(items):
            bx = x0 + i * (bw + gap)
            add_tonal_panel(s3, bx, y_top, bw, bh, fill=node_fill)
            add_textbox(s3, bx + 0.08, y_top + 0.12, bw - 0.16, 0.24,
                        f"Stage {num}", font_size=11.0, bold=True, color=num_col, align=PP_ALIGN.CENTER)
            add_textbox(s3, bx + 0.08, y_top + 0.40, bw - 0.16, 0.34,
                        ttl, font_size=13.5, bold=True, color=TEXT_PRI, align=PP_ALIGN.CENTER)
            add_textbox(s3, bx + 0.08, y_top + 0.78, bw - 0.16, 0.34,
                        sub, font_size=11.5, bold=False, color=TEXT_BODY, align=PP_ALIGN.CENTER)
            if i < len(items) - 1:
                arr = s3.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW,
                                          Inches(bx + bw + 0.06), Inches(y_top + 0.52),
                                          Inches(0.20), Inches(0.18))
                arr.fill.solid()
                arr.fill.fore_color.rgb = num_col
                arr.line.fill.background()

    draw_simple_flow(row1, 3.88, ZONE_BLUE, TOPIC_BLUE)
    add_line(s3, 11.61, 5.12, 0.02, h=0.14, color=TOPIC_TEAL)
    add_line(s3, 1.72, 5.26, 9.91, h=0.02, color=TOPIC_TEAL)
    darr = s3.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(1.63), Inches(5.28), Inches(0.18), Inches(0.18))
    darr.fill.solid()
    darr.fill.fore_color.rgb = TOPIC_TEAL
    darr.line.fill.background()
    draw_simple_flow(row2, 5.50, ZONE_TEAL, TOPIC_TEAL)
    add_notes(s3, "Short keywords keep the slide breathable so faculty can follow the flow while you speak.")

    # =========================================================================
    # SLIDE 4: TOOLS & LIVE SETUP (MINIMAL STACK + CLEAN SUMMARY)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_header_and_footer(s4, 4, TOTAL, "Technology Stack & Deployment",
                          "Implementation", accent_col=TOPIC_BLUE)

    tbl_tools = s4.shapes.add_table(6, 2, Inches(0.65), Inches(1.36), Inches(7.45), Inches(5.10))
    style_structured_table(tbl_tools.table, [2.15, 5.30], [
        ["Layer", "Technologies Used"],
        ["Data & Features", "Python 3.11, NumPy, psutil (10-step rolling stats)"],
        ["ML Models", "Scikit-learn (Isolation Forest, Logistic Regression)"],
        ["Explainability", "Linear weight attribution & domain evidence shares"],
        ["Web App & API", "Flask, Gunicorn, HTML / CSS / SVG / JavaScript"],
        ["Tests & Hosting", "Unittest suites, GitHub, Render HTTPS PaaS"]
    ], font_size=12.5, first_col_tint=True, pad_v_in=0.14)

    add_tonal_panel(s4, 8.45, 1.36, 4.23, 2.48, fill=ZONE_BLUE)
    add_textbox(s4, 8.70, 1.54, 3.73, 0.36, "Live Deployment",
                font_size=17.5, bold=True, color=TOPIC_BLUE)
    add_bullets(s4, 8.70, 2.02, 3.73, 1.65, [
        ("URL:", "xai-cloud-platform.onrender.com"),
        ("Model:", "Cached Seed-42 weights (~2 ms)"),
        ("Lab:", "6 interactive cloud scenarios")
    ], font_size=13.5, space_after=10, lead_color=TOPIC_TEAL)

    add_tonal_panel(s4, 8.45, 4.08, 4.23, 2.38, fill=TBL_EVEN)
    add_textbox(s4, 8.70, 4.26, 3.73, 0.36, "Scope & Next Tools",
                font_size=17.5, bold=True, color=TOPIC_AMBER)
    add_bullets(s4, 8.70, 4.74, 3.73, 1.55, [
        ("Current:", "Safe log simulation only"),
        ("Next:", "PyTorch models & Docker sandbox")
    ], font_size=13.5, space_after=12, lead_color=TOPIC_AMBER)
    add_notes(s4, "Clean 5-row tech summary without crowding module filenames.")

    # =========================================================================
    # SLIDE 5: NEW UI SHOWCASE PART 1
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_header_and_footer(s5, 5, TOTAL, "Live Prototype: Overview & Telemetry",
                          "Dashboard UI  ·  https://xai-cloud-platform.onrender.com",
                          accent_col=TOPIC_TEAL)

    shots_p1 = [
        ("1. System Overview & Metrics",
         "dash_overview_panel.png",
         "CPU Spike recovered state: LOW Risk (0.2997), RECOVERED verdict, 5 live telemetry cards.",
         TOPIC_BLUE),
        ("2. 10-Step Trajectory & Risk Model",
         "dash_temporal_prediction.png",
         "10-step trend chart paired with Logistic Regression score and Seed-42 configuration.",
         TOPIC_TEAL)
    ]
    sw = 5.88
    for i, (st, fn, cap, col) in enumerate(shots_p1):
        bx = 0.65 + i * (sw + 0.27)
        add_textbox(s5, bx, 1.22, sw, 0.36, st, font_size=16.5, bold=True, color=col)
        add_fitted_image(s5, fn, bx, 1.66, sw, 4.50, center_v=True, border_color=LINE)
        add_textbox(s5, bx, 6.26, sw, 0.56, cap, font_size=12.5, bold=False, color=TEXT_BODY)
    add_notes(s5, "Show live Render UI screenshots cleanly.")

    # =========================================================================
    # SLIDE 6: NEW UI SHOWCASE PART 2
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_header_and_footer(s6, 6, TOTAL, "Live Prototype: XAI & Verification",
                          "Dashboard UI  ·  https://xai-cloud-platform.onrender.com",
                          accent_col=TOPIC_TEAL)

    shots_p2 = [
        ("3. Feature Attributions & Root Cause",
         "dash_xai_rootcause.png",
         "Top Memory Leak weights (+1.5015 avg, +0.6479 trend) and domain evidence shares.",
         TOPIC_BLUE),
        ("4. Recovery Verification & Timeline",
         "dash_verify_panel.png",
         "Re-evaluation dropping risk from CRITICAL (0.9035) to LOW (0.1026) with audit log.",
         TOPIC_TEAL)
    ]
    for i, (st, fn, cap, col) in enumerate(shots_p2):
        bx = 0.65 + i * (sw + 0.27)
        add_textbox(s6, bx, 1.22, sw, 0.36, st, font_size=16.5, bold=True, color=col)
        add_fitted_image(s6, fn, bx, 1.66, sw, 4.50, center_v=True, border_color=LINE)
        add_textbox(s6, bx, 6.26, sw, 0.56, cap, font_size=12.5, bold=False, color=TEXT_BODY)
    add_notes(s6, "Walk through XAI feature explanations and verified before/after recovery.")

    # =========================================================================
    # SLIDE 7: EVALUATION RESULTS (1 CLEAR TABLE + 3 BULLETS + 1 LARGE CHART)
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_header_and_footer(s7, 7, TOTAL, "Experimental Results",
                          "5-Seed Evaluation", accent_col=TOPIC_BLUE)

    add_textbox(s7, 0.65, 1.24, 6.45, 0.36, "10-Step Early-Warning Benchmark",
                font_size=17.0, bold=True, color=TOPIC_BLUE)
    tbl_res = s7.shapes.add_table(6, 5, Inches(0.65), Inches(1.70), Inches(6.45), Inches(2.75))
    style_structured_table(
        tbl_res.table, [1.85, 1.15, 1.15, 1.15, 1.15],
        [
            ["Model", "Precision", "Recall", "F1", "ROC-AUC"],
            ["Majority", "0.380", "0.800", "0.514", "—"],
            ["Threshold >85%", "0.997", "0.086", "0.156", "—"],
            ["Logistic Reg.", "0.730", "0.661", "0.692", "0.813"],
            ["Random Forest", "0.805", "0.620", "0.696", "0.819"],
            ["Grad. Boosting", "0.747", "0.701", "0.699", "0.826"]
        ],
        font_size=12.0,
        col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER],
        first_col_tint=True,
        highlight_row_idx=3,
        pad_v_in=0.075
    )

    add_textbox(s7, 0.65, 4.74, 6.45, 0.36, "Key Highlights",
                font_size=17.0, bold=True, color=TOPIC_TEAL)
    add_bullets(s7, 0.65, 5.18, 6.45, 1.65, [
        "180 sequences (7,380 rows); 18.06-step mean warning lead",
        "Disk F1 = 0.864, Memory F1 = 0.787, Isolation Forest F1 = 0.760",
        "6 scenarios tested live; IEEE ICRICE conference paper submitted"
    ], font_size=13.0, space_after=8)

    add_textbox(s7, 7.45, 1.24, 5.23, 0.36, "Model Comparison (5-Seed Mean)",
                font_size=17.0, bold=True, color=TOPIC_TEAL)
    add_fitted_image(s7, "fig4_model_comparison_dark.png", 7.45, 1.80, 5.23, 4.30)
    add_notes(s7, "Single clean benchmark chart paired with concise rounded averages; note std values from backup notes if asked.")

    # =========================================================================
    # SLIDE 8: ACTION PLAN & EXPECTED OUTCOMES (CLEAN & OPEN)
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_header_and_footer(s8, 8, TOTAL, "Action Plan & Scope (Dec 2026 – Apr 2027)",
                          "Roadmap", accent_col=TOPIC_BLUE)

    tbl_plan = s8.shapes.add_table(9, 7, Inches(0.65), Inches(1.26), Inches(12.03), Inches(3.04))
    style_structured_table(
        tbl_plan.table,
        [0.74, 6.79, 0.90, 0.90, 0.90, 0.90, 0.90],
        [
            ["No.", "Planned Activity", "Dec", "Jan", "Feb", "Mar", "Apr"],
            ["1", "Zeroth Review & baseline freeze", "✓", "", "", "", ""],
            ["2", "Public cloud trace preprocessing (Alibaba / Google / Azure)", "✓", "✓", "", "", ""],
            ["3", "LSTM / Transformer benchmarks & XAI tests", "", "✓", "✓", "", ""],
            ["4", "First Review & Draft Report I", "", "✓", "✓", "", ""],
            ["5", "Docker sandbox recovery with rollback", "", "", "✓", "✓", ""],
            ["6", "Stress testing & Second Review", "", "", "✓", "✓", ""],
            ["7", "Scopus / WoS journal submission", "", "", "", "✓", "✓"],
            ["8", "Final Report & Viva-Voce", "", "", "", "", "✓"]
        ],
        font_size=11.5,
        col_aligns=[PP_ALIGN.CENTER, PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER],
        center_ticks=True,
        first_col_tint=True,
        row_height_in=0.33,
        pad_v_in=0.03
    )

    add_tonal_panel(s8, 0.65, 4.58, 5.82, 1.72, fill=ZONE_TEAL)
    add_textbox(s8, 0.88, 4.72, 5.36, 0.34, "Expected Outcomes",
                font_size=16.5, bold=True, color=TOPIC_TEAL)
    add_bullets(s8, 0.88, 5.14, 5.36, 1.05, [
        "Submit extended study to a Scopus / WoS journal",
        "Complete 3 reviews & logbook by April 2027"
    ], font_size=13.0, space_after=8)

    add_tonal_panel(s8, 6.86, 4.58, 5.82, 1.72, fill=TBL_EVEN)
    add_textbox(s8, 7.09, 4.72, 5.36, 0.34, "Current Limitations",
                font_size=16.5, bold=True, color=TOPIC_AMBER)
    add_bullets(s8, 7.09, 5.14, 5.36, 1.05, [
        "Uses synthetic data until Jan–Feb trace tests",
        "Log-only healing until Docker sandbox setup"
    ], font_size=13.0, space_after=8)

    add_textbox(s8, 0.65, 6.56, 12.03, 0.34,
                "Thank You  ·  https://xai-cloud-platform.onrender.com  ·  Rahul TS (URK23CS1135)",
                font_size=12.5, bold=True, color=TOPIC_BLUE, align=PP_ALIGN.CENTER)
    add_notes(s8, "Concise schedule, target outcomes, and clear current boundaries.")

    for target in (NAMED_PPTX, ALIAS_PPTX, DEC_PPTX):
        os.makedirs(os.path.dirname(target), exist_ok=True)
        prs.save(target)
        print(f"Saved minimal 8-slide PPTX: {target}")


if __name__ == "__main__":
    build_presentation()
