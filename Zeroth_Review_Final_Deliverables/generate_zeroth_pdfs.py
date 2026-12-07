"""
Programmatic ReportLab PDF generator for Zeroth Review deliverables:
  1. Project_Report_Final.pdf
  2. Zeroth_Review_Abstract_Final.pdf
  3. Zeroth_Review_Action_Plan_Final.pdf

Course: 23CS2999 - Project | Karunya Institute of Technology and Sciences
All numeric metrics, module names, references, and Log Book schedules match
verified repository evidence and Circulars KITS/CSE/CIR/2026/209 & 213.
"""

import os
from PIL import Image as PILImage
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY, TA_RIGHT
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
    Image, PageBreak, KeepTogether, HRFlowable
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

# Color Palette matching Zeroth_Review_Final.pptx
NAVY = colors.HexColor("#1B365D")
BLUE = colors.HexColor("#1D4ED8")
TEAL = colors.HexColor("#0F766E")
GOLD = colors.HexColor("#B45309")
CRIMSON = colors.HexColor("#B91C1C")
GREEN = colors.HexColor("#15803D")
INK = colors.HexColor("#1E293B")
MUTED = colors.HexColor("#475569")
BORDER = colors.HexColor("#CBD5E1")
BG_SUBTLE = colors.HexColor("#F8FAFC")
BG_TINT = colors.HexColor("#EFF6FF")
BG_WARN = colors.HexColor("#FFFBEB")
BORDER_WARN = colors.HexColor("#F59E0B")
ROW_ALT = colors.HexColor("#F1F5F9")
WHITE = colors.white

PAGE_W, PAGE_H = A4  # 595.27 x 841.89 pt
MARGIN_X = 50
MARGIN_TOP = 64
MARGIN_BOT = 52
CONTENT_W = PAGE_W - 2 * MARGIN_X


def register_fonts():
    fonts_dir = r"C:\Windows\Fonts"
    reg = [
        ("Calibri", os.path.join(fonts_dir, "calibri.ttf")),
        ("Calibri-Bold", os.path.join(fonts_dir, "calibrib.ttf")),
        ("Calibri-Italic", os.path.join(fonts_dir, "calibrii.ttf")),
        ("Calibri-BoldItalic", os.path.join(fonts_dir, "calibriz.ttf")),
        ("SegoeUISym", os.path.join(fonts_dir, "seguisym.ttf")),
    ]
    for name, path in reg:
        if os.path.exists(path):
            pdfmetrics.registerFont(TTFont(name, path))
    pdfmetrics.registerFontFamily(
        "Calibri",
        normal="Calibri",
        bold="Calibri-Bold",
        italic="Calibri-Italic",
        boldItalic="Calibri-BoldItalic",
    )


def asset(name: str) -> str:
    p = os.path.join(ASSETS_DIR, name)
    if not os.path.exists(p):
        raise FileNotFoundError(f"Asset missing: {p}")
    return p


def scaled_image(fname: str, max_w: float, max_h: float):
    p = asset(fname)
    with PILImage.open(p) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    return Image(p, width=iw * ratio, height=ih * ratio)


def build_styles():
    ss = getSampleStyleSheet()
    s = {}
    s["eyebrow"] = ParagraphStyle(
        "eyebrow", parent=ss["Normal"], fontName="Calibri-Bold", fontSize=9.5,
        textColor=BLUE, alignment=TA_CENTER, spaceAfter=4
    )
    s["doc_title"] = ParagraphStyle(
        "doc_title", parent=ss["Normal"], fontName="Calibri-Bold", fontSize=18.5,
        leading=23, textColor=NAVY, alignment=TA_CENTER, spaceAfter=6
    )
    s["doc_sub"] = ParagraphStyle(
        "doc_sub", parent=ss["Normal"], fontName="Calibri-Italic", fontSize=10.5,
        leading=14, textColor=MUTED, alignment=TA_CENTER, spaceAfter=10
    )
    s["h1"] = ParagraphStyle(
        "h1", parent=ss["Normal"], fontName="Calibri-Bold", fontSize=13.5,
        leading=17, textColor=NAVY, spaceBefore=12, spaceAfter=5, keepWithNext=True
    )
    s["h2"] = ParagraphStyle(
        "h2", parent=ss["Normal"], fontName="Calibri-Bold", fontSize=11.5,
        leading=15, textColor=BLUE, spaceBefore=9, spaceAfter=4, keepWithNext=True
    )
    s["body"] = ParagraphStyle(
        "body", parent=ss["Normal"], fontName="Calibri", fontSize=10.2,
        leading=14.2, textColor=INK, alignment=TA_JUSTIFY, spaceAfter=6
    )
    s["body_left"] = ParagraphStyle(
        "body_left", parent=ss["Normal"], fontName="Calibri", fontSize=10.2,
        leading=14.0, textColor=INK, alignment=TA_LEFT, spaceAfter=5
    )
    s["bullet"] = ParagraphStyle(
        "bullet", parent=ss["Normal"], fontName="Calibri", fontSize=10.0,
        leading=13.8, textColor=INK, alignment=TA_LEFT, leftIndent=14, firstLineIndent=-8, spaceAfter=4
    )
    s["formula"] = ParagraphStyle(
        "formula", parent=ss["Normal"], fontName="Calibri-BoldItalic", fontSize=10.2,
        leading=14.0, textColor=NAVY, alignment=TA_CENTER, spaceBefore=4, spaceAfter=6
    )
    s["caption"] = ParagraphStyle(
        "caption", parent=ss["Normal"], fontName="Calibri-Italic", fontSize=8.8,
        leading=11.8, textColor=MUTED, alignment=TA_CENTER, spaceBefore=3, spaceAfter=8
    )
    s["th"] = ParagraphStyle(
        "th", parent=ss["Normal"], fontName="Calibri-Bold", fontSize=9.2,
        leading=12.0, textColor=WHITE, alignment=TA_LEFT
    )
    s["th_c"] = ParagraphStyle(
        "th_c", parent=s["th"], alignment=TA_CENTER
    )
    s["td"] = ParagraphStyle(
        "td", parent=ss["Normal"], fontName="Calibri", fontSize=9.0,
        leading=12.0, textColor=INK, alignment=TA_LEFT
    )
    s["td_b"] = ParagraphStyle(
        "td_b", parent=s["td"], fontName="Calibri-Bold", textColor=NAVY
    )
    s["td_c"] = ParagraphStyle(
        "td_c", parent=s["td"], alignment=TA_CENTER
    )
    s["td_warn"] = ParagraphStyle(
        "td_warn", parent=s["td"], fontName="Calibri-Bold", textColor=GOLD, alignment=TA_LEFT
    )
    s["ref"] = ParagraphStyle(
        "ref", parent=ss["Normal"], fontName="Calibri", fontSize=9.0,
        leading=12.5, textColor=INK, alignment=TA_LEFT, leftIndent=20, firstLineIndent=-20, spaceAfter=3.5
    )
    return s


