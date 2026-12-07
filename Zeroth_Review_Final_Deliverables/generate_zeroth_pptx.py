"""
Generator for the 8-slide Zeroth Review presentation.
Course: 23CS2999 - Project | Karunya Institute of Technology and Sciences
Refined dark navy-slate academic template:
- Clear color hierarchy differentiating titles, topics, table columns, and body text
- Bold strictly reserved for slide titles, topic headings, and table headers
- Top-right blue Karunya crest emblem cleanly placed across all 8 slides
- Larger readable fonts and fresh Obsidian Black UI captures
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
BG = RGBColor(0x12, 0x16, 0x1F)            # Calm dark navy-slate canvas
ZONE_BLUE = RGBColor(0x18, 0x20, 0x30)     # Soft tonal surface (hero / primary callout)
ZONE_TEAL = RGBColor(0x15, 0x24, 0x29)     # Soft tonal surface (verification / Stage 6-10)
TBL_HDR = RGBColor(0x1F, 0x32, 0x4D)       # Distinct muted steel-navy table header
TBL_EVEN = RGBColor(0x17, 0x1D, 0x29)      # Table alternating row
TBL_ODD = RGBColor(0x13, 0x18, 0x23)
TBL_HILITE = RGBColor(0x1C, 0x2D, 0x42)    # Highlight row (Logistic Regression)
LINE = RGBColor(0x2A, 0x34, 0x46)

TEXT_PRI = RGBColor(0xF4, 0xF7, 0xFC)      # Main headings
TEXT_BODY = RGBColor(0xD6, 0xDE, 0xEA)     # Clean regular body text
TEXT_MUTED = RGBColor(0x8D, 0x99, 0xAF)    # Captions & footer
LEAD_TINT = RGBColor(0x9C, 0xBC, 0xEC)     # Normal-weight label accent on bullets

TOPIC_BLUE = RGBColor(0x7E, 0xB0, 0xF2)    # Bold primary topic color
TOPIC_TEAL = RGBColor(0x63, 0xC7, 0xA4)    # Bold secondary / verified outcome topic color
TOPIC_AMBER = RGBColor(0xE5, 0xB5, 0x67)   # Bold caution / milestone topic color
TOPIC_CORAL = RGBColor(0xE6, 0x8E, 0x96)   # Bold problem gap color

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


def add_line(slide, x, y, w, h=0.015, color=LINE):
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def add_tonal_panel(slide, x, y, w, h, fill=ZONE_BLUE, border=None, border_pt=0.6):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    try:
        shp.adjustments[0] = 0.035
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


def add_textbox(slide, x, y, w, h, text="", font_size=13.0, bold=False, italic=False,
                color=TEXT_BODY, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, line_spacing=1.22):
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


def add_bullets(slide, x, y, w, h, items, font_size=13.0, space_after=8,
                color=TEXT_BODY, lead_color=LEAD_TINT, bullet_prefix="• "):
    """Body text stays normal weight (bold=False) per user instruction; only topics/titles are bold."""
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


def add_header_and_footer(slide, slide_num: int, total_slides: int, title: str, section_kicker: str,
                          accent_line=TOPIC_BLUE):
    set_slide_bg(slide, BG)
    add_textbox(slide, 0.65, 0.22, 11.1, 0.26, section_kicker,
                font_size=11.0, bold=True, color=accent_line)
    add_textbox(slide, 0.65, 0.46, 11.1, 0.50, title,
                font_size=25.0, bold=True, color=TEXT_PRI)
    # Exact Karunya crest logo cleanly in top-right corner
    add_fitted_image(slide, "karunya_crest_clean.png", 12.08, 0.20, 0.60, 0.68)
    add_line(slide, 0.65, 1.02, 12.03, h=0.014, color=LINE)

    add_line(slide, 0.65, 7.06, 12.03, h=0.012, color=LINE)
    add_textbox(slide, 0.65, 7.12, 8.6, 0.28,
                "Explainable-AI-Powered Self-Healing Cloud Applications  ·  23CS2999 Zeroth Review",
                font_size=10.0, bold=False, color=TEXT_MUTED)
    add_textbox(slide, 9.4, 7.12, 3.28, 0.28,
                f"Rahul TS (URK23CS1135)  ·  Slide {slide_num} of {total_slides}",
                font_size=10.0, bold=False, color=TOPIC_BLUE, align=PP_ALIGN.RIGHT)


def _set_table_cell_borders(cell, is_header=False, is_last_col=False):
    """Clear header underline + faint column separation so columns read unmistakably."""
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        old = tcPr.find(f"{{{tcPr.nsmap['a']}}}{tag.split(':')[1]}")
        if old is not None:
            tcPr.remove(old)

    # Subtle top/left empty; soft vertical right separator between columns; distinct bottom rule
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


def style_structured_table(table, col_widths_in, rows_data, font_size=11.5,
                           col_aligns=None, center_ticks=False,
                           first_col_tint=False, highlight_row_idx=None,
                           row_height_in=None, pad_v_in=0.055):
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
            cell.margin_left = Inches(0.11)
            cell.margin_right = Inches(0.11)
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
            r.font.size = Pt(font_size + 0.4 if is_hdr else font_size)
            # Bold strictly for headers/topics only; data rows normal weight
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
    # SLIDE 1: TITLE SLIDE (Distinct Navy-Slate Canvas, Top-Right Crest Only)
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, BG)

    # Exact blue Karunya logo cleanly placed in the top-right corner
    add_fitted_image(s1, "karunya_crest_clean.png", 11.74, 0.40, 0.90, 0.98)

    add_textbox(s1, 0.85, 0.48, 10.6, 0.34,
                "Karunya Institute of Technology and Sciences  ·  Division of CSE",
                font_size=14.0, bold=False, color=TEXT_MUTED)
    add_textbox(s1, 0.85, 0.88, 10.6, 0.36,
                "23CS2999 – Project  |  Zeroth Review Presentation (December 2026)",
                font_size=14.5, bold=True, color=TOPIC_BLUE)

    # Clean tonal title zone (no borders)
    add_tonal_panel(s1, 0.85, 1.78, 11.63, 2.38, fill=ZONE_BLUE, border=None)
    add_textbox(s1, 1.15, 2.02, 11.03, 1.32,
                "Explainable-AI-Powered\nSelf-Healing Cloud Applications",
                font_size=38.0, bold=True, color=TEXT_PRI, line_spacing=1.12)
    add_textbox(s1, 1.15, 3.46, 11.03, 0.52,
                "10-step temporal failure prediction, linear feature attribution, and post-healing verification",
                font_size=16.0, bold=False, color=TEXT_BODY)

    # Two distinct tonal metadata zones below
    add_tonal_panel(s1, 0.85, 4.48, 5.65, 1.82, fill=TBL_EVEN, border=None)
    add_textbox(s1, 1.10, 4.66, 5.15, 0.32, "Submitted By", font_size=13.5, bold=True, color=TOPIC_BLUE)
    add_textbox(s1, 1.10, 5.04, 5.15, 0.42, "Rahul TS", font_size=21.0, bold=True, color=TEXT_PRI)
    add_textbox(s1, 1.10, 5.50, 5.15, 0.65,
                "Register No.: URK23CS1135\nIV Year B.Tech Computer Science and Engineering",
                font_size=13.5, bold=False, color=TEXT_BODY)

    add_tonal_panel(s1, 6.83, 4.48, 5.65, 1.82, fill=TBL_EVEN, border=None)
    add_textbox(s1, 7.08, 4.66, 5.15, 0.32, "Project Guide", font_size=13.5, bold=True, color=TOPIC_TEAL)
    add_textbox(s1, 7.08, 5.04, 5.15, 0.42, "Dr. S. Shirly", font_size=21.0, bold=True, color=TEXT_PRI)
    add_textbox(s1, 7.08, 5.50, 5.15, 0.65,
                "Assistant Professor, Division of CSE\nProject Duration: Dec 2026 – Apr 2027",
                font_size=13.5, bold=False, color=TEXT_BODY)

    add_textbox(s1, 0.85, 6.66, 11.63, 0.36,
                "Live Prototype: https://xai-cloud-platform.onrender.com    |    GitHub: github.com/Rahullts/xai_cloud_dashboard_updated",
                font_size=12.0, bold=False, color=TOPIC_AMBER, align=PP_ALIGN.CENTER)
    add_notes(s1, "Title slide clearly separating project title, student/guide metadata, and live deployment URL.")

    # =========================================================================
    # SLIDE 2: PROBLEM STATEMENT & LITERATURE REVIEW
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_header_and_footer(s2, 2, TOTAL, "Problem Statement & Literature Review",
                          "Motivation & Related Work", accent_line=TOPIC_BLUE)

    # Left Top: Subtle tinted Problem Statement callout (borderless)
    add_tonal_panel(s2, 0.65, 1.22, 5.55, 1.92, fill=ZONE_BLUE, border=None)
    add_textbox(s2, 0.85, 1.36, 5.15, 0.36, "Problem Statement",
                font_size=17.0, bold=True, color=TOPIC_BLUE)
    add_textbox(s2, 0.85, 1.78, 5.15, 1.25,
                "Conventional cloud monitoring raises alerts only after fixed limits fail and gives little explanation of why a fault began. Without early warnings or transparent reasons, automated recovery remains risky.",
                font_size=13.5, bold=False, color=TEXT_BODY, line_spacing=1.24)

    # Left Bottom: Key Gaps (Bold coral topic header, normal readable bullets)
    add_textbox(s2, 0.65, 3.36, 5.55, 0.36, "Key Gaps Identified",
                font_size=17.0, bold=True, color=TOPIC_CORAL)
    add_bullets(s2, 0.65, 3.80, 5.55, 3.05, [
        ("Late alerts:", "Static >85% threshold rules miss gradual drift (0.086 recall)."),
        ("No trend context:", "Single snapshots miss slopes and multi-step instability."),
        ("Opaque predictions:", "Black-box models do not show which metric raised risk."),
        ("Unverified fixes:", "Restarts rarely verify whether risk actually came down.")
    ], font_size=13.2, space_after=11, lead_color=TOPIC_AMBER)

    # Right: Distinct Literature Table with clear column header + colored topic column
    add_textbox(s2, 6.50, 1.22, 6.18, 0.36, "Related Work Reviewed (20 Papers)",
                font_size=17.0, bold=True, color=TOPIC_TEAL)
    tbl_lit = s2.shapes.add_table(5, 3, Inches(6.50), Inches(1.66), Inches(6.18), Inches(4.25))
    style_structured_table(tbl_lit.table, [1.58, 2.30, 2.30], [
        ["Research Area", "Key Studies", "Open Gap"],
        ["Cloud AIOps", "Aceto (2013), Lin (2019), Notaro (2021), Bogatinovski (2023)",
         "Surveys lack a unified prototype linking prediction, XAI, and healing."],
        ["Sequence Models", "DeepLog (2017), Donut (2018), OmniAnomaly (2019), InterFusion (2021)",
         "High trace F1 (0.89–0.98), but heavy and hard to interpret."],
        ["Explainable AI", "LIME (2016), SHAP (2017), Li et al. (2023)",
         "Sampling approximations add latency vs. direct linear weights."],
        ["RCA & Healing", "CauseInfer (2014), CloudRanger (2018), Samir (2019), Jiang (2020)",
         "Static rules struggle with drift and skip post-recovery audits."]
    ], font_size=11.0, first_col_tint=True)

    add_tonal_panel(s2, 6.50, 6.08, 6.18, 0.78, fill=ZONE_TEAL, border=None)
    add_textbox(s2, 6.68, 6.18, 5.82, 0.58,
                "Our approach unites 10-step forecasting, exact linear XAI, and 3-state verification inside one lightweight service.",
                font_size=12.2, bold=False, color=TEXT_BODY, line_spacing=1.2)
    add_notes(s2, "Highlight 0.086 static threshold recall and show clearly how table rows compare prior work with our pipeline.")

    # =========================================================================
    # SLIDE 3: OBJECTIVES & 10-STAGE ARCHITECTURE (2-TONE PHASE DIFFERENTIATION)
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_header_and_footer(s3, 3, TOTAL, "Project Objectives & System Architecture",
                          "Objectives & Methodology", accent_line=TOPIC_BLUE)

    add_textbox(s3, 0.65, 1.18, 5.75, 0.36, "Completed Baseline (Phase I)",
                font_size=16.5, bold=True, color=TOPIC_TEAL)
    add_bullets(s3, 0.65, 1.58, 5.75, 1.38, [
        ("10-stage Flask loop:", "Telemetry, prediction, XAI, healing, and check."),
        ("Early warning:", "45 rolling features predicting faults in [t+1, t+10]."),
        ("Linear XAI & audit:", "Exact weights c_i = z_i * w_i and 3-state verdict.")
    ], font_size=12.5, space_after=6, lead_color=TOPIC_TEAL)

    add_textbox(s3, 6.85, 1.18, 5.83, 0.36, "Even-Semester Plan (Dec 2026 – Apr 2027)",
                font_size=16.5, bold=True, color=TOPIC_BLUE)
    add_bullets(s3, 6.85, 1.58, 5.83, 1.38, [
        ("Public cluster traces:", "Validate on Alibaba, Google, or Azure datasets."),
        ("Sequence benchmarks:", "Compare LSTM and Transformer with LR, RF, and GB."),
        ("Container sandbox:", "Upgrade log fixes to Docker actions with rollback.")
    ], font_size=12.5, space_after=6, lead_color=TOPIC_BLUE)

    add_line(s3, 0.65, 3.04, 12.03, h=0.012, color=LINE)
    add_textbox(s3, 0.65, 3.16, 12.03, 0.34, "10-Stage Closed-Loop Architecture",
                font_size=16.5, bold=True, color=TOPIC_AMBER)

    row1 = [
        ("Step 1", "Telemetry", "CPU, Mem, Disk,\nNet Sent / Recv"),
        ("Step 2", "Snapshot Filter", "Isolation Forest\n(n_est = 100)"),
        ("Step 3", "10-Step Window", "Sliding FIFO buffer\n(Warmup 1–9)"),
        ("Step 4", "45 Features", "Mean, delta, slope,\nstd (W = 5, 10)"),
        ("Step 5", "Risk Prediction", "Logistic Regression\nHorizon [t+1, t+10]")
    ]
    row2 = [
        ("Step 6", "Linear XAI", "Attribution score\nc_i = z_i * w_i"),
        ("Step 7", "Root Cause", "Positive domain share\nCPU / Mem / Disk / Net"),
        ("Step 8", "Decision Policy", "LOW <0.30, MED,\nHIGH >=0.60, CRIT >=0.85"),
        ("Step 9", "Simulated Fix", "Targeted action logged\nto recovery_log.txt"),
        ("Step 10", "Verification", "Re-score sequence ->\nRECOV / INCONC / NOT")
    ]

    def draw_flow_row(items, y_top, node_fill, step_col):
        bw, bh, gap, x0 = 2.15, 1.38, 0.32, 0.65
        for i, (st, ttl, dsc) in enumerate(items):
            bx = x0 + i * (bw + gap)
            add_tonal_panel(s3, bx, y_top, bw, bh, fill=node_fill, border=LINE, border_pt=0.6)
            add_textbox(s3, bx + 0.08, y_top + 0.09, bw - 0.16, 0.24,
                        st, font_size=10.5, bold=True, color=step_col, align=PP_ALIGN.CENTER)
            add_textbox(s3, bx + 0.08, y_top + 0.35, bw - 0.16, 0.32,
                        ttl, font_size=13.0, bold=True, color=TEXT_PRI, align=PP_ALIGN.CENTER)
            add_textbox(s3, bx + 0.08, y_top + 0.72, bw - 0.16, 0.58,
                        dsc, font_size=10.5, bold=False, color=TEXT_BODY, align=PP_ALIGN.CENTER, line_spacing=1.15)
            if i < len(items) - 1:
                arr = s3.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW,
                                          Inches(bx + bw + 0.06), Inches(y_top + 0.58),
                                          Inches(0.20), Inches(0.18))
                arr.fill.solid()
                arr.fill.fore_color.rgb = step_col
                arr.line.fill.background()

    # Detection/Prediction stages in slate-blue; XAI/Healing/Verification in slate-teal
    draw_flow_row(row1, 3.64, ZONE_BLUE, TOPIC_BLUE)
    add_line(s3, 11.61, 5.02, 0.02, h=0.14, color=TOPIC_TEAL)
    add_line(s3, 1.72, 5.16, 9.91, h=0.02, color=TOPIC_TEAL)
    darr = s3.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(1.63), Inches(5.18), Inches(0.18), Inches(0.18))
    darr.fill.solid()
    darr.fill.fore_color.rgb = TOPIC_TEAL
    darr.line.fill.background()
    draw_flow_row(row2, 5.40, ZONE_TEAL, TOPIC_TEAL)
    add_notes(s3, "Blue nodes cover detection & forecasting (Steps 1–5); teal nodes cover XAI, healing policy, and recovery verification (Steps 6–10).")

    # =========================================================================
    # SLIDE 4: TOOLS, MODULES & CLOUD SETUP (CLEAR TABLE VS. SIDE SUMMARY)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_header_and_footer(s4, 4, TOTAL, "Tools, Modules & Deployment Setup",
                          "Technology Stack", accent_line=TOPIC_BLUE)

    tbl_tools = s4.shapes.add_table(7, 2, Inches(0.65), Inches(1.24), Inches(7.55), Inches(5.56))
    style_structured_table(tbl_tools.table, [2.15, 5.40], [
        ["System Layer", "Tools & Project Modules"],
        ["Data & Features", "Python 3.11, NumPy, psutil  —  temporal_dataset.py (180 sequences), temporal_features.py (45 features)"],
        ["Machine Learning", "Scikit-learn (IsolationForest, LR, RF, GB, StandardScaler)  —  detector.py, model_artifact_seed42.json"],
        ["XAI & Decision Logic", "Linear LR feature weights & domain evidence shares  —  xai_explainer.py, root_cause.py, decision_engine.py"],
        ["Backend API", "Flask, Gunicorn (wsgi.py)  —  api.py (/api/simulate/start, /api/scan, /healthz), healer.py"],
        ["Web Dashboard", "HTML, CSS, SVG charts, JavaScript  —  dashboard.py (Obsidian dark UI, progressive playback)"],
        ["Testing & Hosting", "Unittest, GitHub, Render  —  tests/test_pipeline.py, test_stability_audit.py, render.yaml"]
    ], font_size=11.5, first_col_tint=True)

    add_tonal_panel(s4, 8.48, 1.24, 4.20, 2.75, fill=ZONE_BLUE, border=None)
    add_textbox(s4, 8.70, 1.40, 3.76, 0.36, "Live Cloud Setup",
                font_size=16.5, bold=True, color=TOPIC_BLUE)
    add_bullets(s4, 8.70, 1.84, 3.76, 2.00, [
        ("Live URL:", "https://xai-cloud-platform.onrender.com (Gunicorn worker, /healthz ok)."),
        ("Fast load:", "Seed-42 LR weights load in ~2 ms with zero retraining delay."),
        ("6 Scenarios:", "Interactive sidebar scenarios with per-tab state isolation.")
    ], font_size=12.5, space_after=8, lead_color=TOPIC_TEAL)

    add_tonal_panel(s4, 8.48, 4.20, 4.20, 2.60, fill=TBL_EVEN, border=None)
    add_textbox(s4, 8.70, 4.36, 3.76, 0.36, "Scope & Upcoming Tools",
                font_size=16.5, bold=True, color=TOPIC_AMBER)
    add_bullets(s4, 8.70, 4.80, 3.76, 1.85, [
        ("Simulation only:", "healer.py logs mitigation strings to recovery_log.txt safely."),
        ("Next semester:", "PyTorch LSTM/Transformer baselines, drift checks, Docker sandbox.")
    ], font_size=12.5, space_after=10, lead_color=TOPIC_AMBER)
    add_notes(s4, "Clean separation between the 2-column technology stack table and the right-hand live Render summary.")

    # =========================================================================
    # SLIDE 5: NEW UI SHOWCASE PART 1
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_header_and_footer(s5, 5, TOTAL, "Live Prototype: Overview & Temporal Monitoring",
                          "Implemented Dashboard  ·  https://xai-cloud-platform.onrender.com",
                          accent_line=TOPIC_TEAL)

    shots_p1 = [
        ("1. System Overview & Live Telemetry",
         "dash_overview_panel.png",
         "Obsidian black UI showing CPU Spike, LOW Risk (0.2997), RECOVERED verdict, pipeline stage bar, and 5 live metrics.",
         TOPIC_BLUE),
        ("2. 10-Step Trajectory & Failure Intelligence",
         "dash_temporal_prediction.png",
         "10-step telemetry line chart paired with the Logistic Regression risk score, Seed-42 config, and 45 temporal features.",
         TOPIC_TEAL)
    ]
    sw = 5.88
    for i, (st, fn, cap, col) in enumerate(shots_p1):
        bx = 0.65 + i * (sw + 0.27)
        add_textbox(s5, bx, 1.18, sw, 0.36, st, font_size=16.0, bold=True, color=col)
        add_fitted_image(s5, fn, bx, 1.62, sw, 4.54, center_v=True, border_color=LINE)
        add_textbox(s5, bx, 6.26, sw, 0.62, cap, font_size=12.0, bold=False, color=TEXT_BODY, line_spacing=1.2)
    add_notes(s5, "Direct screenshots captured from https://xai-cloud-platform.onrender.com.")

    # =========================================================================
    # SLIDE 6: NEW UI SHOWCASE PART 2
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_header_and_footer(s6, 6, TOTAL, "Live Prototype: XAI Reasoning & Recovery Verification",
                          "Implemented Dashboard  ·  https://xai-cloud-platform.onrender.com",
                          accent_line=TOPIC_TEAL)

    shots_p2 = [
        ("3. Deterministic XAI & Failure Category",
         "dash_xai_rootcause.png",
         "Top 5 linear feature weights during Memory Leak (Memory 10-step avg +1.5015, trend +0.6479) and evidence shares.",
         TOPIC_BLUE),
        ("4. Post-Recovery Verification & Event Log",
         "dash_verify_panel.png",
         "Before/after re-prediction confirming risk dropped from CRITICAL (0.9035) to LOW (0.1026) with timeline entries.",
         TOPIC_TEAL)
    ]
    for i, (st, fn, cap, col) in enumerate(shots_p2):
        bx = 0.65 + i * (sw + 0.27)
        add_textbox(s6, bx, 1.18, sw, 0.36, st, font_size=16.0, bold=True, color=col)
        add_fitted_image(s6, fn, bx, 1.62, sw, 4.54, center_v=True, border_color=LINE)
        add_textbox(s6, bx, 6.26, sw, 0.62, cap, font_size=12.0, bold=False, color=TEXT_BODY, line_spacing=1.2)
    add_notes(s6, "Walk through XAI top-5 feature bars and closed-loop before/after verification.")

    # =========================================================================
    # SLIDE 7: BENCHMARK RESULTS & WORK COMPLETED (HIGHLIGHTED LR ROW)
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_header_and_footer(s7, 7, TOTAL, "Evaluation Results & Work Completed",
                          "Quantitative Benchmarks", accent_line=TOPIC_BLUE)

    add_textbox(s7, 0.65, 1.18, 6.95, 0.36,
                "5-Seed Temporal Prediction (10-Step Horizon, 1,230 Test Rows / Seed)",
                font_size=15.0, bold=True, color=TOPIC_BLUE)
    tbl_res = s7.shapes.add_table(6, 5, Inches(0.65), Inches(1.58), Inches(6.95), Inches(2.60))
    style_structured_table(
        tbl_res.table, [2.07, 1.22, 1.22, 1.22, 1.22],
        [
            ["Model", "Precision", "Recall", "F1-Score", "ROC-AUC"],
            ["Majority Baseline", "0.380 ± 0.193", "0.800 ± 0.400", "0.514 ± 0.259", "—"],
            ["Threshold (>85%)", "0.997 ± 0.006", "0.086 ± 0.031", "0.156 ± 0.054", "—"],
            ["Logistic Reg. (Used)", "0.730 ± 0.049", "0.661 ± 0.050", "0.692 ± 0.036", "0.813 ± 0.021"],
            ["Random Forest", "0.805 ± 0.047", "0.620 ± 0.057", "0.696 ± 0.021", "0.819 ± 0.005"],
            ["Gradient Boosting", "0.747 ± 0.137", "0.701 ± 0.127", "0.699 ± 0.030", "0.826 ± 0.013"]
        ],
        font_size=11.0,
        col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER],
        first_col_tint=True,
        highlight_row_idx=3
    )

    add_tonal_panel(s7, 0.65, 4.34, 6.95, 2.52, fill=ZONE_BLUE, border=None)
    add_textbox(s7, 0.85, 4.48, 6.55, 0.36, "Key Findings & Deliverables Completed",
                font_size=15.5, bold=True, color=TOPIC_TEAL)
    add_bullets(s7, 0.85, 4.90, 6.55, 1.88, [
        ("Dataset & warning lead:", "180 isolated sequences (7,380 rows); 18.06 steps mean lead time."),
        ("Detection peaks:", "Disk F1 = 0.864, Memory F1 = 0.787, Isolation Forest F1 = 0.760."),
        ("Live app & paper:", "All 6 live Render scenarios verified; IEEE ICRICE paper + 7 labs completed.")
    ], font_size=12.4, space_after=8, lead_color=TOPIC_AMBER)

    add_textbox(s7, 7.90, 1.18, 4.78, 0.32, "5-Seed Model Comparison",
                font_size=14.5, bold=True, color=TOPIC_BLUE)
    add_fitted_image(s7, "fig4_model_comparison_dark.png", 7.90, 1.52, 4.78, 2.48)

    add_textbox(s7, 7.90, 4.14, 4.78, 0.32, "Sample XAI Feature Attributions",
                font_size=14.5, bold=True, color=TOPIC_TEAL)
    add_fitted_image(s7, "fig6_xai_contributions_dark.png", 7.90, 4.48, 4.78, 2.38)
    add_notes(s7, "Highlighted Logistic Regression row makes model choice clear immediately for review faculty.")

    # =========================================================================
    # SLIDE 8: ACTION PLAN, OUTCOMES & LIMITATIONS
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_header_and_footer(s8, 8, TOTAL, "Action Plan (Dec 2026 – Apr 2027) & Conclusion",
                          "Schedule & Expected Outcomes", accent_line=TOPIC_BLUE)

    tbl_plan = s8.shapes.add_table(9, 7, Inches(0.65), Inches(1.18), Inches(12.03), Inches(2.90))
    style_structured_table(
        tbl_plan.table,
        [0.74, 6.79, 0.90, 0.90, 0.90, 0.90, 0.90],
        [
            ["Sl. No", "Planned Activity (Log Book Schedule)", "Dec 26", "Jan 27", "Feb 27", "Mar 27", "Apr 27"],
            ["1", "Zeroth Review, problem refinement, and prototype baseline freeze", "✓", "", "", "", ""],
            ["2", "Real cloud trace dataset acquisition & preprocessing (Alibaba/Google/Azure)", "✓", "✓", "", "", ""],
            ["3", "Temporal model comparison (LR/RF/GB vs. LSTM/Transformer) & XAI checks", "", "✓", "✓", "", ""],
            ["4", "First Review and Project Report Draft I (20–25 pages)", "", "✓", "✓", "", ""],
            ["5", "Docker/container sandbox remediation testbed with safe rollback", "", "", "✓", "✓", ""],
            ["6", "Multi-fault stress testing and Second Review (30–40 pages report)", "", "", "✓", "✓", ""],
            ["7", "Scopus / Web of Science journal manuscript expansion and submission", "", "", "", "✓", "✓"],
            ["8", "Outcome proof attachment, Third Review, Final Report, and Viva-Voce", "", "", "", "", "✓"]
        ],
        font_size=10.8,
        col_aligns=[PP_ALIGN.CENTER, PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER],
        center_ticks=True,
        first_col_tint=True,
        row_height_in=0.315,
        pad_v_in=0.025
    )

    add_tonal_panel(s8, 0.65, 4.38, 5.82, 2.02, fill=ZONE_TEAL, border=None)
    add_textbox(s8, 0.85, 4.50, 5.42, 0.34, "Target Outcomes & Reviews",
                font_size=16.0, bold=True, color=TOPIC_TEAL)
    add_bullets(s8, 0.85, 4.90, 5.42, 1.44, [
        ("Journal target:", "Submit real-trace results to a Scopus / WoS journal."),
        ("Optional copyright:", "Check software copyright eligibility with Dr. S. Shirly."),
        ("Reviews:", "Complete 3 reviews and logbook updates through Apr 2027.")
    ], font_size=12.2, space_after=6, lead_color=TOPIC_TEAL)

    add_tonal_panel(s8, 6.86, 4.38, 5.82, 2.02, fill=TBL_EVEN, border=None)
    add_textbox(s8, 7.06, 4.50, 5.42, 0.34, "Current Limitations",
                font_size=16.0, bold=True, color=TOPIC_AMBER)
    add_bullets(s8, 7.06, 4.90, 5.42, 1.44, [
        ("Synthetic training data:", "Production cluster traces remain for Jan–Feb tests."),
        ("Simulated healing:", "healer.py logs fixes until Docker sandbox integration."),
        ("Sudden faults:", "CPU spikes (0.529 F1) give shorter warning than leaks.")
    ], font_size=12.2, space_after=6, lead_color=TOPIC_AMBER)

    add_textbox(s8, 0.65, 6.60, 12.03, 0.32,
                "Thank You   |   Live Demo: https://xai-cloud-platform.onrender.com   |   Rahul TS (URK23CS1135)   |   Guide: Dr. S. Shirly",
                font_size=12.0, bold=True, color=TOPIC_BLUE, align=PP_ALIGN.CENTER)
    add_notes(s8, "Wrap up with clear Log Book milestones, honest current limits, and target outcomes.")

    for target in (NAMED_PPTX, ALIAS_PPTX, DEC_PPTX):
        os.makedirs(os.path.dirname(target), exist_ok=True)
        prs.save(target)
        print(f"Saved refined 8-slide PPTX: {target}")


if __name__ == "__main__":
    build_presentation()
