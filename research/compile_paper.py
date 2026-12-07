import io
import os
import ssl
import tarfile
import urllib.request
import uuid
from pathlib import Path
import pypdf

def compile_latex(source_dir=None, tex_name="main.tex", output_pdf=None):
    base_dir = Path(__file__).resolve().parent.parent
    if source_dir is None:
        source_path = base_dir / "01_PAPER_CURRENT"
    else:
        source_path = Path(source_dir)
        if not source_path.is_absolute():
            source_path = base_dir / source_path

    if output_pdf is None:
        out_path = source_path / "main_compiled.pdf"
    else:
        out_path = Path(output_pdf)
        if not out_path.is_absolute():
            out_path = base_dir / out_path

    print(f"Compiling {source_path / tex_name} via TeXLive.net...")
    tex_text = (source_path / tex_name).read_text(encoding="utf-8")
    tex_upload = tex_text.replace("{figures/", "{")
    fields = [("engine", "pdflatex"), ("return", "pdf")]
    if "\\bibliography{" in tex_text:
        fields.append(("bibcmd", "bibtex"))
    fields += [("filename[]", "document.tex"), ("filecontents[]", tex_upload)]

    # IEEEtran.cls and IEEEtran.bst are standard in TeX Live; omit if needed to stay under POST limits.
    p_bib = source_path / "references.bib"
    if p_bib.exists():
        fields += [("filename[]", "references.bib"), ("filecontents[]", p_bib.read_text(encoding="utf-8"))]
    import pymupdf
    for fig in sorted((source_path / "figures").glob("*.pdf")):
        if fig.name in tex_text:
            doc_f = pymupdf.open(str(fig))
            raw = bytearray(doc_f.tobytes(garbage=4, deflate=True, deflate_fonts=True, ascii=True, use_objstms=0))
            for i in range(min(32, len(raw))):
                if raw[i] >= 128:
                    raw[i] = ord("A")
            fields += [("filename[]", fig.name), ("filecontents[]", bytes(raw))]

    boundary = uuid.uuid4().hex
    body = b"".join(
        f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n'.encode("utf-8")
        + (v if isinstance(v, bytes) else v.encode("utf-8"))
        + b"\r\n"
        for k, v in fields
    ) + f"--{boundary}--\r\n".encode("utf-8")

    ca = os.environ.get("SSL_CERT_FILE") or os.environ.get("CURL_CA_BUNDLE")
    ctx = ssl.create_default_context(cafile=ca) if ca else ssl.create_default_context()
    req = urllib.request.Request(
        "https://texlive.net/cgi-bin/latexcgi",
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    with urllib.request.urlopen(req, context=ctx, timeout=120) as resp:
        data = resp.read()
    if data[:5] != b"%PDF-":
        raise RuntimeError(f"LaTeX compilation failed; response:\n{data.decode('utf-8', 'replace')[:1500]}")
    out_path.write_bytes(data)

    try:
        reader = pypdf.PdfReader(str(out_path))
        num_pages = len(reader.pages)
        print(f"COMPILATION SUCCESS! Output PDF: {out_path} ({num_pages} pages)")
        for i, page in enumerate(reader.pages):
            txt = page.extract_text()
            first = txt.splitlines()[0] if txt else "[EMPTY]"
            last = txt.splitlines()[-1] if txt else "[EMPTY]"
            print(f"  Page {i+1}: chars={len(txt)} | '{first[:40]}' ... '{last[:40]}'")
        return num_pages
    except Exception as e:
        print("COMPILATION FAILED or returned non-PDF:", e)
        if os.path.exists(out_path):
            with open(out_path, "rb") as f:
                print(f.read().decode("utf-8", errors="ignore")[:1000])
        return None

if __name__ == "__main__":
    compile_latex()
