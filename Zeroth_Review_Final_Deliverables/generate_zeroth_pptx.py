"""
Programmatic generator for Zeroth_Review_Final.pptx
Course: 23CS2999 - Project | Karunya Institute of Technology and Sciences
Produces an 11-slide, white-background academic presentation satisfying all
9 requirements of Official Circular KITS/CSE/CIR/2026/213.
"""

import os
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
OUT_PPTX = os.path.join(BASE_DIR, "Zeroth_Review_Final.pptx")

# Authentic Academic Palette (Clean White Canvas)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BG_SUBTLE = RGBColor(0xF8, 0xFA, 0xFC)
BG_TINT = RGBColor(0xEF, 0xF6, 0xFF)
NAVY = RGBColor(0x1B, 0x36, 0x5D)      # Karunya Deep Navy
BLUE = RGBColor(0x1D, 0x4E, 0xD8)      # Academic Blue Accent
TEAL = RGBColor(0x0F, 0x76, 0x6E)
GOLD = RGBColor(0xB4, 0x53, 0x09)
CRIMSON = RGBColor(0xB9, 0x1C, 0x1C)
GREEN = RGBColor(0x15, 0x80, 0x3D)
INK = RGBColor(0x1E, 0x29, 0x3B)       # Primary body text
MUTED = RGBColor(0x47, 0x55, 0x69)     # Captions/subtitles
BORDER = RGBColor(0xCB, 0xD5, 0xE1)    # Hairline grey border
ROW_ALT = RGBColor(0xF1, 0xF5, 0xF9)

FONT_FAMILY = "Calibri"
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


def img_path(name: str) -> str:
    p = os.path.join(ASSETS_DIR, name)
    if not os.path.exists(p):
        raise FileNotFoundError(f"Missing asset: {p}")
    return p


def add_fitted_image(slide, fname: str, box_x: float, box_y: float, box_w: float, box_h: float, center_v: bool = True, border_color=None):
    """Places an image cleanly inside (box_x, box_y, box_w, box_h) inches preserving exact aspect ratio."""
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


def set_slide_bg(slide, color=WHITE):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill=WHITE, border=BORDER, border_pt=0.75, rounded=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        try:
            shp.adjustments[0] = 0.04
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


def add_textbox(slide, x, y, w, h, text="", font_size=11.5, bold=False, italic=False,
                color=INK, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, line_spacing=1.15):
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


