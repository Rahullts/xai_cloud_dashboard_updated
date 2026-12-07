"""
Generator for the clean 8-slide Zeroth Review presentation.
Course: 23CS2999 - Project | Karunya Institute of Technology and Sciences
Restrained charcoal dark design: minimal borderless layout, larger typography,
top-right Karunya emblem, and fresh Obsidian Black UI screenshots.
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

# Restrained Charcoal Dark Palette (no template stripes or bright borders)
BG = RGBColor(0x16, 0x18, 0x1D)
SURFACE = RGBColor(0x1D, 0x20, 0x28)
LINE = RGBColor(0x2D, 0x32, 0x3E)
TEXT_PRI = RGBColor(0xF2, 0xF4, 0xF8)
TEXT_BODY = RGBColor(0xCA, 0xD0, 0xDA)
TEXT_MUTED = RGBColor(0x8B, 0x93, 0xA2)
STEEL = RGBColor(0x8E, 0xAA, 0xD6)
SAGE = RGBColor(0x5E, 0xBA, 0x98)

FONT_HEAD = "Segoe UI Semibold"
FONT_BODY = "Segoe UI"
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


def img_path(name: str) -> str:
    p = os.path.join(ASSETS_DIR, name)
    if not os.path.exists(p):
        raise FileNotFoundError(f"Missing asset: {p}")
    return p


def add_fitted_image(slide, fname: str, box_x: float, box_y: float, box_w: float, box_h: float,
                     center_v: bool = True):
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
    return slide.shapes.add_picture(p, Inches(x), Inches(y), width=Inches(draw_w), height=Inches(draw_h))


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


def add_node_rect(slide, x, y, w, h, fill=SURFACE, border=LINE, border_pt=0.75):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    try:
        shp.adjustments[0] = 0.05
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


def add_textbox(slide, x, y, w, h, text="", font_size=12.5, font_name=FONT_BODY, bold=False,
                italic=False, color=TEXT_BODY, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP,
                line_spacing=1.22):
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


def add_bullets(slide, x, y, w, h, items, font_size=12.5, space_after=8,
                color=TEXT_BODY, lead_color=TEXT_PRI, bullet_prefix="• "):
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
            r0.font.name = FONT_HEAD
            r0.font.size = Pt(font_size)
            r0.font.bold = True
            r0.font.color.rgb = lead_color
            r1 = p.add_run()
            r1.text = rest
            r1.font.name = FONT_BODY
            r1.font.size = Pt(font_size)
            r1.font.color.rgb = color
        else:
            r = p.add_run()
            r.text = f"{bullet_prefix}{item}"
            r.font.name = FONT_BODY
            r.font.size = Pt(font_size)
            r.font.color.rgb = color
    return tb


def add_header_and_footer(slide, slide_num: int, total_slides: int, title: str, kicker: str):
    set_slide_bg(slide, BG)
    add_textbox(slide, 0.65, 0.24, 11.2, 0.26, kicker,
                font_size=10.5, font_name=FONT_HEAD, color=STEEL)
    add_textbox(slide, 0.65, 0.48, 11.2, 0.48, title,
                font_size=24.0, font_name=FONT_HEAD, bold=True, color=TEXT_PRI)
    # Clean Karunya crest symbol alone in top-right corner
    add_fitted_image(slide, "karunya_crest_clean.png", 12.10, 0.22, 0.58, 0.66)
    add_line(slide, 0.65, 1.02, 12.03, h=0.012, color=LINE)

    add_line(slide, 0.65, 7.06, 12.03, h=0.012, color=LINE)
    add_textbox(slide, 0.65, 7.12, 8.6, 0.28,
                "Explainable-AI-Powered Self-Healing Cloud Applications  ·  23CS2999 Zeroth Review",
                font_size=9.5, color=TEXT_MUTED)
    add_textbox(slide, 9.4, 7.12, 3.28, 0.28,
                f"Rahul TS (URK23CS1135)  ·  {slide_num} / {total_slides}",
                font_size=9.5, font_name=FONT_HEAD, color=TEXT_MUTED, align=PP_ALIGN.RIGHT)


def _set_clean_row_borders(cell, bottom_hex="2D323E", is_header=False):
    """Apply subtle horizontal row dividers only (no heavy vertical or outer boxes)."""
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        old = tcPr.find(f"{{{tcPr.nsmap['a']}}}{tag.split(':')[1]}")
        if old is not None:
            tcPr.remove(old)
    for tag in ("a:lnL", "a:lnR", "a:lnT"):
        if tag == "a:lnT" and is_header:
            ln = parse_xml(
                f'<{tag} {nsdecls("a")} w="9525" cap="flat" cmpd="sng" algn="ctr">'
                f'<a:solidFill><a:srgbClr val="3D4454"/></a:solidFill></{tag}>'
            )
        else:
            ln = parse_xml(f'<{tag} {nsdecls("a")}><a:noFill/></{tag}>')
        tcPr.append(ln)
    b_width = 12700 if is_header else 6350
    b_col = "3D4454" if is_header else bottom_hex
    lnB = parse_xml(
        f'<a:lnB {nsdecls("a")} w="{b_width}" cap="flat" cmpd="sng" algn="ctr">'
        f'<a:solidFill><a:srgbClr val="{b_col}"/></a:solidFill></a:lnB>'
    )
    tcPr.append(lnB)


def style_minimal_table(table, col_widths_in, rows_data, font_size=11.0,
                        col_aligns=None, center_ticks=False, row_height_in=None, pad_v_in=0.06):
    tblPr = table._tbl.tblPr
    for child in list(tblPr):
        if child.tag.endswith("tableStyleId"):
            tblPr.remove(child)
    for ci, w in enumerate(col_widths_in):
        table.columns[ci].width = Inches(w)
    for ri, row in enumerate(rows_data):
        if row_height_in is not None:
            table.rows[ri].height = Inches(row_height_in)
        is_hdr = (ri == 0)
        bg = SURFACE if (is_hdr or ri % 2 == 0) else BG
        for ci, val in enumerate(row):
            cell = table.cell(ri, ci)
            _set_clean_row_borders(cell, is_header=is_hdr)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.10)
            cell.margin_right = Inches(0.10)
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
            r.font.name = FONT_HEAD if is_hdr else FONT_BODY
            r.font.size = Pt(font_size if not is_hdr else font_size + 0.3)
            r.font.bold = is_hdr or (center_ticks and str(val).strip() == "✓")
            if is_hdr:
                r.font.color.rgb = TEXT_PRI
            elif center_ticks and str(val).strip() == "✓":
                r.font.color.rgb = SAGE
                r.font.size = Pt(font_size + 2.5)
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
    # SLIDE 1: CLEAN COVER SLIDE (ONLY TOP-RIGHT CREST LOGO, NO BOXES/BORDERS)
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, BG)

    # Top-right Karunya symbol only
    add_fitted_image(s1, "karunya_crest_clean.png", 11.78, 0.42, 0.88, 0.96)

    add_textbox(s1, 0.85, 0.52, 10.6, 0.34,
                "Karunya Institute of Technology and Sciences  ·  Division of CSE",
                font_size=13.5, font_name=FONT_HEAD, color=TEXT_MUTED)
    add_textbox(s1, 0.85, 0.90, 10.6, 0.36,
                "23CS2999 Project  |  Zeroth Review Presentation (December 2026)",
                font_size=14.0, font_name=FONT_HEAD, color=STEEL)

    add_textbox(s1, 0.85, 2.05, 11.6, 1.35,
                "Explainable-AI-Powered\nSelf-Healing Cloud Applications",
                font_size=36.0, font_name=FONT_HEAD, bold=True, color=TEXT_PRI, line_spacing=1.12)
    add_textbox(s1, 0.85, 3.60, 11.2, 0.65,
                "10-step temporal failure prediction, transparent feature attribution, and post-healing verification",
                font_size=16.0, color=TEXT_BODY)

    add_line(s1, 0.85, 4.46, 11.63, h=0.015, color=LINE)

    # Clean two-column open credits (no card boxes)
    add_textbox(s1, 0.85, 4.78, 5.5, 0.30, "Submitted By", font_size=11.5, font_name=FONT_HEAD, color=STEEL)
    add_textbox(s1, 0.85, 5.10, 5.5, 0.42, "Rahul TS", font_size=20.0, font_name=FONT_HEAD, bold=True, color=TEXT_PRI)
    add_textbox(s1, 0.85, 5.54, 5.5, 0.65,
                "Register No.: URK23CS1135\nIV Year B.Tech Computer Science and Engineering",
                font_size=13.0, color=TEXT_BODY)

    add_textbox(s1, 6.85, 4.78, 5.6, 0.30, "Project Guide", font_size=11.5, font_name=FONT_HEAD, color=STEEL)
    add_textbox(s1, 6.85, 5.10, 5.6, 0.42, "Dr. S. Shirly", font_size=20.0, font_name=FONT_HEAD, bold=True, color=TEXT_PRI)
    add_textbox(s1, 6.85, 5.54, 5.6, 0.65,
                "Assistant Professor, Division of CSE\nDuration: Dec 2026 – Apr 2027",
                font_size=13.0, color=TEXT_BODY)

    add_line(s1, 0.85, 6.62, 11.63, h=0.012, color=LINE)
    add_textbox(s1, 0.85, 6.76, 11.63, 0.36,
                "Live Demo: https://xai-cloud-platform.onrender.com    |    GitHub: github.com/Rahullts/xai_cloud_dashboard_updated",
                font_size=11.0, color=TEXT_MUTED)
    add_notes(s1, "Clean cover slide introducing the 23CS2999 project continuation, team details, and live URL.")

    # =========================================================================
    # SLIDE 2: PROBLEM STATEMENT & LITERATURE REVIEW (NO EXTRA BOXES)
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_header_and_footer(s2, 2, TOTAL, "Problem Statement & Literature Review",
                          "Motivation & Related Work")

    # Left open column: Problem Statement + 4 Key Gaps (large readable fonts)
    add_textbox(s2, 0.65, 1.24, 5.55, 0.36, "Problem Statement",
                font_size=16.0, font_name=FONT_HEAD, bold=True, color=TEXT_PRI)
    add_textbox(s2, 0.65, 1.66, 5.55, 1.45,
                "Conventional cloud monitoring raises alerts only after fixed limits are crossed and rarely explains what caused a fault. Without early warnings or clear reasons, operators cannot trust automated self-healing.",
                font_size=13.5, color=TEXT_BODY, line_spacing=1.28)

    add_textbox(s2, 0.65, 3.30, 5.55, 0.36, "Key Gaps Identified",
                font_size=16.0, font_name=FONT_HEAD, bold=True, color=TEXT_PRI)
    add_bullets(s2, 0.65, 3.74, 5.55, 3.10, [
        ("Late alerts:", "Static >85% threshold rules miss gradual leaks (only 0.086 recall)."),
        ("No trend context:", "Single snapshots overlook slopes and multi-step instability."),
        ("Black-box predictions:", "Complex models omit clear per-metric failure reasons."),
        ("No post-fix check:", "Automated restarts rarely confirm whether risk actually dropped.")
    ], font_size=13.0, space_after=12)

    # Subtle vertical separator
    add_line(s2, 6.42, 1.24, 0.012, h=5.55, color=LINE)

    # Right open column: Clean 3-column Literature Table (minimal horizontal dividers)
    add_textbox(s2, 6.68, 1.24, 6.00, 0.36, "Related Work Reviewed (20 Papers)",
                font_size=16.0, font_name=FONT_HEAD, bold=True, color=TEXT_PRI)
    tbl_lit = s2.shapes.add_table(5, 3, Inches(6.68), Inches(1.68), Inches(6.00), Inches(4.15))
    style_minimal_table(tbl_lit.table, [1.55, 2.22, 2.23], [
        ["Area", "Studies", "Open Gap"],
        ["Cloud AIOps", "Aceto (2013), Lin (2019), Notaro (2021), Bogatinovski (2023)",
         "Surveys rarely unite prediction, XAI, and healing end to end."],
        ["Sequence Models", "DeepLog (2017), Donut (2018), OmniAnomaly (2019), InterFusion (2021)",
         "High F1 (0.89–0.98) on traces, but black-box and heavy."],
        ["Explainable AI", "LIME (2016), SHAP (2017), Li et al. (2023)",
         "Sampling approximations add latency vs. direct linear weights."],
        ["RCA & Healing", "CauseInfer (2014), CloudRanger (2018), Samir (2019), Jiang (2020)",
         "Static rules miss metric drift and omit recovery checks."]
    ], font_size=10.8)

    add_textbox(s2, 6.68, 6.02, 6.00, 0.80,
                "Takeaway: Combining 10-step early forecasting, exact linear XAI, and 3-state verification inside one lightweight service.",
                font_size=12.5, italic=True, color=STEEL, line_spacing=1.24)
    add_notes(s2, "Highlight 0.086 static threshold recall and summarize how the 20 reviewed papers motivate combining prediction, XAI, and verification.")

    # =========================================================================
    # SLIDE 3: OBJECTIVES & PROPOSED ARCHITECTURE (ARCHITECTURE PRESERVED, NO STRIPES)
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_header_and_footer(s3, 3, TOTAL, "Project Objectives & System Architecture",
                          "Objectives & Methodology")

    # Clean two open columns on top (concise 1-line items with clear breathing space)
    add_textbox(s3, 0.65, 1.18, 5.75, 0.34, "Completed Baseline (Phase I)",
                font_size=15.0, font_name=FONT_HEAD, bold=True, color=TEXT_PRI)
    add_bullets(s3, 0.65, 1.56, 5.75, 1.40, [
        ("10-stage Flask loop:", "Telemetry, prediction, XAI, healing, and verification."),
        ("Early warning:", "45 rolling features over 10 steps predicting [t+1, t+10]."),
        ("Exact XAI & check:", "Linear weights c_i = z_i * w_i and 3-state recovery.")
    ], font_size=11.8, space_after=7)

    add_textbox(s3, 6.85, 1.18, 5.83, 0.34, "Even-Semester Goals (Dec 2026 – Apr 2027)",
                font_size=15.0, font_name=FONT_HEAD, bold=True, color=TEXT_PRI)
    add_bullets(s3, 6.85, 1.56, 5.83, 1.40, [
        ("Public cluster traces:", "Validate on Alibaba, Google, or Azure datasets."),
        ("Sequence models:", "Compare LSTM and Transformer against LR, RF, and GB."),
        ("Container sandbox:", "Upgrade log fixes to Docker actions with rollback.")
    ], font_size=11.8, space_after=7)

    add_line(s3, 0.65, 3.04, 12.03, h=0.012, color=LINE)
    add_textbox(s3, 0.65, 3.16, 12.03, 0.34, "10-Stage Closed-Loop Architecture",
                font_size=15.0, font_name=FONT_HEAD, bold=True, color=TEXT_PRI)

    # Clean neutral architecture nodes (no blue/teal header stripes)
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

    def draw_clean_flow(items, y_top):
        bw, bh, gap, x0 = 2.15, 1.38, 0.32, 0.65
        for i, (st, ttl, dsc) in enumerate(items):
            bx = x0 + i * (bw + gap)
            add_node_rect(s3, bx, y_top, bw, bh, fill=SURFACE, border=LINE, border_pt=0.8)
            add_textbox(s3, bx + 0.10, y_top + 0.10, bw - 0.20, 0.24,
                        st, font_size=10.0, font_name=FONT_HEAD, color=STEEL, align=PP_ALIGN.CENTER)
            add_textbox(s3, bx + 0.10, y_top + 0.36, bw - 0.20, 0.32,
                        ttl, font_size=12.5, font_name=FONT_HEAD, bold=True, color=TEXT_PRI, align=PP_ALIGN.CENTER)
            add_textbox(s3, bx + 0.08, y_top + 0.72, bw - 0.16, 0.58,
                        dsc, font_size=10.2, color=TEXT_BODY, align=PP_ALIGN.CENTER, line_spacing=1.15)
            if i < len(items) - 1:
                arr = s3.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW,
                                          Inches(bx + bw + 0.06), Inches(y_top + 0.58),
                                          Inches(0.20), Inches(0.18))
                arr.fill.solid()
                arr.fill.fore_color.rgb = TEXT_MUTED
                arr.line.fill.background()

    draw_clean_flow(row1, 3.68)
    # Clean routing arrow Step 5 -> Step 6
    add_line(s3, 11.61, 5.06, 0.02, h=0.14, color=TEXT_MUTED)
    add_line(s3, 1.72, 5.20, 9.91, h=0.02, color=TEXT_MUTED)
    darr = s3.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(1.63), Inches(5.22), Inches(0.18), Inches(0.18))
    darr.fill.solid()
    darr.fill.fore_color.rgb = TEXT_MUTED
    darr.line.fill.background()
    draw_clean_flow(row2, 5.42)
    add_notes(s3, "Walk cleanly through the completed Phase I baseline, Even-Sem goals, and the 10-stage workflow.")

    # =========================================================================
    # SLIDE 4: IMPLEMENTATION TOOLS & LIVE SETUP (SIMPLIFIED 2-COLUMN TABLE)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_header_and_footer(s4, 4, TOTAL, "Tools, Modules & Deployment Setup",
                          "Technology Stack")

    tbl_tools = s4.shapes.add_table(7, 2, Inches(0.65), Inches(1.24), Inches(7.55), Inches(5.56))
    style_minimal_table(tbl_tools.table, [2.15, 5.40], [
        ["Layer", "Tools & Project Modules"],
        ["Data & Features", "Python 3.11, NumPy, psutil  ·  temporal_dataset.py (180 sequences), temporal_features.py (45 features)"],
        ["Machine Learning", "Scikit-learn (IsolationForest, LR, RF, GB, StandardScaler)  ·  detector.py, model_artifact_seed42.json"],
        ["Explainability & Policy", "Linear LR feature weights & domain evidence shares  ·  xai_explainer.py, root_cause.py, decision_engine.py"],
        ["Backend API", "Flask, Gunicorn (wsgi.py)  ·  api.py (/api/simulate/start, /api/scan, /healthz), healer.py"],
        ["Web Dashboard", "HTML, CSS, SVG, JavaScript  ·  dashboard.py (Obsidian dark UI, live telemetry & playback)"],
        ["Testing & Hosting", "Unittest, GitHub, Render  ·  tests/test_pipeline.py, test_stability_audit.py, render.yaml"]
    ], font_size=11.2)

    add_line(s4, 8.42, 1.24, 0.012, h=5.56, color=LINE)

    add_textbox(s4, 8.68, 1.24, 4.00, 0.34, "Live Cloud Setup",
                font_size=16.0, font_name=FONT_HEAD, bold=True, color=TEXT_PRI)
    add_bullets(s4, 8.68, 1.66, 4.00, 2.55, [
        ("Live URL:", "https://xai-cloud-platform.onrender.com (Gunicorn worker, /healthz ready)."),
        ("Fast startup:", "Cached Seed-42 weights load in ~2 ms with zero retraining delay."),
        ("6 Scenarios:", "Interactive sidebar scenarios with isolated per-tab sessions.")
    ], font_size=12.2, space_after=10)

    add_textbox(s4, 8.68, 4.30, 4.00, 0.34, "Scope & Next-Phase Tools",
                font_size=16.0, font_name=FONT_HEAD, bold=True, color=TEXT_PRI)
    add_bullets(s4, 8.68, 4.72, 4.00, 2.05, [
        ("Safe simulation:", "healer.py logs mitigation strings to recovery_log.txt without editing live servers."),
        ("Next additions:", "PyTorch LSTM/Transformer baselines, drift checks, and Docker sandbox recovery.")
    ], font_size=12.2, space_after=10)
    add_notes(s4, "Keep table concise with 2 columns and clear module names; clarify simulation scope cleanly.")

    # =========================================================================
    # SLIDE 5: NEW UI SHOWCASE PART 1 (CLEAN BORDERLESS SCREENSHOTS)
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_header_and_footer(s5, 5, TOTAL, "Live Prototype: Overview & Temporal Monitoring",
                          "Implemented Dashboard  ·  https://xai-cloud-platform.onrender.com")

    shots_p1 = [
        ("1. System Overview & Live Telemetry",
         "dash_overview_panel.png",
         "Obsidian black UI showing CPU Spike, LOW Risk (0.2997), RECOVERED verdict, pipeline stage bar, and 5 live metrics."),
        ("2. 10-Step Trajectory & Failure Intelligence",
         "dash_temporal_prediction.png",
         "10-step telemetry line chart paired with the Logistic Regression risk score, Seed-42 config, and 45 temporal features.")
    ]
    sw = 5.88
    for i, (st, fn, cap) in enumerate(shots_p1):
        bx = 0.65 + i * (sw + 0.27)
        add_textbox(s5, bx, 1.20, sw, 0.34, st,
                    font_size=15.0, font_name=FONT_HEAD, bold=True, color=TEXT_PRI)
        add_fitted_image(s5, fn, bx, 1.62, sw, 4.58, center_v=True)
        add_textbox(s5, bx, 6.28, sw, 0.60, cap,
                    font_size=11.5, color=TEXT_BODY, line_spacing=1.2)
    add_notes(s5, "Direct captures from https://xai-cloud-platform.onrender.com showing the new Obsidian black dashboard UI.")

    # =========================================================================
    # SLIDE 6: NEW UI SHOWCASE PART 2 (CLEAN BORDERLESS SCREENSHOTS)
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_header_and_footer(s6, 6, TOTAL, "Live Prototype: XAI Reasoning & Recovery Verification",
                          "Implemented Dashboard  ·  https://xai-cloud-platform.onrender.com")

    shots_p2 = [
        ("3. Deterministic XAI & Failure Category",
         "dash_xai_rootcause.png",
         "Top 5 linear feature weights during Memory Leak (Memory 10-step avg +1.5015, trend +0.6479) and evidence shares."),
        ("4. Post-Recovery Verification & Event Log",
         "dash_verify_panel.png",
         "Before/after re-prediction confirming risk dropped from CRITICAL (0.9035) to LOW (0.1026) with timeline entries.")
    ]
    for i, (st, fn, cap) in enumerate(shots_p2):
        bx = 0.65 + i * (sw + 0.27)
        add_textbox(s6, bx, 1.20, sw, 0.34, st,
                    font_size=15.0, font_name=FONT_HEAD, bold=True, color=TEXT_PRI)
        add_fitted_image(s6, fn, bx, 1.62, sw, 4.58, center_v=True)
        add_textbox(s6, bx, 6.28, sw, 0.60, cap,
                    font_size=11.5, color=TEXT_BODY, line_spacing=1.2)
    add_notes(s6, "Walk through XAI attribution bars and closed-loop verification evidence from the live Render app.")

    # =========================================================================
    # SLIDE 7: BENCHMARK RESULTS & WORK COMPLETED (UNBOXED OPEN LAYOUT)
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_header_and_footer(s7, 7, TOTAL, "Evaluation Results & Work Completed",
                          "Quantitative Benchmarks")

    add_textbox(s7, 0.65, 1.18, 6.95, 0.34,
                "5-Seed Temporal Prediction (10-Step Horizon, 1,230 Test Rows / Seed)",
                font_size=13.5, font_name=FONT_HEAD, bold=True, color=TEXT_PRI)
    tbl_res = s7.shapes.add_table(6, 5, Inches(0.65), Inches(1.56), Inches(6.95), Inches(2.55))
    style_minimal_table(tbl_res.table, [2.05, 1.22, 1.22, 1.24, 1.22], [
        ["Model", "Precision", "Recall", "F1-Score", "ROC-AUC"],
        ["Majority Baseline", "0.380 ± 0.193", "0.800 ± 0.400", "0.514 ± 0.259", "—"],
        ["Threshold (>85%)", "0.997 ± 0.006", "0.086 ± 0.031", "0.156 ± 0.054", "—"],
        ["Logistic Reg. (Used)", "0.730 ± 0.049", "0.661 ± 0.050", "0.692 ± 0.036", "0.813 ± 0.021"],
        ["Random Forest", "0.805 ± 0.047", "0.620 ± 0.057", "0.696 ± 0.021", "0.819 ± 0.005"],
        ["Gradient Boosting", "0.747 ± 0.137", "0.701 ± 0.127", "0.699 ± 0.030", "0.826 ± 0.013"]
    ], font_size=10.5, col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER])

    add_textbox(s7, 0.65, 4.30, 6.95, 0.34, "Key Findings & Deliverables Completed",
                font_size=14.5, font_name=FONT_HEAD, bold=True, color=TEXT_PRI)
    add_bullets(s7, 0.65, 4.68, 6.95, 2.25, [
        ("Dataset & warning lead:", "180 isolated sequences (7,380 rows); 18.06 steps mean advance lead."),
        ("Detection peaks:", "Disk F1 = 0.864, Memory F1 = 0.787, Isolation Forest F1 = 0.760."),
        ("Live prototype & paper:", "All 6 live Render scenarios verified; IEEE ICRICE paper submitted + 7 lab records done.")
    ], font_size=12.0, space_after=8)

    add_line(s7, 7.80, 1.18, 0.012, h=5.65, color=LINE)

    add_textbox(s7, 8.00, 1.18, 4.68, 0.30, "5-Seed Model Comparison",
                font_size=13.5, font_name=FONT_HEAD, bold=True, color=TEXT_PRI)
    add_fitted_image(s7, "fig4_model_comparison_dark.png", 8.00, 1.50, 4.68, 2.45)

    add_textbox(s7, 8.00, 4.10, 4.68, 0.30, "Sample XAI Feature Attributions",
                font_size=13.5, font_name=FONT_HEAD, bold=True, color=TEXT_PRI)
    add_fitted_image(s7, "fig6_xai_contributions_dark.png", 8.00, 4.44, 4.68, 2.40)
    add_notes(s7, "Present why Logistic Regression was selected: matches RF/GB performance within std dev while giving exact linear explanations.")

    # =========================================================================
    # SLIDE 8: ACTION PLAN, LIMITATIONS & EXPECTED OUTCOMES
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_header_and_footer(s8, 8, TOTAL, "Action Plan (Dec 2026 – Apr 2027) & Conclusion",
                          "Schedule & Target Outcomes")

    tbl_plan = s8.shapes.add_table(9, 7, Inches(0.65), Inches(1.16), Inches(12.03), Inches(2.82))
    style_minimal_table(
        tbl_plan.table,
        [0.72, 6.81, 0.90, 0.90, 0.90, 0.90, 0.90],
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
        font_size=10.2,
        col_aligns=[PP_ALIGN.CENTER, PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER],
        center_ticks=True,
        row_height_in=0.31,
        pad_v_in=0.025
    )

    add_textbox(s8, 0.65, 4.38, 5.75, 0.32, "Target Outcomes & Reviews",
                font_size=15.0, font_name=FONT_HEAD, bold=True, color=TEXT_PRI)
    add_bullets(s8, 0.65, 4.76, 5.75, 1.55, [
        ("Journal target:", "Submit real-trace results to a Scopus / WoS journal."),
        ("Optional copyright:", "Discuss software copyright eligibility with Dr. S. Shirly."),
        ("Reviews:", "Complete 3 reviews and logbook tracking until Apr 2027.")
    ], font_size=11.5, space_after=6)

    add_textbox(s8, 6.85, 4.38, 5.83, 0.32, "Current Limitations",
                font_size=15.0, font_name=FONT_HEAD, bold=True, color=TEXT_PRI)
    add_bullets(s8, 6.85, 4.76, 5.83, 1.55, [
        ("Synthetic training data:", "Production cluster traces remain for Jan–Feb tests."),
        ("Simulated healing:", "healer.py logs fixes until Docker sandbox integration."),
        ("Sudden faults:", "CPU spikes (0.529 F1) give less lead than leaks (0.787–0.864).")
    ], font_size=11.5, space_after=6)

    add_textbox(s8, 0.65, 6.62, 12.03, 0.30,
                "Thank You  |  Live Demo: https://xai-cloud-platform.onrender.com  |  Rahul TS (URK23CS1135)  |  Guide: Dr. S. Shirly",
                font_size=11.0, font_name=FONT_HEAD, color=STEEL, align=PP_ALIGN.CENTER)
    add_notes(s8, "Wrap up with the Dec-Apr Log Book schedule, honest current scope, and target outcomes.")

    for target in (NAMED_PPTX, ALIAS_PPTX, DEC_PPTX):
        os.makedirs(os.path.dirname(target), exist_ok=True)
        prs.save(target)
        print(f"Saved clean 8-slide PPTX: {target}")


if __name__ == "__main__":
    build_presentation()
