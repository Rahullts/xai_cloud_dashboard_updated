"""
Exports Zeroth_Review_Final.pptx to selectable Zeroth_Review_Final.pdf via Microsoft PowerPoint COM
and renders each slide page to PNG inside scratch_verify/ for mandatory visual inspection.
"""

import os
import time
import win32com.client
import pymupdf

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PPTX_PATH = os.path.join(BASE_DIR, "Zeroth_Review_Final.pptx")
PDF_PATH = os.path.join(BASE_DIR, "Zeroth_Review_Final.pdf")
VERIFY_DIR = os.environ.get(
    "VERIFY_RENDER_DIR",
    r"C:\Users\rahul\.gemini\antigravity\brain\e7e13116-7a4a-4bcc-ba31-f03cd597e129\scratch\verify_renders"
)
os.makedirs(VERIFY_DIR, exist_ok=True)


def export_pptx_to_pdf(pptx_file: str, pdf_file: str):
    if not os.path.exists(pptx_file):
        raise FileNotFoundError(pptx_file)
    if os.path.exists(pdf_file):
        os.remove(pdf_file)

    ppt_app = None
    pres = None
    try:
        ppt_app = win32com.client.DispatchEx("PowerPoint.Application")
        # Open cleanly without blocking dialog
        pres = ppt_app.Presentations.Open(os.path.abspath(pptx_file), ReadOnly=1, Untitled=0, WithWindow=0)
        # 32 = ppSaveAsPDF
        pres.SaveAs(os.path.abspath(pdf_file), 32)
    finally:
        if pres is not None:
            try:
                pres.Close()
            except Exception:
                pass
        if ppt_app is not None:
            try:
                ppt_app.Quit()
            except Exception:
                pass
        time.sleep(0.8)


def verify_and_render_pdf(pdf_file: str, prefix: str):
    doc = pymupdf.open(pdf_file)
    print(f"PDF verified: {pdf_file} | pages={len(doc)}")
    for idx, page in enumerate(doc):
        txt = page.get_text("text").strip()
        assert len(txt) > 30, f"Page {idx+1} has unexpectedly low selectable text ({len(txt)} chars)"
        pix = page.get_pixmap(dpi=150)
        out_png = os.path.join(VERIFY_DIR, f"{prefix}_page_{idx+1:02d}.png")
        pix.save(out_png)
        print(f"  Page {idx+1}: {len(txt)} chars | rendered -> {out_png}")
    doc.close()


if __name__ == "__main__":
    export_pptx_to_pdf(PPTX_PATH, PDF_PATH)
    verify_and_render_pdf(PDF_PATH, "pptx")