def add_bullets(slide, x, y, w, h, items, font_size=11.0, space_after=5, color=INK, bullet_prefix="• "):
    """items: list of str OR tuple(bold_lead, body_text)."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.15
        if isinstance(item, tuple):
            lead, rest = item
            r0 = p.add_run()
            r0.text = f"{bullet_prefix}{lead} "
            r0.font.name = FONT_FAMILY
            r0.font.size = Pt(font_size)
            r0.font.bold = True
            r0.font.color.rgb = NAVY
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
    set_slide_bg(slide, WHITE)
    # Top slim accent line
    top_bar = add_rect(slide, 0.0, 0.0, 13.333, 0.06, fill=NAVY, border=None)
    # Section eyebrow + Title
    add_textbox(slide, 0.55, 0.16, 10.5, 0.24, section_tag.upper(),
                font_size=9.5, bold=True, color=BLUE)
    add_textbox(slide, 0.55, 0.38, 11.4, 0.44, title,
                font_size=22.0, bold=True, color=NAVY)
    # Authentic Karunya Emblem top-right
    add_fitted_image(slide, "karunya_crest.png", 12.18, 0.14, 0.62, 0.66)
    # Subtle rule below header
    add_rect(slide, 0.55, 0.88, 12.23, 0.02, fill=BORDER, border=None)
    # Bottom rule & academic footer
    add_rect(slide, 0.55, 7.08, 12.23, 0.015, fill=BORDER, border=None)
    add_textbox(slide, 0.55, 7.13, 8.5, 0.25,
                "Explainable-AI-Powered Self-Healing Cloud Applications  |  23CS2999 – Zeroth Review (Dec 2026)",
                font_size=8.8, color=MUTED)
    add_textbox(slide, 9.2, 7.13, 3.58, 0.25,
                f"Rahul TS (URK23CS1135)   |   Slide {slide_num} of {total_slides}",
                font_size=8.8, bold=True, color=MUTED, align=PP_ALIGN.RIGHT)


def add_card_header(slide, x, y, w, h, heading: str, fill=BG_SUBTLE, header_accent=NAVY):
    card = add_rect(slide, x, y, w, h, fill=fill, border=BORDER, border_pt=0.8)
    # Clean thin left or top accent strip (subtle academic look)
    add_rect(slide, x, y, w, 0.045, fill=header_accent, border=None)
    add_textbox(slide, x + 0.14, y + 0.10, w - 0.28, 0.30, heading,
                font_size=12.5, bold=True, color=header_accent)
    return card


def style_table(table, col_widths_in, rows_data, header_bg=NAVY, font_size=9.5,
                col_aligns=None, center_ticks=False):
    for ci, w in enumerate(col_widths_in):
        table.columns[ci].width = Inches(w)
    for ri, row in enumerate(rows_data):
        is_hdr = (ri == 0)
        bg = header_bg if is_hdr else (WHITE if ri % 2 == 1 else ROW_ALT)
        for ci, val in enumerate(row):
            cell = table.cell(ri, ci)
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
            r.font.size = Pt(font_size if not is_hdr else font_size + 0.3)
            r.font.bold = is_hdr or (center_ticks and str(val).strip() == "✓")
            if is_hdr:
                r.font.color.rgb = WHITE
            elif center_ticks and str(val).strip() == "✓":
                r.font.color.rgb = GREEN
                r.font.size = Pt(font_size + 2)
            else:
                r.font.color.rgb = INK


def add_notes(slide, text: str):
    notes = slide.notes_slide
    notes.notes_text_frame.text = text


def build_presentation():
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank_layout = prs.slide_layouts[6]
    TOTAL = 11

    # =========================================================================
    # SLIDE 1: TITLE OF PROJECT WORK (Circular Req #1)
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s1, WHITE)
    add_rect(s1, 0.0, 0.0, 13.333, 0.12, fill=NAVY, border=None)
    # Authentic Karunya institutional banner centered cleanly at top
    add_fitted_image(s1, "karunya_banner_naac_app.png", 1.85, 0.30, 9.63, 1.32)
    add_rect(s1, 1.10, 1.72, 11.13, 0.025, fill=NAVY, border=None)

    add_textbox(s1, 1.0, 1.84, 11.33, 0.34,
                "DIVISION OF COMPUTER SCIENCE AND ENGINEERING",
                font_size=14.0, bold=True, color=BLUE, align=PP_ALIGN.CENTER)

    add_textbox(s1, 1.2, 2.25, 10.93, 0.34,
                "23CS2999 – PROJECT  |  ZEROTH REVIEW PRESENTATION (08–10 DECEMBER 2026)",
                font_size=12.0, bold=True, color=MUTED, align=PP_ALIGN.CENTER)

    # Center Title Panel
    add_rect(s1, 1.05, 2.78, 11.23, 1.75, fill=BG_SUBTLE, border=BORDER, border_pt=1.0)
    add_rect(s1, 1.05, 2.78, 0.10, 1.75, fill=NAVY, border=None)
    add_textbox(s1, 1.35, 2.95, 10.7, 0.92,
                "Explainable-AI-Powered Self-Healing Cloud Applications",
                font_size=28.0, bold=True, color=NAVY, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_textbox(s1, 1.35, 3.88, 10.7, 0.50,
                "Even-Semester Enhancement of Odd-Semester Prototype (19CS2009): Explainable AI-Driven Autonomous Self-Healing Cloud Management Platform",
                font_size=11.2, italic=True, color=MUTED, align=PP_ALIGN.CENTER)

    # Student and Guide Cards
    add_rect(s1, 1.05, 4.82, 5.42, 1.48, fill=WHITE, border=BORDER, border_pt=0.9)
    add_rect(s1, 1.05, 4.82, 5.42, 0.05, fill=NAVY, border=None)
    add_textbox(s1, 1.25, 4.95, 5.0, 0.28, "SUBMITTED BY", font_size=9.5, bold=True, color=BLUE)
    add_textbox(s1, 1.25, 5.26, 5.0, 0.36, "Rahul TS", font_size=16.5, bold=True, color=NAVY)
    add_textbox(s1, 1.25, 5.62, 5.0, 0.56,
                "Register No.: URK23CS1135\nIV Year B.Tech Computer Science and Engineering",
                font_size=11.0, color=INK)

    add_rect(s1, 6.86, 4.82, 5.42, 1.48, fill=WHITE, border=BORDER, border_pt=0.9)
    add_rect(s1, 6.86, 4.82, 5.42, 0.05, fill=NAVY, border=None)
    add_textbox(s1, 7.06, 4.95, 5.0, 0.28, "UNDER THE GUIDANCE OF", font_size=9.5, bold=True, color=BLUE)
    add_textbox(s1, 7.06, 5.26, 5.0, 0.36, "Dr. S. Shirly", font_size=16.5, bold=True, color=NAVY)
    add_textbox(s1, 7.06, 5.62, 5.0, 0.56,
                "Assistant Professor, Division of Computer Science and Engineering\nProject Duration: 03.12.2026 to 20.04.2027",
                font_size=11.0, color=INK)

    add_textbox(s1, 1.05, 6.58, 11.23, 0.35,
                "Live Deployed Prototype: https://xai-cloud-platform.onrender.com   |   Repository: github.com/Rahullts/xai_cloud_dashboard_updated",
                font_size=10.2, color=MUTED, align=PP_ALIGN.CENTER)
    add_rect(s1, 0.0, 7.38, 13.333, 0.12, fill=NAVY, border=None)
    add_notes(s1, "Title slide per Circular KITS/CSE/CIR/2026/213 Requirement 1. State continuity from Odd-Sem 19CS2009 prototype to Even-Sem 23CS2999 full-semester enhancement.")

    # =========================================================================
    # SLIDE 2: PROBLEM STATEMENT(S) (Circular Req #2)
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    add_header_and_footer(s2, 2, TOTAL, "Problem Statement(s)", "Requirement 2  •  Motivation & Operational Challenges")

    # Left Column: Core Problem Statement Box + 4 Pain Points
    add_rect(s2, 0.55, 1.08, 6.15, 1.55, fill=BG_TINT, border=BLUE, border_pt=1.0)
    add_textbox(s2, 0.72, 1.16, 5.8, 0.28, "Core Problem Statement", font_size=12.5, bold=True, color=NAVY)
    add_textbox(s2, 0.72, 1.46, 5.8, 1.05,
                "Conventional cloud monitoring detects failures reactively after static thresholds are breached and emits opaque alerts without interpretable reasoning—delaying root cause triage and preventing trustworthy autonomous self-healing.",
                font_size=11.5, color=INK, line_spacing=1.2)

    add_card_header(s2, 0.55, 2.80, 6.15, 4.05, "Four Key Gaps Addressed", fill=WHITE, header_accent=NAVY)
    add_bullets(s2, 0.72, 3.30, 5.8, 3.45, [
        ("1. Late Threshold Detection:", "Static rules (>85% utilization) fire only after SLO violations or outage onset, yielding low recall (0.086) on gradual drift."),
        ("2. Single-Snapshot Blindness:", "Instantaneous checks ignore multi-step slopes and variance that precede memory leaks, disk fill, and network saturation."),
        ("3. Black-Box ML Opacity:", "Complex models omit transparent per-feature evidence, leaving operators hesitant to approve automated recovery actions."),
        ("4. Unverified Remediation Loops:", "Blind rule-based restarts rarely verify post-action risk drops cleanly, risking masked partial degradation.")
    ], font_size=11.0, space_after=10)

    # Right Column: Comparative Table + Research Question
    add_textbox(s2, 6.95, 1.08, 5.8, 0.30, "Conventional Monitoring vs. Proposed Platform", font_size=13.0, bold=True, color=NAVY)
    tbl_shape = s2.shapes.add_table(5, 3, Inches(6.95), Inches(1.44), Inches(5.83), Inches(3.70))
    style_table(tbl_shape.table, [1.35, 2.24, 2.24], [
        ["Aspect", "Traditional Threshold Rules", "Proposed XAI Self-Healing"],
        ["Detection Timing", "Reactive after limit breach (zero lead time)", "10-step ahead prediction (~18 steps mean lead)"],
        ["Feature Context", "Isolated instantaneous metric reading", "45 rolling temporal features (mean, delta, slope, std)"],
        ["Explainability", "Static alarm label only; manual triage", "Exact coefficient attribution (c_i = z_i * w_i) & root-cause evidence"],
        ["Post-Action Audit", "Manual log inspection after restart", "3-state model verification (RECOVERED / INCONCLUSIVE / NOT_RECOVERED)"]
    ], font_size=10.0)

    add_rect(s2, 6.95, 5.34, 5.83, 1.51, fill=BG_SUBTLE, border=BORDER, border_pt=0.8)
    add_rect(s2, 6.95, 5.34, 0.08, 1.51, fill=GOLD, border=None)
    add_textbox(s2, 7.15, 5.42, 5.5, 0.28, "Research Focus for Even-Semester Enhancement (23CS2999)",
                font_size=11.5, bold=True, color=GOLD)
    add_bullets(s2, 7.15, 5.74, 5.5, 1.05, [
        ("External Trace Generalization:", "Extend validation beyond synthetic profiles to real cloud cluster traces."),
        ("Safe Execution Sandbox:", "Move from logged simulation strings to container recovery with rollback.")
    ], font_size=10.5, space_after=6)
    add_notes(s2, "Highlight the exact 0.086 recall weakness of static >85% thresholds on temporal early warning and why operators need transparent c_i = z_i * w_i attributions before trusting automated recovery.")

    # =========================================================================
    # SLIDE 3: LITERATURE REVIEW (Circular Req #3)
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    add_header_and_footer(s3, 3, TOTAL, "Literature Review & Identified Research Gaps",
                          "Requirement 3  •  Existing Survey Summary (20 Verified References)")

    tbl_lit = s3.shapes.add_table(5, 4, Inches(0.55), Inches(1.06), Inches(12.23), Inches(4.45))
    style_table(tbl_lit.table, [2.15, 3.35, 3.85, 2.88], [
        ["Research Theme", "Key Representative Studies", "Core Methods & Contributions", "Observed Limitations / Gaps"],
        ["Cloud Monitoring & AIOps Surveys",
         "Aceto et al. (2013); Lin et al. (ICSE 2019); Notaro et al. (ACM TIST 2021); Bogatinovski et al. (IEEE TCC 2023)",
         "Taxonomized multi-layer KPI collection, incident lifecycle, anomaly detection, RCA, and automated remediation.",
         "High-level taxonomies lack unified, end-to-end lightweight open-source prototypes combining prediction + XAI + verification."],
        ["Log & Multivariate Time-Series Anomaly",
         "He et al. (ISSRE 2016); Du et al. DeepLog (CCS 2017); Xu et al. Donut (WWW 2018); Su et al. OmniAnomaly (KDD 2019); Li et al. InterFusion (KDD 2021)",
         "LSTM log templates, seasonal VAEs, and stochastic RNNs achieving 0.89–0.98 F1 on HDFS/BGL/SMD traces.",
         "High training overhead and black-box latent spaces; limited operator explainability or closed-loop recovery triggers."],
        ["Explainable AI (XAI) for Operations",
         "Ribeiro et al. LIME (KDD 2016); Lundberg & Lee SHAP (NeurIPS 2017); Li et al. XAI Anomaly Survey (2023)",
         "Perturbation-based local surrogates and Shapley value feature attribution for classifier trust.",
         "Sampling approximations introduce attribution variance and runtime cost; unnecessary when interpretable linear weights suffice."],
        ["Root Cause & Automated Healing",
         "Chen et al. CauseInfer (INFOCOM 2014); Wang et al. CloudRanger (CCGRID 2018); Weng et al. (IWQoS 2018); Samir et al. (IEEE Access 2019); Jiang et al. (FSE 2020)",
         "Causal impact graphs, PC algorithm, fuzzy self-healing rules in Docker Swarm, and mitigation guides.",
         "Pure causal graphs require dense tracing instrumentation; fuzzy/static rules struggle under unseen multi-metric drift and lack post-healing checks."]
    ], font_size=9.5)

    add_rect(s3, 0.55, 5.66, 12.23, 1.24, fill=BG_TINT, border=BLUE, border_pt=0.9)
    add_textbox(s3, 0.72, 5.73, 11.9, 0.28, "Synthesized Research Gap Motivating Our Architecture",
                font_size=11.5, bold=True, color=NAVY)
    add_bullets(s3, 0.72, 6.02, 11.9, 0.85, [
        ("Gap 1 (Integration):", "Existing literature isolates anomaly detection, RCA, and self-healing rather than uniting them with strict temporal leak-free forecasting."),
        ("Gap 2 (Exact Speed vs. Explanations):", "Post-hoc XAI adds computational latency; balanced temporal Logistic Regression delivers deterministic attribution in a single dot product."),
        ("Gap 3 (Verification Discipline):", "Few academic prototypes implement an explicit INCONCLUSIVE verification tier to prevent overclaiming partial mitigation.")
    ], font_size=10.2, space_after=3)
    add_notes(s3, "Note to panel: Reuses the verified 20-reference literature survey from the IEEE conference submission and Research Evidence Matrix; zero new fabricated citations.")

    # =========================================================================
    # SLIDE 4: OBJECTIVE(S) (Circular Req #4)
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    add_header_and_footer(s4, 4, TOTAL, "Project Objectives",
                          "Requirement 4  •  Odd-Semester Baseline & Even-Semester Enhancement Targets")

    # Left Card: Odd-Sem Implemented Foundation
    add_card_header(s4, 0.55, 1.08, 5.95, 5.75,
                    "A. Core System Objectives (Established in 19CS2009 Prototype)", fill=WHITE, header_accent=NAVY)
    add_bullets(s4, 0.75, 1.62, 5.55, 4.95, [
        ("1. Unified 10-Stage Closed-Loop Pipeline:",
         "Integrate telemetry ingestion, Isolation Forest snapshot detection, 10-step buffering, temporal prediction, XAI, decision logic, simulated healing, and verification into a modular Flask service."),
        ("2. Leak-Free 10-Step Early-Warning Engineering:",
         "Construct 45 rolling features (instantaneous, mean, delta, linear slope, std dev across W = 5, 10) targeting strict future horizons [t+1, t+10] without target leakage."),
        ("3. Approximation-Free Deterministic Explainability:",
         "Compute exact per-feature contributions c_i = z_i * w_i and normalize positive resource evidence across CPU, Memory, Disk, and Network categories."),
        ("4. Conservative Decision & Three-State Verification:",
         "Trigger risk-tiered actions only at HIGH (>= 0.60) / CRITICAL (>= 0.85) and verify mitigation outcomes conservatively into RECOVERED, INCONCLUSIVE, or NOT_RECOVERED.")
    ], font_size=11.0, space_after=14)

    # Right Card: Even-Sem Objectives (23CS2999)
    add_card_header(s4, 6.83, 1.08, 5.95, 5.75,
                    "B. Enhancement Objectives (23CS2999: Dec 2026 – Apr 2027)", fill=BG_SUBTLE, header_accent=BLUE)
    add_bullets(s4, 7.03, 1.62, 5.55, 4.95, [
        ("5. Real Cloud Workload Trace Validation:",
         "Acquire and preprocess public production cluster traces (e.g., Alibaba, Google, or Azure telemetry) to validate cross-domain generalization beyond synthetic profiles."),
        ("6. Deep Temporal & Drift-Aware Benchmarking:",
         "Evaluate sequence neural baselines (LSTM / Transformer) and concept-drift monitors against Logistic Regression, Random Forest, and Gradient Boosting on accuracy, F1, latency, and XAI stability."),
        ("7. Safe Containerized Remediation Testbed:",
         "Evolve string-logged simulated recovery (healer.py) into isolated local/container execution (stress throttling, worker restarts) guarded by automated health rollback."),
        ("8. Scopus / Web of Science Publication Readiness:",
         "Compile expanded real-trace and sandbox remediation experiments into an extended journal manuscript satisfying 23CS2999 outcome guidelines.")
    ], font_size=11.0, space_after=14)
    add_notes(s4, "Clearly separate the working prototype objectives already delivered during project preparation (left) from the Dec 2026–Apr 2027 enhancement roadmap (right).")

    # =========================================================================
    # SLIDE 5: PROPOSED METHODOLOGY (Circular Req #5)
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    add_header_and_footer(s5, 5, TOTAL, "Proposed Methodology — 10-Stage Architecture",
                          "Requirement 5  •  Closed-Loop Predictive & Explainable Self-Healing Pipeline")

    # Clean White Native 10-Stage Flow Diagram (Row 1: Stages 1-5, Row 2: Stages 6-10)
    stages_row1 = [
        ("Stage 1", "Telemetry\nIngestion", "5 raw streams:\nCPU, Mem, Disk,\nNet Sent/Recv"),
        ("Stage 2", "Snapshot\nAnomaly", "Isolation Forest\n(n_est=100)\non 5-D state"),
        ("Stage 3", "Temporal\nBuffer", "10-step FIFO\nsliding window\n(WARMING_UP 1–9)"),
        ("Stage 4", "Temporal\nFeatures", "45 features:\nvalue, mean, delta,\nslope, std (W=5,10)"),
        ("Stage 5", "Failure Risk\nPrediction", "Balanced LR (C=1.0)\nTarget: failure in\n[t+1, t+10]")
    ]
    stages_row2 = [
        ("Stage 6", "Deterministic\nXAI", "Exact linear score\nc_i = z_i * w_i\n(Top 5 factors)"),
        ("Stage 7", "Failure Category\nInference", "Normalized +ve\nattribution shares:\nCPU/Mem/Disk/Net"),
        ("Stage 8", "Autonomous\nDecision", "Tiers: LOW <0.30,\nMED, HIGH >=0.60,\nCRIT >=0.85"),
        ("Stage 9", "Simulated\nHealing", "Targeted action\nlogged safely to\nrecovery_log.txt"),
        ("Stage 10", "Post-Healing\nVerification", "Re-score 10-step\nsequence -> RECOVERED\n/ INCONCLUSIVE / NOT")
    ]

    def draw_stage_row(row_items, y_top, accent):
        box_w = 2.15
        box_h = 1.48
        gap = 0.37
        x0 = 0.55
        for idx, (st_lbl, title, desc) in enumerate(row_items):
            bx = x0 + idx * (box_w + gap)
            add_rect(s5, bx, y_top, box_w, box_h, fill=WHITE, border=accent, border_pt=1.1)
            add_rect(s5, bx, y_top, box_w, 0.28, fill=accent, border=None)
            add_textbox(s5, bx + 0.06, y_top + 0.02, box_w - 0.12, 0.24,
                        st_lbl.upper(), font_size=9.0, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
            add_textbox(s5, bx + 0.08, y_top + 0.33, box_w - 0.16, 0.44,
                        title, font_size=11.0, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
            add_textbox(s5, bx + 0.08, y_top + 0.79, box_w - 0.16, 0.65,
                        desc, font_size=9.2, color=MUTED, align=PP_ALIGN.CENTER)
            if idx < len(row_items) - 1:
                arr = s5.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW,
                                          Inches(bx + box_w + 0.06), Inches(y_top + 0.60),
                                          Inches(0.25), Inches(0.24))
                arr.fill.solid()
                arr.fill.fore_color.rgb = BLUE
                arr.line.fill.background()

    draw_stage_row(stages_row1, 1.06, NAVY)
    # Clean step-routing connector from bottom of Stage 5 -> across -> top of Stage 6
    add_rect(s5, 11.69, 2.54, 0.03, 0.16, fill=BLUE, border=None)
    add_rect(s5, 1.61, 2.68, 10.11, 0.03, fill=BLUE, border=None)
    down_arr = s5.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(1.50), Inches(2.70), Inches(0.24), Inches(0.20))
    down_arr.fill.solid()
    down_arr.fill.fore_color.rgb = BLUE
    down_arr.line.fill.background()
    draw_stage_row(stages_row2, 2.94, BLUE)

    # Bottom 3 Concise Mathematical / Algorithmic Callouts
    callouts = [
        ("Leak-Free Target Definition (temporal_features.py)",
         "target_t = 1 if any failure occurs in strict future window h in {1..10}, excluding current step t. Evaluates predictive advance warning without data leakage across train/val/test partitions.",
         NAVY),
        ("Exact Linear XAI & Root-Cause Evidence (xai_explainer.py, root_cause.py)",
         "Computes exact feature attribution c_i = ((x_i - mu_i) / sigma_i) * w_i with zero sampling noise. Strictly positive domain attributions (>0.45 share & >0.15 margin) identify likely failure category.",
         TEAL),
        ("Autonomous Decision & Conservative Verification (decision_engine.py, api.py)",
         "Triggers recovery action when P(fail) >= 0.60. Post-healing sequence re-scored by the same LR model: LOW -> RECOVERED; MEDIUM -> INCONCLUSIVE (avoids false success); HIGH/CRIT -> NOT_RECOVERED.",
         GOLD)
    ]
    cw = 3.92
    for idx, (ctitle, cbody, col) in enumerate(callouts):
        cx = 0.55 + idx * (cw + 0.235)
        add_rect(s5, cx, 4.68, cw, 2.20, fill=BG_SUBTLE, border=BORDER, border_pt=0.8)
        add_rect(s5, cx, 4.68, cw, 0.05, fill=col, border=None)
        add_textbox(s5, cx + 0.14, 4.80, cw - 0.28, 0.42, ctitle, font_size=11.0, bold=True, color=col)
        add_textbox(s5, cx + 0.14, 5.26, cw - 0.28, 1.52, cbody, font_size=10.2, color=INK, line_spacing=1.18)

    add_notes(s5, "Walk through Stages 1-5 (ingestion -> prediction) and Stages 6-10 (explanation -> verification). Emphasize strict future target [t+1, t+10] and honest INCONCLUSIVE verification.")

    # =========================================================================
    # SLIDE 6: IMPLEMENTATION TOOLS (Circular Req #6)
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    add_header_and_footer(s6, 6, TOTAL, "Implementation Tools & Technology Stack",
                          "Requirement 6  •  Verified Software Stack & Modular Codebase")

    tbl_tools = s6.shapes.add_table(7, 3, Inches(0.55), Inches(1.08), Inches(7.70), Inches(5.72))
    style_table(tbl_tools.table, [1.80, 2.55, 3.35], [
        ["Architecture Layer", "Technologies & Libraries", "Implemented Modules & Project Role"],
        ["Programming & Math", "Python 3.x, NumPy, psutil",
         "Core runtime (runtime.txt); host/synthetic 5-metric streaming (monitor.py, temporal_dataset.py, temporal_features.py)."],
        ["Machine Learning &\nAnomaly Detection", "Scikit-learn (IsolationForest,\nLogisticRegression, RF, GB,\nStandardScaler)",
         "Unsupervised snapshot detector (detector.py) and supervised 5-seed temporal predictors (predictive_evaluation.py)."],
        ["Explainable AI &\nDecision Logic", "Exact LR weight attribution,\ndomain rule scoring",
         "Deterministic feature attributions (xai_explainer.py), failure category ranking (root_cause.py), risk policy (decision_engine.py)."],
        ["Backend API &\nRemediation Log", "Flask, Gunicorn (wsgi.py),\nJSON / TXT logging",
         "Stateful pipeline endpoints (/api/scan, /healthz in api.py); safe simulated mitigation trace in recovery_log.txt (healer.py)."],
        ["Operations Dashboard\n& Visualizations", "HTML/CSS/JS SPA (dashboard.py),\nMatplotlib charts",
         "Dark-mode 8-stage telemetry/XAI/verification console deployed live on Render; publication benchmark figures."],
        ["Testing, Versioning &\nCloud Hosting", "Python test suite, Git/GitHub,\nRender HTTPS PaaS",
         "Unit & integration checks (test_api.py, test_xai_layer.py, tests/test_pipeline.py); CI deployment via Procfile & render.yaml."]
    ], font_size=9.5)

    # Right Side Column: Deployment Summary + Safety Disclaimer + Even-Sem Planned Tool Additions
    add_card_header(s6, 8.50, 1.08, 4.28, 3.05, "Deployed System Architecture", fill=WHITE, header_accent=NAVY)
    add_bullets(s6, 8.66, 1.58, 3.96, 2.45, [
        ("Live HTTPS Endpoint:", "https://xai-cloud-platform.onrender.com (Render Web Service, Procfile + Gunicorn)."),
        ("Model Initialization:", "Deterministic training at startup with random seed 42 over 120 isolated sequences."),
        ("Interactive Lab:", "8 failure/normal simulation profiles testable directly from the UI sidebar."),
        ("Code Availability:", "Versioned in GitHub repository Rahullts/xai_cloud_dashboard_updated.")
    ], font_size=10.3, space_after=8)

    add_card_header(s6, 8.50, 4.30, 4.28, 2.50, "Scope Boundaries & Next Tools", fill=BG_SUBTLE, header_accent=GOLD)
    add_bullets(s6, 8.66, 4.80, 3.96, 1.92, [
        ("Safety Boundary (Current):", "healer.py logs simulated mitigation strings only—no destructive production host edits."),
        ("Even-Sem Tool Additions:", "PyTorch / LSTM & Transformer temporal baselines, Docker/container sandbox runner, and public trace loaders.")
    ], font_size=10.3, space_after=9)
    add_notes(s6, "Explain all modules cleanly without exaggerating capabilities—state clearly that healing actions in the prototype are safely simulated in healer.py before Even-Sem container testing.")

    # =========================================================================
    # SLIDE 7: LIVE DASHBOARD & FAILURE SCENARIOS (Actual Project Screenshots)
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    add_header_and_footer(s7, 7, TOTAL, "Implemented Prototype: Live Dashboard & Scenarios",
                          "Implementation Evidence  •  Actual Screenshots Captured from Deployed Platform")

    shots = [
        ("1. System Overview & Live Telemetry Monitoring",
         "dash_overview_panel.png",
         "Live Render UI showing 8-stage pipeline status, Risk Index (LOW 0.2756), and CPU/Memory/Disk telemetry."),
        ("2. Temporal Trajectory & Failure Detection (CPU Spike)",
         "dash_temporal_prediction.png",
         "10-step sliding-window trajectories driving LIVE HIGH prediction (Decision Score 0.6104, 45 features)."),
        ("3. Deterministic XAI & Failure Category (Memory Leak)",
         "dash_xai_rootcause.png",
         "Exact attributions (Memory trend +0.4453, avg +0.3855) inferring MEMORY LEAK (Strong evidence)."),
        ("4. Autonomous Healing & Post-Recovery Verification",
         "dash_verify_panel.png",
         "Before HIGH (0.6070) -> Simulated Scale CPU action -> RECOVERED LOW (0.1026, -50.4% change) + Event Log.")
    ]
    cw, ch = 5.95, 2.86
    for idx, (stitle, fname, scap) in enumerate(shots):
        col = idx % 2
        row = idx // 2
        bx = 0.55 + col * (cw + 0.33)
        by = 1.02 + row * (ch + 0.18)
        add_rect(s7, bx, by, cw, ch, fill=WHITE, border=BORDER, border_pt=0.8)
        add_rect(s7, bx, by, cw, 0.30, fill=NAVY, border=None)
        add_textbox(s7, bx + 0.10, by + 0.03, cw - 0.20, 0.24, stitle, font_size=10.2, bold=True, color=WHITE)
        add_fitted_image(s7, fname, bx + 0.08, by + 0.35, cw - 0.16, ch - 0.72, center_v=True, border_color=BORDER)
        add_textbox(s7, bx + 0.10, by + ch - 0.34, cw - 0.20, 0.30, scap, font_size=8.6, color=MUTED)

    add_notes(s7, "All four panels are genuine screenshots captured from https://xai-cloud-platform.onrender.com during live CPU Spike and Memory Leak simulation runs.")

    # =========================================================================
    # SLIDE 8: EXPERIMENTAL BENCHMARK RESULTS (Verified Quantitative Output)
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    add_header_and_footer(s8, 8, TOTAL, "Quantitative Evaluation Results (Odd-Semester Baseline)",
                          "Outcome Attained (Quantitative)  •  Verified JSON Benchmark & Case Studies")

    # Left Top: 5-Seed Temporal Early Warning Table
    add_textbox(s8, 0.55, 1.02, 7.20, 0.28,
                "A. Temporal 10-Step Early Warning (5-Seed Mean +/- Std, 1,230 Test Rows / Seed)",
                font_size=11.5, bold=True, color=NAVY)
    tbl_res = s8.shapes.add_table(6, 5, Inches(0.55), Inches(1.34), Inches(7.20), Inches(2.42))
    style_table(tbl_res.table, [2.10, 1.25, 1.25, 1.35, 1.25], [
        ["Model", "Precision", "Recall", "F1-Score", "ROC-AUC"],
        ["Majority Baseline", "0.380 ± 0.193", "0.800 ± 0.400", "0.514 ± 0.259", "—"],
        ["Threshold (>85%)", "0.997 ± 0.006", "0.086 ± 0.031", "0.156 ± 0.054", "—"],
        ["Logistic Reg. (Selected)", "0.730 ± 0.049", "0.661 ± 0.050", "0.692 ± 0.036", "0.813 ± 0.021"],
        ["Random Forest", "0.805 ± 0.047", "0.620 ± 0.057", "0.696 ± 0.021", "0.819 ± 0.005"],
        ["Gradient Boosting", "0.747 ± 0.137", "0.701 ± 0.127", "0.699 ± 0.030", "0.826 ± 0.013"]
    ], font_size=9.2, col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER])

    # Left Bottom: Key Quantitative Summary Cards (Dataset + Snapshot + Lead Time + Per-Scenario + Case Study)
    add_card_header(s8, 0.55, 3.92, 3.50, 2.98, "B. Dataset & Detection Highlights", fill=WHITE, header_accent=NAVY)
    add_bullets(s8, 0.70, 4.38, 3.22, 2.45, [
        ("Isolated Corpus:", "180 sequences x 60 steps across 8 scenario profiles -> 7,380 supervised rows (zero sequence overlap)."),
        ("Snapshot Isolation Forest:", "F1 = 0.760 (0.826 Recall, 0.910 Acc, 0.073 FPR) vs. 0.606 Threshold baseline."),
        ("Early-Warning Lead Time:", "Mean 18.06 timesteps (median 16.0, min 4, max 33) over 18 qualifying sequences."),
        ("LR Selection Rationale:", "Matches RF/GB F1 within seed std while guaranteeing zero-approximation exact XAI.")
    ], font_size=9.8, space_after=6)

    add_card_header(s8, 4.25, 3.92, 3.50, 2.98, "C. Scenario F1 & Verification Integrity", fill=BG_SUBTLE, header_accent=TEAL)
    add_bullets(s8, 4.40, 4.38, 3.22, 2.45, [
        ("Gradual Fault Peaks (LR):", "Disk Exhaustion F1 = 0.864, Memory Leak F1 = 0.787, Combined F1 = 0.786."),
        ("Challenging Cases:", "Network Degr F1 = 0.702; CPU Sudden F1 = 0.529 (abrupt jump lacks prior ramp)."),
        ("Conservative Verification:", "Network Degradation mitigated from CRITICAL (0.884) -> MEDIUM (0.447) reports INCONCLUSIVE, avoiding false RECOVERED claims.")
    ], font_size=9.8, space_after=7)

    # Right Column: Authentic Light-Mode Benchmark Charts
    add_rect(s8, 7.95, 1.02, 4.83, 2.86, fill=WHITE, border=BORDER, border_pt=0.8)
    add_textbox(s8, 8.05, 1.07, 4.63, 0.24, "Model Performance Comparison (5 Seeds)", font_size=10.0, bold=True, color=NAVY)
    add_fitted_image(s8, "fig4_model_comparison_light.png", 8.03, 1.33, 4.67, 2.48)

    add_rect(s8, 7.95, 4.02, 4.83, 2.88, fill=WHITE, border=BORDER, border_pt=0.8)
    add_textbox(s8, 8.05, 4.07, 4.63, 0.24, "Deterministic XAI Feature Attributions (Case Study)", font_size=10.0, bold=True, color=NAVY)
    add_fitted_image(s8, "fig6_xai_contributions_light.png", 8.03, 4.33, 4.67, 2.50)

    add_notes(s8, "Present Table A metrics cleanly: note why LR (0.692 F1, 0.813 ROC-AUC) is chosen over GB (0.699) for exact closed-form explainability and highlight 18.06 timesteps mean warning lead.")

    # =========================================================================
    # SLIDE 9: OUTCOME ATTAINED DURING PROJECT PREPARATION (Circular Req #9)
    # =========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    add_header_and_footer(s9, 9, TOTAL, "Outcome Attained During Project Preparation",
                          "Requirement 9  •  Deliverables Completed in Odd Semester (19CS2009 / Prep Phase)")

    cards9 = [
        ("1. Deployed Working Prototype", NAVY, [
            ("End-to-End 10-Stage Service:", "Operational Flask + Gunicorn backend serving real-time predictions, XAI attributions, failure-category ranking, and verification."),
            ("Public Live Demo:", "Accessible via HTTPS at https://xai-cloud-platform.onrender.com (/healthz & 8-scenario Simulation Lab)."),
            ("Clean Source Repository:", "Versioned modular codebase on GitHub with test suite modules (test_api.py, test_xai_layer.py, tests/test_pipeline.py).")
        ]),
        ("2. Reproducible Benchmark Audit", BLUE, [
            ("Leak-Free Dataset:", "Generated 180 sequence-isolated trajectories (7,380 supervised rows) with zero sequence overlap across train/val/test."),
            ("Verified Metrics:", "All snapshot, 5-seed temporal, per-scenario, and 18.06-step early-warning lead results saved in structured JSON artifacts."),
            ("Honest Audit Discipline:", "Added three-state verification specifically demonstrating INCONCLUSIVE handling when post-healing risk stays MEDIUM.")
        ]),
        ("3. IEEE Conference Paper Communicated", TEAL, [
            ("Manuscript Title:", "\"Explainable AI-Driven Autonomous Self-Healing Cloud Management Platform\" (IEEE 2-column format, 20 verified references)."),
            ("Target Conference:", "IEEE 11th International Conference on Research in Intelligent Computing in Engineering (ICRICE), CMR Engineering College, Hyderabad."),
            ("Recorded Status:", "Recorded as Communicated / Under Review in Oct 2026 Preparation Record (final editorial status to be verified on portal).")
        ]),
        ("4. Academic Documentation Complete", GOLD, [
            ("Project Preparation Lab Record:", "All 7 structured lab exercises finalized under Rahul TS (URK23CS1135) covering problem framing, gap analysis, and verification."),
            ("Technical Documentation:", "Complete project report baseline, viva Q&A preparation, and Zeroth Review submission package ready for 23CS2999 transition.")
        ])
    ]
    for idx, (ctitle, col, items) in enumerate(cards9):
        col_i = idx % 2
        row_i = idx // 2
        cx = 0.55 + col_i * 6.23
        cy = 1.08 + row_i * 2.94
        add_card_header(s9, cx, cy, 6.00, 2.74, ctitle, fill=WHITE, header_accent=col)
        add_bullets(s9, cx + 0.16, cy + 0.50, 5.68, 2.15, items, font_size=10.5, space_after=8)

    add_notes(s9, "Requirement 9 directly shows tangible artifacts already built: working URL, benchmark JSONs, lab record, and conference paper submission under review.")

    # =========================================================================
    # SLIDE 10: ACTION PLAN (Dec 2026 - Apr 2027) (Circular Req #7)
    # =========================================================================
    s10 = prs.slides.add_slide(blank_layout)
    add_header_and_footer(s10, 10, TOTAL, "Action Plan & Time Schedule (Dec 2026 – Apr 2027)",
                          "Requirement 7  •  Aligned with Project Progress Log Book Page 3 (23CS2999)")

    tbl_plan = s10.shapes.add_table(9, 7, Inches(0.55), Inches(1.06), Inches(12.23), Inches(4.55))
    style_table(
        tbl_plan.table,
        [0.75, 6.73, 0.95, 0.95, 0.95, 0.95, 0.95],
        [
            ["Sl. No", "Nature of Work (Log Book Schedule)", "Dec 2026", "Jan 2027", "Feb 2027", "Mar 2027", "Apr 2027"],
            ["1", "Zeroth Review, problem refinement & Odd-Sem prototype baseline freeze", "✓", "", "", "", ""],
            ["2", "Real cloud telemetry dataset acquisition & preprocessing (Alibaba/Google/Azure traces)", "✓", "✓", "", "", ""],
            ["3", "Temporal model benchmarking (LR/RF/GB vs. LSTM/Transformer) & XAI fidelity tests", "", "✓", "✓", "", ""],
            ["4", "First Review preparation & Project Report Draft I (20–25 pages)", "", "✓", "✓", "", ""],
            ["5", "Controlled containerized / sandbox remediation testbed with safe rollback verification", "", "", "✓", "✓", ""],
            ["6", "Multi-fault & drift-adaptation stress testing + Second Review (30–40 pp. report)", "", "", "✓", "✓", ""],
            ["7", "Scopus / Web of Science International Journal manuscript extension & submission", "", "", "", "✓", "✓"],
            ["8", "Proof of outcome attachment, Third Review, Final Report & End-Sem Viva-Voce", "", "", "", "", "✓"]
        ],
        font_size=9.8,
        col_aligns=[PP_ALIGN.CENTER, PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER],
        center_ticks=True
    )

    add_rect(s10, 0.55, 5.76, 12.23, 1.12, fill=BG_SUBTLE, border=BORDER, border_pt=0.8)
    add_rect(s10, 0.55, 5.76, 0.08, 1.12, fill=NAVY, border=None)
    add_textbox(s10, 0.76, 5.83, 11.8, 0.26, "Course Governance & Review Checkpoints (Circular KITS/CSE/CIR/2026/209)",
                font_size=11.0, bold=True, color=NAVY)
    add_bullets(s10, 0.76, 6.10, 11.8, 0.72, [
        ("Three Mandatory Intermittent Reviews:", "Minimum 3 intermittent reviews conducted (~15 min presentation & viva); 80% attendance threshold enforced."),
        ("Continuous Progress Tracking:", "Calico-bound Project Progress Log Book maintained across regular guide meetings with Dr. S. Shirly through 20.04.2027.")
    ], font_size=10.2, space_after=4)
    add_notes(s10, "This 8-row matrix matches Page 3 of the student's printed Project Progress Log Book verbatim so the panel sees identical alignment.")

    # =========================================================================
    # SLIDE 11: OUTCOME ENVISAGED, LIMITATIONS & CONCLUSION (Circular Req #8)
    # =========================================================================
    s11 = prs.slides.add_slide(blank_layout)
    add_header_and_footer(s11, 11, TOTAL, "Outcome Envisaged, Scope Limitations & Conclusion",
                          "Requirement 8  •  Target Deliverables, Scientific Transparency & Closing Summary")

    # Top Left: Outcome Envisaged
    add_card_header(s11, 0.55, 1.08, 5.95, 3.60, "Outcome Envisaged (Circular 209 Guideline vi)", fill=WHITE, header_accent=NAVY)
    add_bullets(s11, 0.72, 1.56, 5.60, 3.00, [
        ("Primary Target — International Journal Publication:",
         "Extend the baseline study with public trace validation and sandboxed container remediation for submission to a Web of Science / Scopus-indexed journal."),
        ("Optional Secondary IP Target:",
         "Evaluate eligibility for Software Copyright registration alongside Dr. S. Shirly once Even-Sem remediation modules stabilize."),
        ("End-Semester Exam Prerequisite:",
         "Fulfill mandatory publication/outcome proof prior to final viva-voce examination (April 2027).")
    ], font_size=10.8, space_after=10)

    # Top Right: Current Honest Scope Limitations
    add_card_header(s11, 6.83, 1.08, 5.95, 3.60, "Documented Limitations of Current Prototype", fill=WHITE, header_accent=CRIMSON)
    add_bullets(s11, 7.00, 1.56, 5.60, 3.00, [
        ("Controlled Synthetic Benchmark:",
         "Current F1/AUC figures evaluate synthetic 8-scenario profiles; real multi-tenant production noise remains untested until Jan–Feb 2027."),
        ("Simulated Remediation Execution:",
         "healer.py logs safe descriptive remediation strings and evaluates 10-step post-recovery proxies rather than mutating live production infrastructure."),
        ("Abrupt Fault Sensitivity:",
         "Instantaneous jumps (cpu_sudden_failure: F1 = 0.529) give shorter advance precursors than gradual leaks (memory/disk: F1 = 0.787–0.864)."),
        ("Correlational Category Inference:",
         "Domain evidence shares reflect model attention across correlated metrics, not structural causal graphs.")
    ], font_size=10.3, space_after=8)

    # Bottom Full Banner: Academic Conclusion
    add_rect(s11, 0.55, 4.86, 12.23, 1.98, fill=BG_TINT, border=BLUE, border_pt=1.0)
    add_rect(s11, 0.55, 4.86, 0.10, 1.98, fill=NAVY, border=None)
    add_textbox(s11, 0.80, 4.96, 11.8, 0.30, "Conclusion & Ready for Review", font_size=13.0, bold=True, color=NAVY)
    add_textbox(s11, 0.80, 5.28, 11.8, 0.95,
                "This project establishes a transparent, verified 10-stage architecture uniting leak-free temporal prediction (0.692 ± 0.036 F1; 0.813 ROC-AUC; 18.06-step mean warning lead), zero-approximation linear XAI (c_i = z_i * w_i), and conservative three-state recovery verification. Building cleanly from our deployed prototype, the Even-Semester plan delivers public cluster trace validation, sandboxed container healing, and Scopus/WoS journal publication readiness.",
                font_size=11.0, color=INK, line_spacing=1.22)
    add_textbox(s11, 0.80, 6.32, 11.8, 0.35,
                "Thank You  |  Live Demo: https://xai-cloud-platform.onrender.com  |  Rahul TS (URK23CS1135)  |  Guide: Dr. S. Shirly",
                font_size=10.8, bold=True, color=BLUE)

    add_notes(s11, "Clearly align Outcome Envisaged with Circular 209 Guideline vi (WoS/Scopus International Journal). Be transparent about current synthetic benchmarks and simulated healing—reviewers respect honest scientific scoping.")

    prs.save(OUT_PPTX)
    print(f"Successfully generated: {OUT_PPTX}")


if __name__ == "__main__":
    build_presentation()