def make_doc(pdf_path: str, running_title: str, doc_title_meta: str):
    def draw_chrome(canvas, doc):
        canvas.saveState()
        page_num = canvas.getPageNumber()
        if page_num > 1:
            canvas.setFont("Calibri", 8.5)
            canvas.setFillColor(MUTED)
            canvas.drawString(MARGIN_X, PAGE_H - 36, running_title)
            canvas.drawRightString(PAGE_W - MARGIN_X, PAGE_H - 36, "23CS2999 – Zeroth Review (Dec 2026)")
            canvas.setStrokeColor(BORDER)
            canvas.setLineWidth(0.6)
            canvas.line(MARGIN_X, PAGE_H - 42, PAGE_W - MARGIN_X, PAGE_H - 42)
        else:
            canvas.setFillColor(NAVY)
            canvas.rect(0, PAGE_H - 7, PAGE_W, 7, stroke=0, fill=1)

        # Bottom Footer on every page
        canvas.setStrokeColor(BORDER)
        canvas.setLineWidth(0.6)
        canvas.line(MARGIN_X, 38, PAGE_W - MARGIN_X, 38)
        canvas.setFont("Calibri", 8.5)
        canvas.setFillColor(MUTED)
        canvas.drawString(MARGIN_X, 25, "Karunya Institute of Technology and Sciences  |  Division of CSE")
        canvas.drawRightString(PAGE_W - MARGIN_X, 25, f"Rahul TS (URK23CS1135)  |  Page {page_num}")
        canvas.restoreState()

    doc = BaseDocTemplate(
        pdf_path,
        pagesize=A4,
        leftMargin=MARGIN_X,
        rightMargin=MARGIN_X,
        topMargin=MARGIN_TOP,
        bottomMargin=MARGIN_BOT,
        title=doc_title_meta,
        author="Rahul TS (URK23CS1135)",
    )
    frame = Frame(MARGIN_X, MARGIN_BOT, CONTENT_W, PAGE_H - MARGIN_TOP - MARGIN_BOT,
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="main", frames=[frame], onPage=draw_chrome)])
    return doc


def add_karunya_header(story, st, eyebrow_text: str, main_title: str, subtitle: str):
    story.append(scaled_image("karunya_banner_naac_app.png", CONTENT_W * 0.88, 72))
    story.append(Spacer(1, 6))
    story.append(HRFlowable(width="100%", thickness=1.2, color=NAVY, spaceAfter=8))
    story.append(Paragraph(eyebrow_text, st["eyebrow"]))
    story.append(Paragraph(main_title, st["doc_title"]))
    if subtitle:
        story.append(Paragraph(subtitle, st["doc_sub"]))


def styled_table(rows, col_widths, st, center_cols=None, bold_first_col=False, highlight_rows=None, header_bg=NAVY, pad_v=4.5):
    center_cols = set(center_cols or [])
    highlight_rows = set(highlight_rows or [])
    formatted = []
    for ri, row in enumerate(rows):
        out_row = []
        for ci, val in enumerate(row):
            if ri == 0:
                style = st["th_c"] if ci in center_cols else st["th"]
            elif ri in highlight_rows:
                style = st["td_warn"] if ci not in center_cols else st["td_c"]
            elif ci in center_cols:
                style = st["td_c"]
            elif bold_first_col and ci == 0:
                style = st["td_b"]
            else:
                style = st["td"]
            out_row.append(Paragraph(str(val), style))
        formatted.append(out_row)

    tbl = Table(formatted, colWidths=col_widths, repeatRows=1)
    cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), header_bg),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), pad_v),
        ("BOTTOMPADDING", (0, 0), (-1, -1), pad_v),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]
    for ri in range(1, len(rows)):
        if ri in highlight_rows:
            cmds.append(("BACKGROUND", (0, ri), (-1, ri), BG_WARN))
        elif ri % 2 == 0:
            cmds.append(("BACKGROUND", (0, ri), (-1, ri), ROW_ALT))
        else:
            cmds.append(("BACKGROUND", (0, ri), (-1, ri), WHITE))
    tbl.setStyle(TableStyle(cmds))
    return tbl


def callout_box(title: str, paragraphs, st, bg=BG_TINT, accent=BLUE):
    content = [[Paragraph(f"<b><font color='{accent.hexval()}'>{title}</font></b>", st["body_left"])]]
    for p in paragraphs:
        content.append([Paragraph(p, st["body_left"])])
    t = Table(content, colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("BOX", (0, 0), (-1, -1), 0.6, BORDER),
        ("LINEBEFORE", (0, 0), (0, -1), 3.0, accent),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
    ]))
    return t


# =============================================================================
# 1. ZEROTH REVIEW ABSTRACT FINAL PDF
# =============================================================================
def generate_abstract_pdf(st):
    out_path = os.path.join(BASE_DIR, "Zeroth_Review_Abstract_Final.pdf")
    doc = make_doc(out_path,
                   "Explainable-AI-Powered Self-Healing Cloud Applications — Abstract",
                   "Zeroth Review Abstract Final")
    story = []
    story.append(scaled_image("karunya_banner_naac_app.png", CONTENT_W * 0.80, 58))
    story.append(Spacer(1, 4))
    story.append(HRFlowable(width="100%", thickness=1.1, color=NAVY, spaceAfter=5))
    story.append(Paragraph("DIVISION OF COMPUTER SCIENCE AND ENGINEERING  •  COURSE 23CS2999 – PROJECT", st["eyebrow"]))
    story.append(Paragraph("ZEROTH REVIEW PROJECT ABSTRACT", ParagraphStyle(
        "abs_title", parent=st["doc_title"], fontSize=16.5, leading=20, spaceAfter=3
    )))
    story.append(Paragraph("Submission Window: 08–10 December 2026  |  Full-Semester Project Duration: 03.12.2026 to 20.04.2027", ParagraphStyle(
        "abs_sub", parent=st["doc_sub"], fontSize=9.5, leading=12, spaceAfter=6
    )))

    meta_rows = [
        ["Field", "Project Identification & Academic Details"],
        ["Project Title", "<b>Explainable-AI-Powered Self-Healing Cloud Applications</b>"],
        ["Course & Code", "23CS2999 – Project (Enhancement Continuation of Odd-Sem 19CS2009 Prototype)"],
        ["Odd-Sem Baseline Title", "<i>Explainable AI-Driven Autonomous Self-Healing Cloud Management Platform</i>"],
        ["Student Name & Reg. No.", "Rahul TS  (Register No.: URK23CS1135, IV B.Tech CSE)"],
        ["Project Guide", "Dr. S. Shirly, Assistant Professor, Division of Computer Science and Engineering"],
        ["Outcome Envisaged", "International Journal Publication (Web of Science / Scopus-indexed) per Circular 209"],
        ["Live Prototype & Repo", "https://xai-cloud-platform.onrender.com  |  github.com/Rahullts/xai_cloud_dashboard_updated"]
    ]
    story.append(styled_table(meta_rows, [135, CONTENT_W - 135], st, bold_first_col=True, pad_v=3.2))
    story.append(Spacer(1, 6))

    abs_body = ParagraphStyle("abs_body", parent=st["body"], fontSize=9.6, leading=13.0, spaceAfter=4.5)
    story.append(Paragraph("Abstract", ParagraphStyle("abs_h1", parent=st["h1"], spaceBefore=4, spaceAfter=3)))
    story.append(Paragraph(
        "Cloud-native applications require continuous operational resilience against resource exhaustion modes such as CPU saturation spikes, gradual memory leaks, disk saturation, and cascading network degradation. Conventional static threshold monitoring (e.g., triggering alarms above 85% utilization) reacts only after critical operational limits are violated and misses emerging multi-metric drift, while opaque black-box machine learning predictors withhold transparent causal or parametric justifications needed for operations teams to authorize autonomous remediation.",
        abs_body
    ))
    story.append(Paragraph(
        "Building upon the verified Odd-Semester (19CS2009) baseline prototype (<i>Explainable AI-Driven Autonomous Self-Healing Cloud Management Platform</i>), this project develops and enhances <b>Explainable-AI-Powered Self-Healing Cloud Applications</b> through an integrated ten-stage sequential architecture: telemetry ingestion across five metrics (<font name='Calibri-Italic'>cpu_percent, memory_percent, disk_percent, net_bytes_sent_rate, net_bytes_recv_rate</font>), snapshot anomaly detection via unsupervised Isolation Forest, ten-timestep sliding-window buffering, 45-feature leak-free rolling temporal engineering across windows W in {5, 10}, ten-step ahead failure-risk prediction (strictly targeting future horizons [t+1, t+10]), deterministic linear coefficient attribution (c_i = z_i · w_i), normalized positive resource-evidence scoring, rule-based simulated recovery, and conservative three-state post-recovery verification (RECOVERED, INCONCLUSIVE, NOT_RECOVERED).",
        abs_body
    ))
    story.append(Paragraph(
        "In the preparation benchmark spanning 180 sequence-isolated synthetic trajectories across eight scenario profiles (7,380 leak-free supervised rows: 4,920 train, 1,230 validation, and 1,230 test), Isolation Forest achieved an F1-score of 0.760 (0.826 recall) on snapshot anomaly detection versus 0.606 for static thresholding. On ten-step ahead failure prediction averaged over five random seeds, balanced Logistic Regression attained a mean F1-score of 0.692 ± 0.036 and ROC-AUC of 0.813 ± 0.021—dramatically outperforming static threshold prediction (0.156 ± 0.054 F1) and yielding a mean early-warning lead time of 18.06 timesteps across 18 evaluated failure sequences. Logistic Regression was retained alongside Gradient Boosting (0.699 ± 0.030 F1) and Random Forest (0.696 ± 0.021 F1) because its exact closed-form attributions avoid post-hoc SHAP/LIME sampling variance. During the Even-Semester enhancement phase (December 2026 – April 2027), the prototype will be extended with public cloud production traces (e.g., Alibaba/Google/Azure telemetry), deep temporal baseline comparisons, a sandboxed containerized remediation testbed with automated rollback checks, and preparation of an extended Scopus/Web of Science journal manuscript.",
        abs_body
    ))
    story.append(Spacer(1, 3))
    small_box = ParagraphStyle("sm_box", parent=st["body_left"], fontSize=9.2, leading=12.4, spaceAfter=2)
    t_kw = Table([
        [Paragraph(f"<b><font color='{NAVY.hexval()}'>Keywords:</font></b> Explainable AI (XAI), Self-Healing Cloud Systems, AIOps, Proactive Failure Prediction, Temporal Feature Engineering, Deterministic Coefficient Attribution, Post-Healing Verification.", small_box)]
    ], colWidths=[CONTENT_W])
    t_kw.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), BG_SUBTLE),
        ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
        ("LINEBEFORE", (0, 0), (0, -1), 3.0, NAVY),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(t_kw)
    story.append(Spacer(1, 5))
    t_audit = Table([
        [Paragraph(f"<b><font color='{GOLD.hexval()}'>Baseline Consistency Note:</font></b> Retains verified IEEE 11th ICRICE conference abstract (<i>01_PAPER_CURRENT/main.tex</i>) unchanged; supersedes earlier April 2026 mini-project PDF (older 5-stage 50-sample draft with URK23CS11135 typo).", small_box)]
    ], colWidths=[CONTENT_W])
    t_audit.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), BG_WARN),
        ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
        ("LINEBEFORE", (0, 0), (0, -1), 3.0, GOLD),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(t_audit)

    doc.build(story)
    print(f"Generated: {out_path}")
    return out_path


