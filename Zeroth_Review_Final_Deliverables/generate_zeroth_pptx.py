"""
Generator for the 8-slide Zeroth Review presentation.
Course: 23CS2999 - Project | Karunya Institute of Technology and Sciences
Produces calm, dark-toned slides with humanized copy and updated Obsidian UI captures.
"""

import os
import shutil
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

# Calm Charcoal Dark-Tone Palette (low glare, readable on projector & laptop)
BG = RGBColor(0x11, 0x14, 0x1A)
SURFACE = RGBColor(0x18, 0x1C, 0x24)
SURFACE_ALT = RGBColor(0x1F, 0x24, 0x2F)
BORDER = RGBColor(0x2D, 0x35, 0x46)
TEXT_PRI = RGBColor(0xEA, 0xEE, 0xF5)
TEXT_SEC = RGBColor(0xA6, 0xB0, 0xC2)
TEXT_MUTED = RGBColor(0x7B, 0x86, 0x9B)
ACCENT = RGBColor(0x6E, 0x9E, 0xF2)
TEAL = RGBColor(0x4E, 0xC2, 0x9C)
AMBER = RGBColor(0xE0, 0xA9, 0x52)
CORAL = RGBColor(0xE2, 0x72, 0x7A)
BANNER_PLATE = RGBColor(0xD8, 0xDD, 0xE6)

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
        pic.line.width = Pt(0.75)
    return pic


def set_slide_bg(slide, color=BG):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill=SURFACE, border=BORDER, border_pt=0.75, rounded=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        try:
            shp.adjustments[0] = 0.03
        except Exception:
            pass
    if fill is not None:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    else:
        shp.fill.background()
    if border is not None:
        shp.line.color.rgb = border
        shp.line.width = Pt(border_pt)
    else:
        shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def add_textbox(slide, x, y, w, h, text="", font_size=11.0, bold=False, italic=False,
                color=TEXT_PRI, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, line_spacing=1.18):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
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


def add_bullets(slide, x, y, w, h, items, font_size=10.5, space_after=6,
                color=TEXT_SEC, lead_color=TEXT_PRI, bullet_prefix="• "):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.18
        if isinstance(item, tuple):
            lead, rest = item
            r0 = p.add_run()
            r0.text = f"{bullet_prefix}{lead} "
            r0.font.name = FONT_FAMILY
            r0.font.size = Pt(font_size)
            r0.font.bold = True
            r0.font.color.rgb = lead_color
            r1 = p.add_run()
            r1.text = rest
            r1.font.name = FONT_FAMILY
            r1.font.size = Pt(font_size)
            r1.font.color.rgb = color
        else:
            r = p.add_run()
            r.text = f"{bullet_prefix}{item}"
            r.font.name = FONT_FAMILY
            r.font.size = Pt(font_size)
            r.font.color.rgb = color
    return tb


def add_header_and_footer(slide, slide_num: int, total_slides: int, title: str, section_tag: str):
    set_slide_bg(slide, BG)
    add_rect(slide, 0.0, 0.0, 13.333, 0.05, fill=ACCENT, border=None)
    add_textbox(slide, 0.55, 0.16, 11.8, 0.24, section_tag,
                font_size=9.5, bold=True, color=ACCENT)
    add_textbox(slide, 0.55, 0.39, 12.2, 0.44, title,
                font_size=21.5, bold=True, color=TEXT_PRI)
    add_rect(slide, 0.55, 0.88, 12.23, 0.015, fill=BORDER, border=None)

    add_rect(slide, 0.55, 7.08, 12.23, 0.015, fill=BORDER, border=None)
    add_textbox(slide, 0.55, 7.13, 8.6, 0.26,
                "Explainable-AI-Powered Self-Healing Cloud Applications  |  23CS2999 Zeroth Review",
                font_size=8.8, color=TEXT_MUTED)
    add_textbox(slide, 9.25, 7.13, 3.53, 0.26,
                f"Rahul TS (URK23CS1135)   |   Slide {slide_num} of {total_slides}",
                font_size=8.8, bold=True, color=TEXT_MUTED, align=PP_ALIGN.RIGHT)


def add_card(slide, x, y, w, h, heading: str = None, fill=SURFACE, accent=ACCENT, heading_size=12.0):
    card = add_rect(slide, x, y, w, h, fill=fill, border=BORDER, border_pt=0.8, rounded=True)
    if heading:
        add_rect(slide, x, y, w, 0.04, fill=accent, border=None)
        add_textbox(slide, x + 0.16, y + 0.10, w - 0.32, 0.30, heading,
                    font_size=heading_size, bold=True, color=TEXT_PRI)
    return card