# =============================================================================
# 2. ZEROTH REVIEW ACTION PLAN FINAL PDF
# =============================================================================
def generate_action_plan_pdf(st):
    out_path = os.path.join(BASE_DIR, "Zeroth_Review_Action_Plan_Final.pdf")
    doc = make_doc(out_path,
                   "Project Progress Log Book & Zeroth Review Action Plan Guide",
                   "Zeroth Review Action Plan Final")
    story = []
    add_karunya_header(
        story, st,
        "OFFICIAL CIRCULARS KITS/CSE/CIR/2026/209 & 213  •  23CS2999 – PROJECT",
        "LOG BOOK FILLING GUIDE & ACTION PLAN",
        "Mandatory Hard-Copy Preparation Reference for IV B.Tech CSE (URK23CS Batch) | Dec 08–10, 2026"
    )

    story.append(callout_box(
        "Academic Integrity & Manual Confirmation Policy",
        [
            "Entries highlighted in amber below require your real institutional portal lookup, guide/PTC discussion, or wet signature in ink. Never guess or fabricate a <b>Yukti portal ID</b>, <b>KIDS portal ID</b>, review mark, or acceptance confirmation."
        ],
        st, bg=BG_WARN, accent=GOLD
    ))
    story.append(Spacer(1, 8))

    story.append(Paragraph("Part 1: Log Book Cover Page (Page 1 of Calico-Bound Book)", st["h1"]))
    cover_rows = [
        ["Printed Field Label", "Exact Entry to Write Neatly in Pen"],
        ["NAME :", "RAHUL TS"],
        ["REG.NO :", "URK23CS1135"],
        ["GUIDE NAME :", "Dr. S. Shirly"]
    ]
    story.append(styled_table(cover_rows, [175, CONTENT_W - 175], st, bold_first_col=True))
    story.append(Spacer(1, 10))

    story.append(Paragraph("Zeroth Review Submission Package Summary (Circular 213)", st["h1"]))
    pkg_rows = [
        ["Deliverable File", "Format", "Purpose & Usage at Review"],
        ["Zeroth_Review_Final.pptx / .pdf", "11 Slides", "Official review presentation satisfying all 9 items of KITS/CSE/CIR/2026/213."],
        ["Project_Report_Final.pdf", "Full Report", "Verified academic technical report aligned with raw JSON results & codebase."],
        ["Zeroth_Review_Abstract_Final.pdf", "1-Page Abstract", "Standalone concise project abstract updated under 23CS2999 project title."],
        ["Zeroth_Review_Action_Plan_Final.pdf", "Log Book Guide", "Reference for hand-filling Pages 1–3 of calico-bound Log Book & manual checks."]
    ]
    story.append(styled_table(pkg_rows, [175, 72, CONTENT_W - 247], st, bold_first_col=True, center_cols={1}))
    story.append(Spacer(1, 8))
    story.append(callout_box(
        "Instructions for Hand-Filling Pages 1–3",
        [
            "• Use <b>Part 1</b> above for the printed cover page labels.",
            "• Turn to <b>Page 2</b> of this guide for the exact <b>ZERO REVIEW FORM</b> entries and amber items requiring Guide/PTC confirmation.",
            "• Turn to <b>Page 3</b> of this guide for the exact <b>8-row TIME SCHEDULE</b> table matching Slide 10 of your presentation."
        ],
        st, bg=BG_TINT, accent=BLUE
    ))

    story.append(PageBreak())
    story.append(Paragraph("Part 2: Zero Review Form (Page 2 of Project Progress Log Book)", st["h1"]))
    form_rows = [
        ["Printed Field", "Exact Content / Selection", "Verification Status"],
        ["Date (top right)", "Assigned slot date between 08.12.2026 and 10.12.2026", "[ENTER YOUR ASSIGNED REVIEW DATE]"],
        ["Duration", "From: 03.12.2026   To: 20.04.2027", "Pre-printed in official Log Book PDF"],
        ["Title of the Project", "Explainable-AI-Powered Self-Healing Cloud Applications", "Verified exact title"],
        ["Outcome(s) envisaged\n(choose at least one)",
         "Tick: [X] SCI/Scopus Journal publication. Ask Dr. S. Shirly before ticking Patent/Copyright optionally.",
         "Required by Circular 209 Guideline (vi)"],
        ["Thrust Area\n(Food / Water / Health / Energy)",
         "Core Cloud/AIOps project does not directly match Food/Water/Health. Form states '(as applicable)'. Ask Guide/PTC whether to write 'N/A — Core CSE (Cloud AIOps / XAI)' beside options or map energy efficiency.",
         "[MANUAL CONFIRMATION WITH GUIDE/PTC]"],
        ["Sustainable Development Goals",
         "Recommended fit: SDG 9: Industry, Innovation and Infrastructure (confirm before marking in pen).",
         "[CONFIRM SDG 9 WITH GUIDE]"],
        ["Yukti portal ID", "[Enter actual Yukti Portal project ID if registered; confirm with Guide/PTC if not yet allotted]", "[DO NOT INVENT — PORTAL LOOKUP]"],
        ["KIDS portal ID", "[Enter actual Karunya KIDS Portal project ID from department/KIDS portal]", "[DO NOT INVENT — PORTAL LOOKUP]"],
        ["Student Details", "Reg. No: URK23CS1135  |  Name: Rahul TS  |  Signature: Sign in ink", "[SIGN IN INK BEFORE REVIEW]"],
        ["Project Guide Details", "Name: Dr. S. Shirly  |  Designation: Assistant Professor  |  Signature: Guide sign-off", "[OBTAIN GUIDE SIGNATURE]"],
        ["Project Technical Coordinator", "Leave blank for official PTC signature during/after Zeroth Review", "[SIGNED AT REVIEW]"]
    ]
    story.append(styled_table(
        form_rows, [135, 225, CONTENT_W - 360], st, bold_first_col=True,
        highlight_rows={1, 4, 5, 6, 7, 8, 9, 10}
    ))
    story.append(PageBreak())

    story.append(Paragraph("Part 3: Time Schedule Table (Page 3 — Dec 2026 to Apr 2027)", st["h1"]))
    story.append(Paragraph(
        "Copy the exact eight rows below into Page 3 of the printed Log Book and mark ticks identically to Slide 10 of <i>Zeroth_Review_Final.pptx</i>. Obtain Dr. S. Shirly's signature at the bottom right of Page 3 before presenting.",
        st["body"]
    ))
    tk = "<font name='SegoeUISym' color='#15803D'><b>&#x2713;</b></font>"
    sched_rows = [
        ["Sl.\nNo", "Nature of Work (Even-Semester Enhancement Plan)", "Dec\n2026", "Jan\n2027", "Feb\n2027", "Mar\n2027", "Apr\n2027"],
        ["1", "Zeroth Review, problem refinement & Odd-Sem prototype baseline freeze", tk, "", "", "", ""],
        ["2", "Real cloud telemetry dataset acquisition & preprocessing (Alibaba/Google/Azure traces)", tk, tk, "", "", ""],
        ["3", "Temporal model benchmarking (LR/RF/GB vs. LSTM/Transformer) & XAI fidelity tests", "", tk, tk, "", ""],
        ["4", "First Review preparation & Project Report Draft I (20–25 pages)", "", tk, tk, "", ""],
        ["5", "Controlled containerized / sandbox remediation testbed with safe rollback verification", "", "", tk, tk, ""],
        ["6", "Multi-fault & drift-adaptation stress testing + Second Review (30–40 pp. report)", "", "", tk, tk, ""],
        ["7", "Scopus / Web of Science International Journal manuscript extension & submission", "", "", "", tk, tk],
        ["8", "Proof of outcome attachment, Third Review, Final Report & End-Sem Viva-Voce", "", "", "", "", tk]
    ]
    story.append(styled_table(sched_rows, [32, CONTENT_W - 232, 40, 40, 40, 40, 40], st, center_cols={0, 2, 3, 4, 5, 6}))
    story.append(Spacer(1, 10))

    story.append(Paragraph("Part 4: Mandatory Governance & Pre-Review Verification Checklist", st["h1"]))
    chk_rows = [
        ["Checklist Item", "Course Rule / Reference", "Action Required Before Review"],
        ["Calico-Bound Hard Copy", "Circular 213 Req. #2", "Bind/obtain official Log Book with Pages 1–3 filled and signed by Guide."],
        ["15-Minute Demo & Viva", "Circular 209 Rule (iii)", "Rehearse concise 11-slide walkthrough leaving ~4 minutes for live dashboard demo."],
        ["Render Free-Tier Cold Start", "Deployment Check", "Open https://xai-cloud-platform.onrender.com 3 minutes prior to turn to wake server."],
        ["IEEE 11th ICRICE Status", "Oct 2026 Lab Record", "Check portal/email before review; record listed 'Under Review' — report actual current status."],
        ["Minimum 80% Attendance", "Circular 209 Rule (ii)", "Confirm attendance eligibility across intermittent reviews 1, 2, and 3 (through Apr 2027)."],
        ["Minimum 3 Intermittent Reviews", "Circular 209 Rule (iv–v)", "End-sem viva-voce requires >= 3 completed reviews and verified publication/outcome proof."]
    ]
    story.append(styled_table(chk_rows, [130, 125, CONTENT_W - 255], st, bold_first_col=True))

    doc.build(story)
    print(f"Generated: {out_path}")
    return out_path