def _set_cell_borders(cell, hex_col="2D3546", width_emu=8255):
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        old = tcPr.find(f"{{{tcPr.nsmap['a']}}}{tag.split(':')[1]}")
        if old is not None:
            tcPr.remove(old)
        ln = parse_xml(
            f'<{tag} {nsdecls("a")} w="{width_emu}" cap="flat" cmpd="sng" algn="ctr">'
            f'<a:solidFill><a:srgbClr val="{hex_col}"/></a:solidFill>'
            f'</{tag}>'
        )
        tcPr.append(ln)


def style_table(table, col_widths_in, rows_data, header_bg=SURFACE_ALT, font_size=9.3,
                col_aligns=None, center_ticks=False):
    tblPr = table._tbl.tblPr
    for child in list(tblPr):
        if child.tag.endswith("tableStyleId"):
            tblPr.remove(child)
    for ci, w in enumerate(col_widths_in):
        table.columns[ci].width = Inches(w)
    for ri, row in enumerate(rows_data):
        is_hdr = (ri == 0)
        bg = header_bg if is_hdr else (SURFACE if ri % 2 == 1 else SURFACE_ALT)
        for ci, val in enumerate(row):
            cell = table.cell(ri, ci)
            _set_cell_borders(cell)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.04)
            cell.margin_bottom = Inches(0.04)
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            if col_aligns and ci < len(col_aligns):
                p.alignment = col_aligns[ci]
            else:
                p.alignment = PP_ALIGN.CENTER if is_hdr else PP_ALIGN.LEFT
            r = p.add_run()
            r.text = str(val)
            r.font.name = FONT_FAMILY
            r.font.size = Pt(font_size if not is_hdr else font_size + 0.2)
            r.font.bold = is_hdr or (center_ticks and str(val).strip() == "✓")
            if is_hdr:
                r.font.color.rgb = TEXT_PRI
            elif center_ticks and str(val).strip() == "✓":
                r.font.color.rgb = TEAL
                r.font.size = Pt(font_size + 2)
            else:
                r.font.color.rgb = TEXT_SEC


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
    # SLIDE 1: TITLE & TEAM DETAILS
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, BG)
    add_rect(s1, 0.0, 0.0, 13.333, 0.08, fill=ACCENT, border=None)

    # Soft muted stone-gray banner plate (low glare on dark slide)
    add_rect(s1, 1.55, 0.30, 10.23, 1.38, fill=BANNER_PLATE, border=BORDER, border_pt=0.9, rounded=True)
    add_fitted_image(s1, "karunya_banner_soft.png", 1.85, 0.36, 9.63, 1.26)

    add_textbox(s1, 1.0, 1.88, 11.33, 0.32,
                "Division of Computer Science and Engineering",
                font_size=13.5, bold=True, color=ACCENT, align=PP_ALIGN.CENTER)
    add_textbox(s1, 1.0, 2.22, 11.33, 0.30,
                "23CS2999 Project  |  Zeroth Review Presentation (December 2026)",
                font_size=11.0, color=TEXT_SEC, align=PP_ALIGN.CENTER)

    # Main Title Card
    add_rect(s1, 1.05, 2.74, 11.23, 1.72, fill=SURFACE, border=BORDER, border_pt=0.9, rounded=True)
    add_rect(s1, 1.05, 2.74, 0.08, 1.72, fill=ACCENT, border=None)
    add_textbox(s1, 1.35, 2.90, 10.7, 0.86,
                "Explainable-AI-Powered Self-Healing Cloud Applications",
                font_size=27.0, bold=True, color=TEXT_PRI, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_textbox(s1, 1.35, 3.80, 10.7, 0.48,
                "Temporal failure risk prediction, transparent feature reasoning, and closed-loop recovery verification",
                font_size=12.0, color=TEXT_SEC, align=PP_ALIGN.CENTER)

    # Student and Guide Cards
    add_card(s1, 1.05, 4.76, 5.42, 1.52, heading="Submitted By", fill=SURFACE, accent=ACCENT, heading_size=10.5)
    add_textbox(s1, 1.21, 5.18, 5.0, 0.36, "Rahul TS", font_size=16.5, bold=True, color=TEXT_PRI)
    add_textbox(s1, 1.21, 5.56, 5.0, 0.58,
                "Register No.: URK23CS1135\nIV Year B.Tech Computer Science and Engineering",
                font_size=11.0, color=TEXT_SEC)

    add_card(s1, 6.86, 4.76, 5.42, 1.52, heading="Project Guide", fill=SURFACE, accent=TEAL, heading_size=10.5)
    add_textbox(s1, 7.02, 5.18, 5.0, 0.36, "Dr. S. Shirly", font_size=16.5, bold=True, color=TEXT_PRI)
    add_textbox(s1, 7.02, 5.56, 5.0, 0.58,
                "Assistant Professor, Division of CSE\nProject Duration: Dec 2026 – Apr 2027",
                font_size=11.0, color=TEXT_SEC)

    add_textbox(s1, 1.05, 6.56, 11.23, 0.32,
                "Live Demo: https://xai-cloud-platform.onrender.com   |   GitHub: github.com/Rahullts/xai_cloud_dashboard_updated",
                font_size=10.2, color=TEXT_MUTED, align=PP_ALIGN.CENTER)
    add_rect(s1, 0.0, 7.42, 13.333, 0.08, fill=ACCENT, border=None)
    add_notes(s1, "Cover slide for 23CS2999 Zeroth Review. Introduce the project title, Phase II continuation from the odd-semester prototype, and the live HTTPS deployment.")

    # =========================================================================
    # SLIDE 2: PROBLEM STATEMENT & LITERATURE GAPS
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_header_and_footer(s2, 2, TOTAL, "Problem Statement & Literature Review",
                          "Motivation & Related Work")

    # Left Top: Problem Statement
    add_card(s2, 0.55, 1.06, 5.65, 1.48, heading="Problem Statement", fill=SURFACE, accent=ACCENT)
    add_textbox(s2, 0.71, 1.48, 5.33, 0.96,
                "Standard cloud monitors raise alerts only after static thresholds are crossed and provide little insight into why a fault started. Because warnings arrive late and lack clear explanations, teams cannot safely rely on automated healing.",
                font_size=10.6, color=TEXT_SEC, line_spacing=1.22)

    # Left Bottom: Key Problems + Quick Comparison
    add_card(s2, 0.55, 2.70, 5.65, 4.18, heading="Key Gaps in Existing Tools", fill=SURFACE, accent=CORAL)
    add_bullets(s2, 0.71, 3.16, 5.33, 2.15, [
        ("Late threshold alerts:", "Static >85% usage rules react too late on gradual faults (0.086 recall)."),
        ("No trend awareness:", "Single snapshots miss rising slopes and instability before failures."),
        ("Unclear model alerts:", "Black-box predictors do not explain which metric pushed risk upward."),
        ("No post-fix verification:", "Automated restarts rarely confirm whether risk actually dropped.")
    ], font_size=10.2, space_after=6)

    tbl_cmp = s2.shapes.add_table(4, 2, Inches(0.71), Inches(5.36), Inches(5.33), Inches(1.36))
    style_table(tbl_cmp.table, [2.25, 3.08], [
        ["Traditional Threshold Rules", "Our Proposed System"],
        ["Fires only after breach (0 lead)", "Predicts 1–10 steps ahead (~18 steps mean lead)"],
        ["Reads single snapshot values", "45 rolling features (mean, delta, slope, std)"],
        ["Restarts without checking outcome", "3-state verification: RECOVERED / INCONCLUSIVE / NOT"]
    ], font_size=8.6)

    # Right Column: Literature Review Summary
    add_textbox(s2, 6.45, 1.06, 6.33, 0.28, "Literature Survey Summary (20 Verified Papers)",
                font_size=12.0, bold=True, color=TEXT_PRI)
    tbl_lit = s2.shapes.add_table(5, 3, Inches(6.45), Inches(1.40), Inches(6.33), Inches(3.85))
    style_table(tbl_lit.table, [1.55, 2.48, 2.30], [
        ["Topic & Papers", "Key Contribution", "Remaining Gap"],
        ["Cloud AIOps Surveys\nAceto 2013, Lin 2019,\nNotaro 2021, Bogatinovski 2023",
         "Mapped monitoring, root-cause diagnosis, and auto-remediation workflows.",
         "Surveys rarely offer a lightweight open-source prototype uniting all stages."],
        ["Time-Series Anomaly\nDeepLog 2017, Donut 2018,\nOmniAnomaly 2019, InterFusion 2021",
         "Applied RNNs and VAEs to logs and metrics (0.89–0.98 F1).",
         "Heavy black-box models lack quick per-feature explanations and fixes."],
        ["Explainable AI\nLIME 2016, SHAP 2017,\nLi et al. 2023",
         "Used local surrogates and Shapley values to explain alerts.",
         "Sampling approximations add latency when linear weights give exact scores."],
        ["RCA & Auto-Healing\nCauseInfer 2014, CloudRanger 2018,\nSamir 2019, Jiang 2020",
         "Built causal graphs and fuzzy self-healing rules in clusters.",
         "Need dense tracing instrumentation and often skip post-fix risk checks."]
    ], font_size=8.9)

    add_card(s2, 6.45, 5.42, 6.33, 1.46, heading="How Our Design Bridges the Gap", fill=SURFACE_ALT, accent=TEAL)
    add_bullets(s2, 6.61, 5.84, 6.01, 0.96, [
        ("Single pipeline:", "Connects early forecasting, exact feature attribution, and verification cleanly."),
        ("Honest status tiers:", "Uses an explicit INCONCLUSIVE state instead of falsely reporting recovery.")
    ], font_size=9.8, space_after=5)
    add_notes(s2, "Explain why static >85% thresholds fail (0.086 recall) and summarize the 20 papers reviewed into four concise themes.")

    # =========================================================================
    # SLIDE 3: OBJECTIVES & PROPOSED ARCHITECTURE
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_header_and_footer(s3, 3, TOTAL, "Project Objectives & System Workflow",
                          "Objectives & 10-Stage Methodology")

    # Top Row: Baseline vs Even-Sem Goals
    add_card(s3, 0.55, 1.04, 5.98, 2.08, heading="Completed Baseline Goals", fill=SURFACE, accent=TEAL, heading_size=11.5)
    add_bullets(s3, 0.71, 1.46, 5.66, 1.56, [
        ("End-to-end loop:", "Connected telemetry, prediction, XAI, healing, and verification in Flask."),
        ("Early warning:", "Built 45 rolling features on a 10-step window targeting [t+1, t+10]."),
        ("Exact explanations:", "Computed feature contributions directly using standardized LR weights."),
        ("3-state checks:", "Verified outcomes into RECOVERED, INCONCLUSIVE, or NOT_RECOVERED.")
    ], font_size=9.6, space_after=4)

    add_card(s3, 6.80, 1.04, 5.98, 2.08, heading="Planned Goals (Dec 2026 – Apr 2027)", fill=SURFACE, accent=ACCENT, heading_size=11.5)
    add_bullets(s3, 6.96, 1.46, 5.66, 1.56, [
        ("Real cloud traces:", "Test generalization on public cluster datasets (Alibaba, Google, or Azure)."),
        ("Sequence baselines:", "Benchmark LSTM and Transformer models alongside LR, RF, and GB."),
        ("Safe container fixes:", "Move from simulated log actions to Docker recovery with auto-rollback."),
        ("Journal manuscript:", "Expand experiments for Web of Science / Scopus journal submission.")
    ], font_size=9.6, space_after=4)

    # Middle: 10-Stage Native Dark Diagram (2 clean rows of 5 stages)
    row1 = [
        ("Step 1", "Telemetry", "CPU, Mem, Disk,\nNet Sent / Recv"),
        ("Step 2", "Snapshot Filter", "Isolation Forest\n(n_est = 100)"),
        ("Step 3", "10-Step Buffer", "Sliding FIFO window\nWarmup steps 1–9"),
        ("Step 4", "45 Features", "Current, mean, delta,\nslope, std (W=5,10)"),
        ("Step 5", "Risk Model", "Balanced LR (C=1.0)\nTarget: [t+1, t+10]")
    ]
    row2 = [
        ("Step 6", "Linear XAI", "Contribution score\nc_i = z_i * w_i"),
        ("Step 7", "Root Cause", "Positive domain share\nCPU/Mem/Disk/Net"),
        ("Step 8", "Decision Policy", "LOW <0.30, MED,\nHIGH >=0.60, CRIT >=0.85"),
        ("Step 9", "Simulated Fix", "Targeted action logged\nin recovery_log.txt"),
        ("Step 10", "Verification", "Re-score sequence ->\nRECOV / INCONC / NOT")
    ]

    def draw_flow(items, y_top, accent_col):
        bw, bh, gap, x0 = 2.16, 1.24, 0.358, 0.55
        for i, (st, ttl, dsc) in enumerate(items):
            bx = x0 + i * (bw + gap)
            add_rect(s3, bx, y_top, bw, bh, fill=SURFACE, border=BORDER, border_pt=0.9, rounded=True)
            add_rect(s3, bx, y_top, bw, 0.25, fill=accent_col, border=None)
            add_textbox(s3, bx + 0.06, y_top + 0.01, bw - 0.12, 0.22,
                        st, font_size=8.6, bold=True, color=BG, align=PP_ALIGN.CENTER)
            add_textbox(s3, bx + 0.08, y_top + 0.29, bw - 0.16, 0.28,
                        ttl, font_size=10.5, bold=True, color=TEXT_PRI, align=PP_ALIGN.CENTER)
            add_textbox(s3, bx + 0.08, y_top + 0.60, bw - 0.16, 0.58,
                        dsc, font_size=8.8, color=TEXT_SEC, align=PP_ALIGN.CENTER)
            if i < len(items) - 1:
                arr = s3.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW,
                                          Inches(bx + bw + 0.07), Inches(y_top + 0.52),
                                          Inches(0.22), Inches(0.20))
                arr.fill.solid()
                arr.fill.fore_color.rgb = ACCENT
                arr.line.fill.background()

    draw_flow(row1, 3.30, ACCENT)
    # Turn connector Step 5 -> Step 6
    add_rect(s3, 11.70, 4.54, 0.025, 0.13, fill=ACCENT, border=None)
    add_rect(s3, 1.62, 4.66, 10.105, 0.025, fill=ACCENT, border=None)
    darr = s3.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(1.52), Inches(4.68), Inches(0.22), Inches(0.18))
    darr.fill.solid()
    darr.fill.fore_color.rgb = TEAL
    darr.line.fill.background()
    draw_flow(row2, 4.88, TEAL)

    # Bottom 3 short technical highlights
    notes_row = [
        ("Leak-Free Horizon [t+1, t+10]", "Labels inspect strictly future steps so current metric spikes never leak into training targets.", ACCENT),
        ("Exact Contribution: c_i = z_i * w_i", "Direct dot product with zero sampling noise; normalizes positive domain shares for failure category.", TEAL),
        ("Safe Decision & Verification", "Actions trigger only at CRITICAL (>=0.85) or 3 consecutive HIGH (>=0.60) steps, then re-verify.", AMBER)
    ]
    cw = 3.92
    for i, (nt, nb, col) in enumerate(notes_row):
        nx = 0.55 + i * (cw + 0.235)
        add_rect(s3, nx, 6.26, cw, 0.72, fill=SURFACE_ALT, border=BORDER, border_pt=0.7, rounded=True)
        add_rect(s3, nx, 6.26, 0.06, 0.72, fill=col, border=None)
        add_textbox(s3, nx + 0.14, 6.30, cw - 0.22, 0.24, nt, font_size=9.5, bold=True, color=col)
        add_textbox(s3, nx + 0.14, 6.53, cw - 0.22, 0.42, nb, font_size=8.6, color=TEXT_SEC, line_spacing=1.12)
    add_notes(s3, "Walk through Steps 1-5 (sensing to prediction) and Steps 6-10 (explanation to verification), plus the upcoming Semester goals.")

    # =========================================================================
    # SLIDE 4: IMPLEMENTATION TOOLS & LIVE DEPLOYMENT
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_header_and_footer(s4, 4, TOTAL, "Tools, Modules & Deployed Setup",
                          "Technology Stack")

    tbl_tools = s4.shapes.add_table(7, 3, Inches(0.55), Inches(1.08), Inches(7.72), Inches(5.78))
    style_table(tbl_tools.table, [1.80, 2.55, 3.37], [
        ["System Layer", "Tools Used", "Project Modules"],
        ["Data & Runtime", "Python 3.11, NumPy, psutil",
         "temporal_dataset.py (180 sequences), temporal_features.py (45 features), monitor.py"],
        ["Machine Learning", "Scikit-learn (IsolationForest, LR, RF, GB, StandardScaler)",
         "detector.py (snapshot anomalies), model_artifact_seed42.json, predictive_evaluation.py"],
        ["Explainability & Policy", "Linear feature weights & domain scoring rules",
         "xai_explainer.py (c_i = z_i * w_i), root_cause.py, decision_engine.py"],
        ["Backend API", "Flask, Gunicorn (wsgi.py), JSON",
         "api.py (/api/simulate/start, /api/scan, /healthz), healer.py (recovery_log.txt)"],
        ["Frontend Dashboard", "HTML, CSS, SVG charts, JavaScript",
         "dashboard.py (Obsidian dark dashboard, progressive simulation playback)"],
        ["Testing & Cloud Hosting", "Unittest, Git/GitHub, Render PaaS",
         "tests/test_pipeline.py, tests/test_stability_audit.py, render.yaml & Procfile"]
    ], font_size=9.3)

    add_card(s4, 8.52, 1.08, 4.26, 3.02, heading="Live Cloud Setup", fill=SURFACE, accent=ACCENT)
    add_bullets(s4, 8.68, 1.56, 3.94, 2.40, [
        ("Public URL:", "https://xai-cloud-platform.onrender.com (Gunicorn worker, /healthz ready)."),
        ("Fast startup:", "Cached Seed-42 LR weights load in ~2 ms with zero cold-start retraining."),
        ("Interactive scenarios:", "6 simulation scenarios in the sidebar with isolated per-tab state."),
        ("Source code:", "github.com/Rahullts/xai_cloud_dashboard_updated")
    ], font_size=9.8, space_after=8)

    add_card(s4, 8.52, 4.28, 4.26, 2.58, heading="Current Scope & Upcoming Tools", fill=SURFACE_ALT, accent=AMBER)
    add_bullets(s4, 8.68, 4.76, 3.94, 1.98, [
        ("Simulation boundary:", "healer.py logs mitigation actions cleanly without touching real cloud hosts."),
        ("Next-phase tools:", "PyTorch LSTM/Transformer baselines, drift checks, and Docker sandbox recovery.")
    ], font_size=9.8, space_after=10)
    add_notes(s4, "Note accurate counts: 6 interactive simulation scenarios in the sidebar and 8 synthetic scenario profiles in the offline dataset.")

    # =========================================================================
    # SLIDE 5: NEW UI SHOWCASE PART 1 (OVERVIEW + TEMPORAL)
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_header_and_footer(s5, 5, TOTAL, "Live Prototype: Overview & Temporal Monitoring",
                          "Implemented Dashboard UI  •  https://xai-cloud-platform.onrender.com")

    shots_p1 = [
        ("1. System Overview & Live Telemetry",
         "dash_overview_panel.png",
         "Updated Obsidian black UI showing CPU Spike scenario, LOW Risk (0.2997), RECOVERED verdict, pipeline state, and 5 live metric cards.",
         ACCENT),
        ("2. 10-Step Trajectory & Failure Intelligence",
         "dash_temporal_prediction.png",
         "Clean 10-step sliding-window chart alongside live Logistic Regression probability score, Seed-42 setup, and 45 temporal features.",
         TEAL)
    ]
    sw, sh = 5.98, 5.76
    for i, (st, fn, cap, col) in enumerate(shots_p1):
        bx = 0.55 + i * (sw + 0.27)
        add_card(s5, bx, 1.06, sw, sh, heading=st, fill=SURFACE, accent=col, heading_size=11.5)
        add_fitted_image(s5, fn, bx + 0.14, 1.54, sw - 0.28, 4.55, center_v=True, border_color=BORDER)
        add_textbox(s5, bx + 0.16, 6.20, sw - 0.32, 0.54, cap, font_size=9.4, color=TEXT_SEC, line_spacing=1.18)

    add_notes(s5, "Screenshots captured live from the redesigned Obsidian black dashboard at https://xai-cloud-platform.onrender.com.")

    # =========================================================================
    # SLIDE 6: NEW UI SHOWCASE PART 2 (XAI + VERIFICATION)
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_header_and_footer(s6, 6, TOTAL, "Live Prototype: XAI Reasoning & Recovery Verification",
                          "Implemented Dashboard UI  •  https://xai-cloud-platform.onrender.com")

    shots_p2 = [
        ("3. Deterministic XAI & Failure Category",
         "dash_xai_rootcause.png",
         "Top 5 linear feature weights during Memory Leak (Memory 10-step avg +1.5015, trend +0.6479) and normalized resource evidence bars.",
         ACCENT),
        ("4. Post-Recovery Verification & Audit Log",
         "dash_verify_panel.png",
         "Re-evaluation of CPU Spike confirming risk dropped from CRITICAL (0.9035) to LOW (0.1026), logged in the event timeline.",
         TEAL)
    ]
    for i, (st, fn, cap, col) in enumerate(shots_p2):
        bx = 0.55 + i * (sw + 0.27)
        add_card(s6, bx, 1.06, sw, sh, heading=st, fill=SURFACE, accent=col, heading_size=11.5)
        add_fitted_image(s6, fn, bx + 0.14, 1.54, sw - 0.28, 4.55, center_v=True, border_color=BORDER)
        add_textbox(s6, bx + 0.16, 6.20, sw - 0.32, 0.54, cap, font_size=9.4, color=TEXT_SEC, line_spacing=1.18)

    add_notes(s6, "Show XAI transparency (#1-#5 features and domain shares) plus the closed-loop verification before/after comparison.")

    # =========================================================================
    # SLIDE 7: BENCHMARK RESULTS & WORK COMPLETED
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_header_and_footer(s7, 7, TOTAL, "Evaluation Results & Work Completed",
                          "Quantitative Benchmarks & Progress")

    add_textbox(s7, 0.55, 1.02, 7.10, 0.26,
                "5-Seed Temporal Prediction (10-Step Ahead Horizon, 1,230 Test Rows / Seed)",
                font_size=11.0, bold=True, color=TEXT_PRI)
    tbl_res = s7.shapes.add_table(6, 5, Inches(0.55), Inches(1.32), Inches(7.10), Inches(2.38))
    style_table(tbl_res.table, [2.06, 1.25, 1.25, 1.30, 1.24], [
        ["Model", "Precision", "Recall", "F1-Score", "ROC-AUC"],
        ["Majority Baseline", "0.380 ± 0.193", "0.800 ± 0.400", "0.514 ± 0.259", "—"],
        ["Threshold (>85%)", "0.997 ± 0.006", "0.086 ± 0.031", "0.156 ± 0.054", "—"],
        ["Logistic Reg. (Used)", "0.730 ± 0.049", "0.661 ± 0.050", "0.692 ± 0.036", "0.813 ± 0.021"],
        ["Random Forest", "0.805 ± 0.047", "0.620 ± 0.057", "0.696 ± 0.021", "0.819 ± 0.005"],
        ["Gradient Boosting", "0.747 ± 0.137", "0.701 ± 0.127", "0.699 ± 0.030", "0.826 ± 0.013"]
    ], font_size=9.1, col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER])

    add_card(s7, 0.55, 3.86, 3.45, 3.04, heading="Key Benchmark Metrics", fill=SURFACE, accent=ACCENT, heading_size=11.0)
    add_bullets(s7, 0.70, 4.30, 3.15, 2.50, [
        ("Dataset:", "180 isolated trajectories (7,380 supervised rows) across 8 profiles."),
        ("Warning lead:", "18.06 steps mean lead time ahead of failures."),
        ("Top scenarios:", "Disk F1 = 0.864, Memory F1 = 0.787, Combined = 0.786."),
        ("Snapshot model:", "Isolation Forest achieved F1 = 0.760 (0.826 recall).")
    ], font_size=9.3, space_after=6)

    add_card(s7, 4.18, 3.86, 3.47, 3.04, heading="Deliverables Finished", fill=SURFACE_ALT, accent=TEAL, heading_size=11.0)
    add_bullets(s7, 4.33, 4.30, 3.17, 2.50, [
        ("Live service:", "Render HTTPS app passing all 6 interactive scenarios & unit tests."),
        ("Verification checks:", "Network degradation honestly flagged INCONCLUSIVE (0.44 MED)."),
        ("IEEE paper:", "Submitted to IEEE 11th ICRICE (Under Review in Oct 2026 record)."),
        ("Documentation:", "7 lab exercises and full project baseline reports completed.")
    ], font_size=9.3, space_after=6)

    # Right: Dark-slate charts matching card background (#181C24)
    add_card(s7, 7.85, 1.04, 4.93, 2.88, heading="5-Seed Model Comparison", fill=SURFACE, accent=ACCENT, heading_size=10.5)
    add_fitted_image(s7, "fig4_model_comparison_dark.png", 7.95, 1.44, 4.73, 2.40)

    add_card(s7, 7.85, 4.06, 4.93, 2.84, heading="Sample XAI Attribution Breakdown", fill=SURFACE, accent=TEAL, heading_size=10.5)
    add_fitted_image(s7, "fig6_xai_contributions_dark.png", 7.95, 4.46, 4.73, 2.36)
    add_notes(s7, "Explain why Logistic Regression (0.692 F1, 0.813 ROC-AUC) was chosen: essentially tied with RF/GB while providing exact feature attributions.")

    # =========================================================================
    # SLIDE 8: ACTION PLAN, LIMITATIONS & EXPECTED OUTCOMES
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_header_and_footer(s8, 8, TOTAL, "Action Plan (Dec 2026 – Apr 2027) & Conclusion",
                          "Schedule, Limitations & Target Outcomes")

    tbl_plan = s8.shapes.add_table(9, 7, Inches(0.55), Inches(1.04), Inches(12.23), Inches(3.38))
    style_table(
        tbl_plan.table,
        [0.72, 6.76, 0.95, 0.95, 0.95, 0.95, 0.95],
        [
            ["Sl. No", "Planned Work (Log Book Schedule)", "Dec 2026", "Jan 2027", "Feb 2027", "Mar 2027", "Apr 2027"],
            ["1", "Zeroth Review, problem refinement, and prototype baseline freeze", "✓", "", "", "", ""],
            ["2", "Real cloud trace dataset acquisition and preprocessing (Alibaba/Google/Azure)", "✓", "✓", "", "", ""],
            ["3", "Temporal model comparison (LR/RF/GB vs. LSTM/Transformer) and XAI checks", "", "✓", "✓", "", ""],
            ["4", "First Review and Project Report Draft I (20–25 pages)", "", "✓", "✓", "", ""],
            ["5", "Docker/container sandbox remediation testbed with safe rollback", "", "", "✓", "✓", ""],
            ["6", "Multi-fault stress testing and Second Review (30–40 pages report)", "", "", "✓", "✓", ""],
            ["7", "Scopus / Web of Science journal manuscript expansion and submission", "", "", "", "✓", "✓"],
            ["8", "Outcome proof attachment, Third Review, Final Report, and Viva-Voce", "", "", "", "", "✓"]
        ],
        font_size=9.0,
        col_aligns=[PP_ALIGN.CENTER, PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER],
        center_ticks=True
    )

    add_card(s8, 0.55, 4.58, 5.95, 1.82, heading="Expected Outcomes & Reviews", fill=SURFACE, accent=TEAL, heading_size=11.0)
    add_bullets(s8, 0.71, 5.00, 5.63, 1.32, [
        ("Journal target:", "Submit extended real-trace results to a Scopus / WoS-indexed journal."),
        ("Optional copyright:", "Discuss software copyright eligibility with Dr. S. Shirly once recovery stabilizes."),
        ("Review tracking:", "Complete 3 intermittent reviews and maintain logbook through 20.04.2027.")
    ], font_size=9.5, space_after=5)

    add_card(s8, 6.83, 4.58, 5.95, 1.82, heading="Current Prototype Limitations", fill=SURFACE, accent=CORAL, heading_size=11.0)
    add_bullets(s8, 6.99, 5.00, 5.63, 1.32, [
        ("Synthetic training data:", "Production cluster noise remains to be tested in Jan–Feb 2027."),
        ("Simulated fixes:", "healer.py logs mitigation strings until container sandbox integration."),
        ("Abrupt spikes:", "Sudden CPU jumps (0.529 F1) give less lead time than gradual leaks (0.787–0.864).")
    ], font_size=9.5, space_after=5)

    # Bottom Closing Bar
    add_rect(s8, 0.55, 6.50, 12.23, 0.46, fill=SURFACE_ALT, border=BORDER, border_pt=0.8, rounded=True)
    add_textbox(s8, 0.75, 6.56, 11.83, 0.34,
                "Thank You   |   Live Demo: https://xai-cloud-platform.onrender.com   |   Rahul TS (URK23CS1135)   |   Guide: Dr. S. Shirly",
                font_size=10.2, bold=True, color=ACCENT, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_notes(s8, "Wrap up with clear Dec–Apr milestones matching Page 3 of the Log Book, transparent prototype limits, and live demo invitation.")

    for target in (NAMED_PPTX, ALIAS_PPTX, DEC_PPTX):
        os.makedirs(os.path.dirname(target), exist_ok=True)
        prs.save(target)
        print(f"Saved 8-slide PPTX: {target}")


if __name__ == "__main__":
    build_presentation()