# =============================================================================
# 3. COMPLETE PROJECT REPORT FINAL PDF
# =============================================================================
def generate_report_pdf(st):
    out_path = os.path.join(BASE_DIR, "Project_Report_Final.pdf")
    doc = make_doc(out_path,
                   "Explainable-AI-Powered Self-Healing Cloud Applications — Project Report",
                   "Project Report Final (Zeroth Review Baseline)")
    story = []

    # Cover / First Page Banner & Metadata
    add_karunya_header(
        story, st,
        "DIVISION OF COMPUTER SCIENCE AND ENGINEERING  •  COURSE 23CS2999 – PROJECT",
        "Explainable-AI-Powered Self-Healing Cloud Applications",
        "Zeroth Review Project Report (Corrected & Verified Baseline — December 2026)"
    )

    rep_meta = [
        ["Document Attribute", "Verified Record Detail"],
        ["Author / Student", "Rahul TS (Register No.: URK23CS1135, IV B.Tech CSE)"],
        ["Supervisor / Guide", "Dr. S. Shirly, Assistant Professor, Division of Computer Science and Engineering"],
        ["Project Duration", "03.12.2026 to 20.04.2027 (Even-Semester Continuation of 19CS2009 Prototype)"],
        ["Live System & Repo", "https://xai-cloud-platform.onrender.com  |  github.com/Rahullts/xai_cloud_dashboard_updated"],
        ["Verification Audit Scope", "All statistics verified verbatim against results/*.json and workspace Python modules."]
    ]
    story.append(styled_table(rep_meta, [145, CONTENT_W - 145], st, bold_first_col=True))
    story.append(Spacer(1, 8))

    story.append(callout_box(
        "Executive Abstract & Baseline Audit Note",
        [
            "Cloud infrastructure failures—spanning sudden CPU saturation spikes, gradual memory leaks, storage exhaustion, and network degradation—require proactive prediction paired with transparent explanation before automated remediation can be safely authorized. Building on the Odd-Semester <i>Explainable AI-Driven Autonomous Self-Healing Cloud Management Platform</i> prototype, this report documents an end-to-end 10-stage architecture uniting 45-feature leak-free temporal engineering, balanced Logistic Regression early-warning prediction (5-seed F1 = 0.692 ± 0.036, ROC-AUC = 0.813 ± 0.021, 18.06-timestep mean warning lead), exact closed-form coefficient attribution (c_i = z_i · w_i), resource-level root-cause evidence scoring, rule-based simulated recovery, and three-state verification (RECOVERED, INCONCLUSIVE, NOT_RECOVERED).",
            "<i>Audit Alignment:</i> Numerical discrepancies present in legacy draft notes (e.g., 6,150 rows vs. actual 7,380 supervised rows, inclusive [t, t+10] target labeling vs. implemented strict future [t+1, t+10], and placeholder action strings vs. exact <i>decision_engine.py</i> tiers) have been rectified against <i>results/evaluation_audit.json</i> and <i>results/predictive_model_results.json</i> without modifying any source code."
        ],
        st, bg=BG_TINT, accent=NAVY
    ))

    # CHAPTER 1
    story.append(Paragraph("Chapter 1: Introduction, Problem Statement & Objectives", st["h1"]))
    story.append(Paragraph(
        "Modern containerized and cloud-hosted applications generate continuous telemetry streams across compute, memory, storage, and network interfaces. While reactive threshold alerts trigger alarms once CPU or memory saturation crosses fixed hard limits (typically above 85%), such point alerts exhibit negligible advance lead time on gradual anomalies and offer minimal diagnostic insight. Conversely, deep neural detectors often act as black boxes, leaving administrators hesitant to authorize unattended healing actions.",
        st["body"]
    ))
    story.append(Paragraph("1.1 Key Operational Problems Addressed", st["h2"]))
    for b in [
        "<b>1. Late Reactive Detection:</b> Static thresholding fails to anticipate gradual degradation trends, achieving only 0.086 recall (0.156 F1) on 10-step ahead failure forecasting benchmarks.",
        "<b>2. Single-Snapshot Blindness:</b> Instantaneous threshold checks overlook multi-timestep slopes, acceleration, and variance signatures characteristic of slow memory leaks and disk saturation.",
        "<b>3. Explainability & Trust Deficit:</b> Post-hoc perturbation methods (LIME/SHAP) introduce approximation noise and inference delay instead of exact deterministic model attributions.",
        "<b>4. Unverified Remediation Loops:</b> Automated restart heuristics rarely validate post-mitigation telemetry risk systematically, creating false recovery claims under lingering partial faults."
    ]:
        story.append(Paragraph(b, st["bullet"]))

    story.append(Paragraph("1.2 Project Objectives (Odd-Sem Foundation & Even-Sem Enhancement)", st["h2"]))
    obj_rows = [
        ["Phase", "Code", "Specific Project Objective"],
        ["Odd-Sem Baseline\n(19CS2009)", "O1", "Integrate a 10-stage closed-loop monitoring, prediction, XAI, healing, and verification pipeline via Flask."],
        ["Odd-Sem Baseline", "O2", "Construct 45 leak-free rolling temporal features (W in {5, 10}) targeting strict future failure horizons [t+1, t+10]."],
        ["Odd-Sem Baseline", "O3", "Deliver exact linear coefficient attributions (c_i = z_i · w_i) and normalized failure-category evidence scoring."],
        ["Odd-Sem Baseline", "O4", "Enforce conservative 3-state post-healing verification separating RECOVERED (LOW) from INCONCLUSIVE (MEDIUM)."],
        ["Even-Sem 23CS2999", "O5", "Acquire and benchmark public production cloud telemetry traces (Alibaba / Google / Azure workloads)."],
        ["Even-Sem 23CS2999", "O6", "Compare deep sequence models (LSTM / Transformer) and concept-drift handlers against interpretable baselines."],
        ["Even-Sem 23CS2999", "O7", "Transition simulated logging (healer.py) to sandboxed container remediation guarded by rollback health probes."],
        ["Even-Sem 23CS2999", "O8", "Extend empirical findings into a Web of Science / Scopus-indexed journal submission."]
    ]
    story.append(styled_table(obj_rows, [92, 42, CONTENT_W - 134], st, center_cols={1}, bold_first_col=True))

    # CHAPTER 2
    story.append(Paragraph("Chapter 2: Literature Review & Synthesized Research Gaps", st["h1"]))
    story.append(Paragraph(
        "The project builds directly on the existing 20-reference literature survey curated in <i>01_PAPER_CURRENT/references.bib</i> across cloud monitoring, deep sequence anomaly detection, explainable AI (XAI), and automated incident remediation.",
        st["body"]
    ))
    lit_rows = [
        ["Thematic Area", "Representative Literature Citations", "Key Findings & Observed Research Gap"],
        ["Cloud Monitoring &\nAIOps Frameworks",
         "Aceto et al. (2013) [16]; Lin et al. (ICSE 2019) [2]; Notaro et al. (ACM TIST 2021) [17]; Bogatinovski et al. (IEEE TCC 2023) [10]",
         "Established structured incident lifecycles (detection -> triage -> mitigation), yet taxonomies highlight scarce unified prototypes uniting prediction with transparent verification."],
        ["Log & Multivariate\nTime-Series Detection",
         "He et al. (ISSRE 2016) [12]; Du et al. DeepLog (CCS 2017) [1]; Meng et al. LogAnomaly (IJCAI 2019) [3]; Xu et al. Donut (WWW 2018) [7]; Su et al. OmniAnomaly (KDD 2019) [6]; Li et al. InterFusion (KDD 2021) [9]; Gan et al. Seer (ASPLOS 2019) [13]; Nedelkoski et al. (CCGRID 2019) [18]",
         "LSTM and VAE-based detectors capture complex KPIs (0.89–0.98 F1), but require heavy computation or fine-grained traces and offer opaque latent spaces without direct action mapping."],
        ["Explainable AI\nAttribution",
         "Ribeiro et al. LIME (KDD 2016) [4]; Lundberg & Lee SHAP (NeurIPS 2017) [5]; Li et al. XAI Survey (2023) [11]",
         "Model-agnostic surrogates explain predictions via sampling/perturbation, adding runtime variance where exact closed-form weights can explain directly."],
        ["Root Cause Analysis &\nSelf-Healing",
         "Chen et al. CauseInfer (INFOCOM 2014) [19]; Wang et al. CloudRanger (CCGRID 2018) [8]; Weng et al. (IWQoS 2018) [15]; Samir et al. (IEEE Access 2019) [14]; Jiang et al. (FSE 2020) [20]",
         "Causal graphs scale poorly without end-to-end distributed tracing; fuzzy Docker rules cut MTTR (~60%) but lack predictive warning and three-state post-healing confirmation."]
    ]
    story.append(styled_table(lit_rows, [105, 165, CONTENT_W - 270], st, bold_first_col=True))

    # CHAPTER 3
    story.append(Paragraph("Chapter 3: Proposed Architecture & 10-Stage Methodology", st["h1"]))
    story.append(Paragraph(
        "Figure 3.1/Table 3.1 summarizes the implemented closed-loop codebase integrating telemetry generation (<i>monitor.py, temporal_dataset.py</i>), snapshot scoring (<i>detector.py</i>), temporal feature extraction (<i>temporal_features.py</i>), supervised early-warning prediction (<i>api.py</i>), exact XAI attribution (<i>xai_explainer.py</i>), category inference (<i>root_cause.py</i>), policy selection (<i>decision_engine.py</i>), simulated logging (<i>healer.py</i>), and live web operations (<i>dashboard.py, wsgi.py</i>).",
        st["body"]
    ))
    pipe_rows = [
        ["Stage", "Component / Module", "Technical Mechanism & Exact Input / Output"],
        ["1", "monitor.py / temporal_dataset.py", "Ingests 5 telemetry signals: cpu_percent, memory_percent, disk_percent, net_bytes_sent_rate, net_bytes_recv_rate."],
        ["2", "detector.py (Snapshot AD)", "StandardScaler + IsolationForest (n_estimators=100) detects instantaneous multi-metric outliers."],
        ["3", "api.py (Temporal Buffer)", "Maintains trailing FIFO buffer of W=10 steps; returns WARMING_UP status during steps 1–9."],
        ["4", "temporal_features.py", "Computes 45 leak-free features: 5 current values + 10 means + 10 deltas + 10 slopes + 10 std devs across windows {5, 10}."],
        ["5", "api.py / predictive_evaluation.py", "StandardScaler + balanced LogisticRegression (C=1.0, seed 42, max_iter=2000) outputs P(fail within t+1..t+10)."],
        ["6", "xai_explainer.py", "Exact linear attribution c_i = z_i · w_i without sampling approximation; ranks Top 5 risk drivers."],
        ["7", "root_cause.py", "Aggregates and normalizes strictly positive attributions across CPU, Memory, Disk, and Network domains."],
        ["8", "decision_engine.py", "Maps risk tier (LOW <0.30, MEDIUM 0.30–0.59, HIGH 0.60–0.84, CRITICAL >=0.85) & category to action string."],
        ["9", "healer.py (Simulated)", "Logs safe descriptive action strings to recovery_log.txt without mutating live infrastructure."],
        ["10", "api.py (Verification)", "Evaluates 10-step post-mitigation synthetic baseline sequence -> RECOVERED / INCONCLUSIVE / NOT_RECOVERED."]
    ]
    story.append(styled_table(pipe_rows, [36, 138, CONTENT_W - 174], st, center_cols={0}, bold_first_col=True, pad_v=3.0))
    story.append(Spacer(1, 4))

    story.append(Paragraph("3.1 Mathematical Formulations & Decision Policies", st["h2"]))
    story.append(Paragraph(
        "<b>Forward-Looking Horizon Labeling (Leak-Free):</b> Current timestep <i>t</i> is excluded strictly from target label construction to guarantee true advance prediction over horizon <i>H = 10</i>:",
        st["body"]
    ))
    story.append(Paragraph(
        "target_failure_within_10(t)  =  I( exists h in {1, 2, ..., 10} : failure_status(t + h) = 1 )",
        st["formula"]
    ))
    story.append(Paragraph(
        "<b>Exact Coefficient Attribution & Evidence Scoring:</b> For each standardized temporal feature <i>z_i = (x_i - mu_i) / sigma_i</i> and learned Logistic Regression coefficient <i>w_i</i>, signed log-odds contribution is computed analytically as <i>c_i = z_i · w_i</i>. Positive contributions (<i>max(c_i, 0)</i>) are summed per resource group <i>g in {CPU, Memory, Disk, Network}</i> and normalized to share <i>S_g</i>. A single failure category is inferred when top share exceeds 0.45 with >0.15 margin over runner-up; <i>Combined Failure</i> triggers when top > 0.30 and runner-up > 0.25; otherwise <i>Unknown / Mixed</i> is reported.",
        st["body"]
    ))
    act_rows = [
        ["Inferred Category / Condition", "Exact Action Emitted by decision_engine.py (Simulated)"],
        ["CPU Spike", "Scale CPU / restart affected workload"],
        ["Memory Leak", "Restart affected service / reclaim memory"],
        ["Disk Exhaustion", "Clean temporary data / expand storage"],
        ["Network Degradation", "Check/restart network service / reroute where applicable"],
        ["Combined Failure", "Controlled recovery sequence + alert"],
        ["Unknown / Mixed (CRITICAL only)", "Alert operator and avoid unsafe autonomous action"]
    ]
    story.append(styled_table(act_rows, [170, CONTENT_W - 170], st, bold_first_col=True, pad_v=3.0))

    # CHAPTER 4
    story.append(PageBreak())
    story.append(Paragraph("Chapter 4: Live Prototype, Dataset Integrity & Quantitative Results", st["h1"]))
    story.append(Paragraph(
        "The working prototype runs live on Render HTTPS (<i>https://xai-cloud-platform.onrender.com</i>) via Gunicorn WSGI (<i>wsgi.py</i>), exposing <i>/api/scan</i>, <i>/healthz</i>, and an interactive eight-profile Simulation Lab. Figures 4.1–4.4 show verified live dashboard views captured during CPU Spike and Memory Leak testing.",
        st["body"]
    ))

    # 2x2 Clean Screenshot Grid inside Chapter 4
    img_w = (CONTENT_W - 14) / 2.0
    img_grid = Table([
        [scaled_image("dash_overview_panel.png", img_w - 6, 155),
         scaled_image("dash_temporal_prediction.png", img_w - 6, 155)],
        [Paragraph("<i>Fig 4.1: System Overview & Risk Index (LOW 0.2756) + Live Telemetry</i>", st["caption"]),
         Paragraph("<i>Fig 4.2: CPU Spike Trajectory driving LIVE HIGH Risk (Score 0.6104)</i>", st["caption"])],
        [scaled_image("dash_xai_rootcause.png", img_w - 6, 155),
         scaled_image("dash_verify_panel.png", img_w - 6, 155)],
        [Paragraph("<i>Fig 4.3: Memory Leak XAI Waterfall (+0.4453) & Evidence Scoring</i>", st["caption"]),
         Paragraph("<i>Fig 4.4: Post-Healing RECOVERED (0.6070 -> 0.1026) & Event Timeline</i>", st["caption"])]
    ], colWidths=[img_w, img_w])
    img_grid.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("BOX", (0, 0), (0, 0), 0.5, BORDER),
        ("BOX", (1, 0), (1, 0), 0.5, BORDER),
        ("BOX", (0, 2), (0, 2), 0.5, BORDER),
        ("BOX", (1, 2), (1, 2), 0.5, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    story.append(img_grid)
    story.append(Spacer(1, 6))

    story.append(Paragraph("4.1 Sequence-Isolated Dataset & Split Integrity (evaluation_audit.json)", st["h2"]))
    story.append(Paragraph(
        "The temporal corpus comprises <b>180 independent 60-timestep trajectories</b> across 8 scenario profiles (<font name='Calibri-Italic'>normal_stable, normal_variable, cpu_sudden_failure, cpu_gradual_failure, memory_gradual_leak, disk_gradual_exhaustion, network_degradation, combined_gradual_failure</font>). Following 9-step buffer warm-up exclusion and 10-step horizon boundary censoring (41 supervised rows per trajectory), the corpus provides <b>7,380 supervised samples</b> split cleanly by whole sequence: <b>120 training sequences (4,920 rows)</b>, <b>30 validation sequences (1,230 rows)</b>, and <b>30 test sequences (1,230 rows)</b> with zero sequence overlap.",
        st["body"]
    ))

    story.append(Paragraph("4.2 Snapshot & 5-Seed Temporal Model Comparison", st["h2"]))
    snap_rows = [
        ["Snapshot Model (400 Test Samples, Seed 42)", "Accuracy", "Precision", "Recall", "F1-Score", "FPR"],
        ["Static Threshold (>85%)", "0.903", "1.000", "0.435", "0.606", "0.000"],
        ["Isolation Forest Pipeline (detector.py)", "0.910", "0.704", "0.826", "0.760", "0.073"]
    ]
    story.append(styled_table(snap_rows, [195, 58, 58, 58, 58, CONTENT_W - 427], st, center_cols={1, 2, 3, 4, 5}, bold_first_col=True))
    story.append(Spacer(1, 6))

    temp_rows = [
        ["Temporal Predictor (5-Seed Mean ± Std)", "Precision", "Recall", "F1-Score", "ROC-AUC", "PR-AUC"],
        ["Majority Baseline", "0.380 ± 0.193", "0.800 ± 0.400", "0.514 ± 0.259", "—", "—"],
        ["Static Threshold (>85%)", "0.997 ± 0.006", "0.086 ± 0.031", "0.156 ± 0.054", "—", "—"],
        ["Logistic Regression (C=1.0, Selected)", "0.730 ± 0.049", "0.661 ± 0.050", "0.692 ± 0.036", "0.813 ± 0.021", "0.840 ± 0.027"],
        ["Random Forest", "0.805 ± 0.047", "0.620 ± 0.057", "0.696 ± 0.021", "0.819 ± 0.005", "0.847 ± 0.017"],
        ["Gradient Boosting", "0.747 ± 0.137", "0.701 ± 0.127", "0.699 ± 0.030", "0.826 ± 0.013", "0.852 ± 0.025"]
    ]
    story.append(styled_table(temp_rows, [155, 68, 68, 68, 68, CONTENT_W - 427], st, center_cols={1, 2, 3, 4, 5}, bold_first_col=True))
    story.append(Spacer(1, 6))

    story.append(KeepTogether([
        scaled_image("fig4_model_comparison_light.png", CONTENT_W * 0.84, 210),
        Paragraph("<i>Fig 4.5: Five-seed comparison of F1-Score and ROC-AUC showing Logistic Regression matching ensemble performance while guaranteeing exact closed-form XAI.</i>", st["caption"])
    ]))

    story.append(Paragraph("4.3 Per-Scenario Breakdown, Lead Time & Verification Case Study", st["h2"]))
    scen_rows = [
        ["Test Scenario Profile (LR Seed 42)", "Support", "Precision", "Recall", "F1-Score", "Notes"],
        ["disk_gradual_exhaustion", "246", "0.952", "0.791", "0.864", "Strongest gradual warning (9 FP / 47 FN)"],
        ["memory_gradual_leak", "41", "1.000", "0.649", "0.787", "Zero false positives (0 FP / 13 FN)"],
        ["combined_gradual_failure", "246", "0.820", "0.755", "0.786", "Balanced multi-metric precursor detection"],
        ["network_degradation", "123", "0.635", "0.783", "0.702", "High recall despite noisy network bursts"],
        ["cpu_gradual_failure", "164", "0.817", "0.527", "0.641", "High precision warning on monotonic ramps"],
        ["cpu_sudden_failure", "41", "0.529", "0.529", "0.529", "Expected drop: step-function jump lacks prior drift"],
        ["normal_stable / normal_variable", "205 / 164", "—", "—", "—", "False positives: 73 / 205 (stable), 0 / 164 (variable)"]
    ]
    story.append(styled_table(scen_rows, [145, 50, 50, 50, 50, CONTENT_W - 345], st, center_cols={1, 2, 3, 4}, bold_first_col=True))
    story.append(Spacer(1, 5))
    story.append(Paragraph(
        "Across 18 qualifying failure test sequences in <i>early_warning_results.json</i>, the predictive classifier yielded a <b>mean warning lead time of 18.06 timesteps</b> (median 16.0, minimum 4, maximum 33 timesteps prior to threshold violation). Furthermore, in verified case study audits (<i>xai_case_study_results.json</i> & Table VIII of the paper), mitigating a CRITICAL <i>network_degradation</i> event (score 0.884) via 'Controlled recovery sequence + alert' lowered post-healing risk to MEDIUM (0.447), resulting correctly in an <b>INCONCLUSIVE</b> verdict rather than overclaiming full stabilization.",
        st["body"]
    ))

    story.append(KeepTogether([
        scaled_image("fig5_scenario_performance_light.png", CONTENT_W * 0.82, 195),
        Paragraph("<i>Fig 4.6: Per-scenario Temporal Logistic Regression evaluation (Seed 42).</i>", st["caption"])
    ]))
    story.append(KeepTogether([
        scaled_image("fig6_xai_contributions_light.png", CONTENT_W * 0.84, 185),
        Paragraph("<i>Fig 4.7: Deterministic linear XAI feature attributions (c_i = z_i · w_i) during a gradual failure precursor case study.</i>", st["caption"])
    ]))
    story.append(Paragraph("Table 4.4: Post-Recovery Verification Protocol Cases (Audited Baseline vs. Live Demo)", st["h2"]))
    ver_rows = [
        ["Evaluated Scenario / Run", "Pre-Healing State", "Simulated Action Selected", "Post-Healing Re-Score", "Recorded Verdict"],
        ["Network Degradation\n(Paper Table VIII Audit)", "CRITICAL\n(Score: 0.884)", "Controlled recovery sequence + alert", "MEDIUM\n(Score: 0.447)", "INCONCLUSIVE\n(-0.437 delta; >0.29 band)"],
        ["CPU Spike (Live Render\nSimulation Demo)", "HIGH\n(Score: 0.6070)", "Scale CPU / restart affected workload", "LOW\n(Score: 0.1026)", "RECOVERED\n(-50.4% score drop)"]
    ]
    story.append(styled_table(ver_rows, [112, 78, 120, 82, CONTENT_W - 392], st, center_cols={1, 3, 4}, bold_first_col=True))

    # CHAPTER 5
    story.append(Paragraph("Chapter 5: Scope Limitations, Outcomes Attained & Even-Sem Plan", st["h1"]))
    story.append(Paragraph("5.1 Honest Technical Limitations & Disclaimers", st["h2"]))
    for b in [
        "<b>Synthetic Benchmark Basis:</b> All reported metrics reflect controlled synthetic trajectory generators; real multi-tenant production noise profiles remain for the Dec 2026–Feb 2027 trace phase.",
        "<b>Simulated Healing Actions:</b> The deployed <i>healer.py</i> module records descriptive recovery strings and evaluates a synthetic 10-step post-recovery proxy rather than mutating live production infrastructure.",
        "<b>Abrupt Fault Bound:</b> Unannounced instantaneous CPU spikes (<i>cpu_sudden_failure</i> F1 = 0.529) exhibit lower predictability than progressive resource exhaustion (F1 = 0.786–0.864).",
        "<b>Correlational Attribution:</b> Domain category evidence reflects linear model sensitivity over correlated features rather than formal causal graph intervention."
    ]:
        story.append(Paragraph(b, st["bullet"]))

    story.append(Paragraph("5.2 Outcomes Attained During Project Preparation & Target Outcome", st["h2"]))
    story.append(Paragraph(
        "Completed preparation outcomes include: (1) live 10-stage Flask/Gunicorn prototype accessible at <i>https://xai-cloud-platform.onrender.com</i> backed by automated test suites (<i>test_api.py</i>, <i>test_temporal_dataset.py</i>, <i>test_temporal_features.py</i>, <i>test_xai_layer.py</i>, <i>test_phase3e_integration.py</i>, <i>tests/test_pipeline.py</i>, and <i>tests/test_audit_scenarios.py</i>); (2) reproducible multi-seed JSON evaluation artifacts; (3) complete 7-exercise Lab Preparation Record; and (4) an IEEE conference manuscript (<i>Explainable AI-Driven Autonomous Self-Healing Cloud Management Platform</i>) communicated to the <b>IEEE 11th International Conference on Research in Intelligent Computing in Engineering (ICRICE)</b>, recorded as <i>Under Review</i> in the October 2026 preparation record.",
        st["body_left"]
    ))
    story.append(Paragraph(
        "Per Circular KITS/CSE/CIR/2026/209 Guideline (vi), the primary envisaged Even-Semester outcome (03.12.2026 – 20.04.2027) is preparing and submitting an expanded <b>Web of Science / Scopus-indexed International Journal paper</b> integrating real public cloud traces and safe containerized self-healing verification.",
        st["body"]
    ))

    story.append(Paragraph("5.3 Even-Semester Action Plan (Aligned with Log Book Page 3)", st["h2"]))
    tk = "<font name='SegoeUISym' color='#15803D'><b>&#x2713;</b></font>"
    rep_sched = [
        ["Sl.", "Work Package Description", "Dec\n26", "Jan\n27", "Feb\n27", "Mar\n27", "Apr\n27"],
        ["1", "Zeroth Review, problem refinement & Odd-Sem prototype baseline freeze", tk, "", "", "", ""],
        ["2", "Real cloud telemetry dataset acquisition & preprocessing (Alibaba/Google/Azure traces)", tk, tk, "", "", ""],
        ["3", "Temporal model benchmarking (LR/RF/GB vs. LSTM/Transformer) & XAI fidelity tests", "", tk, tk, "", ""],
        ["4", "First Review preparation & Project Report Draft I (20–25 pages)", "", tk, tk, "", ""],
        ["5", "Controlled containerized / sandbox remediation testbed with safe rollback verification", "", "", tk, tk, ""],
        ["6", "Multi-fault & drift-adaptation stress testing + Second Review (30–40 pp. report)", "", "", tk, tk, ""],
        ["7", "Scopus / Web of Science International Journal manuscript extension & submission", "", "", "", tk, tk],
        ["8", "Proof of outcome attachment, Third Review, Final Report & End-Sem Viva-Voce", "", "", "", "", tk]
    ]
    story.append(styled_table(rep_sched, [28, CONTENT_W - 198, 34, 34, 34, 34, 34], st, center_cols={0, 2, 3, 4, 5, 6}))

    # REFERENCES [1]-[20] VERBATIM FROM references.bib
    story.append(PageBreak())
    story.append(Paragraph("References (Reused Verbatim from Verified Survey)", st["h1"]))
    refs = [
        "[1] M. Du, F. Li, G. Zheng, and V. Srikumar, \"DeepLog: Anomaly detection and diagnosis from system logs through deep learning,\" in <i>Proc. ACM SIGSAC Conf. Comput. Commun. Secur. (CCS)</i>, 2017, pp. 1285–1298.",
        "[2] Q. Lin, H. Zhang, J.-G. Lou, Y. Zhang, and X. Liu, \"AIOps: Real-world challenges and research innovations,\" in <i>Proc. 41st Int. Conf. Softw. Eng.: Companion (ICSE-Companion)</i>, 2019, pp. 324–325.",
        "[3] W. Meng et al., \"LogAnomaly: Unsupervised detection of sequential anomalies using deep learning,\" in <i>Proc. 28th Int. Joint Conf. Artif. Intell. (IJCAI)</i>, 2019, pp. 4727–4734.",
        "[4] M. T. Ribeiro, S. Singh, and C. Guestrin, \"Why should I trust you?: Explaining the predictions of any classifier,\" in <i>Proc. 22nd ACM SIGKDD Int. Conf. Knowl. Discov. Data Min. (KDD)</i>, 2016, pp. 1135–1144.",
        "[5] S. M. Lundberg and S.-I. Lee, \"A unified approach to interpreting model predictions,\" in <i>Adv. Neural Inf. Process. Syst. 30 (NeurIPS)</i>, 2017, pp. 4765–4774.",
        "[6] Y. Su et al., \"Robust anomaly detection for multivariate time series through stochastic recurrent neural network,\" in <i>Proc. 25th ACM SIGKDD (KDD)</i>, 2019, pp. 2828–2837.",
        "[7] H. Xu et al., \"Unsupervised anomaly detection via variational auto-encoder for seasonal KPIs in web applications,\" in <i>Proc. World Wide Web Conf. (WWW)</i>, 2018, pp. 187–196.",
        "[8] P. Wang et al., \"CloudRanger: Root cause identification for cloud native systems,\" in <i>Proc. 18th IEEE/ACM CCGRID</i>, 2018, pp. 492–502.",
        "[9] Z. Li et al., \"InterFusion: Interacting hidden dynamics and macroscopic observations for multivariate time series anomaly detection,\" in <i>Proc. 27th ACM SIGKDD (KDD)</i>, 2021, pp. 3172–3180.",
        "[10] J. Bogatinovski, S. Nedelkoski, J. Cardoso, and O. Kao, \"Artificial intelligence for IT operations (AIOps) on cloud platforms: Reviews, trends and open challenges,\" <i>IEEE Trans. Cloud Comput.</i>, vol. 11, no. 4, pp. 3607–3624, 2023.",
        "[11] Z. Li, Y. Shu, Y. Gong, and Y. Zhao, \"A survey on explainable anomaly detection,\" <i>arXiv preprint arXiv:2209.10398</i>, 2023.",
        "[12] S. He, J. Zhu, P. He, and M. R. Lyu, \"Experience report: System log analysis for anomaly detection,\" in <i>Proc. 27th IEEE Int. Symp. Softw. Rel. Eng. (ISSRE)</i>, 2016, pp. 207–218.",
        "[13] Y. Gan et al., \"Seer: Leveraging big data to navigate the complexity of cloud-based debugging,\" in <i>Proc. 24th ASPLOS</i>, 2019, pp. 19–32.",
        "[14] A. Samir, C. Dehury, and P. Harsh, \"Self-healing cloud microservices using advanced fuzzy logic,\" <i>IEEE Access</i>, vol. 7, pp. 156542–156555, 2019.",
        "[15] J. Weng, J. Wang, J. Yang, and Y. Yang, \"Root cause analysis of anomalies of multitier services in public clouds,\" in <i>Proc. 26th IWQoS</i>, 2018, pp. 1–10.",
        "[16] G. Aceto, A. Botta, W. De Donato, and A. Pescapè, \"Cloud monitoring: A survey,\" <i>Comput. Netw.</i>, vol. 57, no. 9, pp. 2093–2115, 2013.",
        "[17] P. Notaro, J. Cardoso, and M. Gerndt, \"A survey of AIOps methods for failure management,\" <i>ACM Trans. Intell. Syst. Technol.</i>, vol. 12, no. 6, pp. 1–45, 2021.",
        "[18] S. Nedelkoski, J. Bogatinovski, A. Acker, J. Cardoso, and O. Kao, \"Anomaly detection and classification using distributed tracing and deep learning,\" in <i>Proc. 19th IEEE/ACM CCGRID</i>, 2019, pp. 241–250.",
        "[19] P. Chen, Y. Qi, P. Zheng, and D. Hou, \"CauseInfer: Automatic and distributed performance diagnosis with hierarchical causality graph in large distributed systems,\" in <i>Proc. 33rd IEEE INFOCOM</i>, 2014, pp. 1887–1895.",
        "[20] J. Jiang et al., \"How to mitigate the incident? An effective troubleshooting guide recommendation technique for online service systems,\" in <i>Proc. 28th ACM ESEC/FSE</i>, 2020, pp. 1410–1420."
    ]
    for r in refs:
        story.append(Paragraph(r, st["ref"]))

    doc.build(story)
    print(f"Generated: {out_path}")
    return out_path


if __name__ == "__main__":
    register_fonts()
    styles = build_styles()
    generate_abstract_pdf(styles)
    generate_action_plan_pdf(styles)
    generate_report_pdf(styles)
    print("ALL THREE REPORTLAB PDFS GENERATED.")
