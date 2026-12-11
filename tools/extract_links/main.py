import pymupdf
from docx import Document
from docx.opc.constants import RELATIONSHIP_TYPE as RT
import openpyxl
import csv
import io
import re

def pdf_links(uploaded_file):
    doc = pymupdf.open(stream=uploaded_file.read(), filetype="pdf")
    extracted = []

    try:
        for page_num, page in enumerate(doc, start=1):
            for idx, link in enumerate(page.get_links(), start=1):
                url = link.get("uri")
                if not url:
                    continue
                rect = link.get("from")
                label = page.get_textbox(rect).strip() if rect else ""
                extracted.append({
                    "page": page_num,
                    "index": idx,
                    "label": label or url,
                    "url": url.strip(),
                })
    finally:
        doc.close()

    return extracted



def docx_links(uploaded_file):
    doc = Document(uploaded_file)
    extracted = []
    idx = 0

    # 1. Clickable hyperlinks in document body & tables
    for part in [doc.part] + [tbl._tc.getroottree().getroot() for tbl in doc.tables if False]:
        pass

    for rel_id, rel in doc.part.rels.items():
        if rel.reltype == RT.HYPERLINK and rel.target_ref:
            idx += 1
            url = rel.target_ref.strip()
            label = _find_hyperlink_label(doc, rel_id)
            extracted.append({
                "section": "body",
                "index": idx,
                "label": label or url,
                "url": url,
            })

    # Also check headers and footers
    for sec_num, section in enumerate(doc.sections, start=1):
        for hf_name, hf in [("header", section.header), ("footer", section.footer)]:
            for rel_id, rel in hf.part.rels.items():
                if rel.reltype == RT.HYPERLINK and rel.target_ref:
                    idx += 1
                    url = rel.target_ref.strip()
                    extracted.append({
                        "section": f"section-{sec_num}-{hf_name}",
                        "index": idx,
                        "label": url,
                        "url": url,
                    })

    return extracted


def _find_hyperlink_label(doc, target_rel_id):
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
          "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
    for hl in doc.element.body.findall(".//w:hyperlink", ns):
        rid = hl.get(f"{{{ns['r']}}}id")
        if rid == target_rel_id:
            text = "".join(t.text or "" for t in hl.findall(".//w:t", ns)).strip()
            if text:
                return text
    return ""




def xlsx_links(uploaded_file):
    wb = openpyxl.load_workbook(uploaded_file, data_only=False)
    extracted = []
    idx = 0

    try:
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            for row in ws.iter_rows():
                for cell in row:
                    hl = cell.hyperlink
                    if hl and hl.target:
                        idx += 1
                        url = hl.target.strip()
                        label = str(hl.display or cell.value or "").strip()
                        extracted.append({
                            "page": sheet_name,
                            "index": idx,
                            "label": label or url,
                            "url": url,
                        })
    finally:
        wb.close()

    return extracted



URL_RE = re.compile(r"https?://[^\s<>\"')]+", re.IGNORECASE)
MD_LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^\s)]+)\)")


def csv_links(uploaded_file):
    raw = uploaded_file.read()
    text = raw.decode("utf-8-sig", errors="replace") if isinstance(raw, bytes) else str(raw)
    reader = csv.reader(io.StringIO(text))

    extracted = []
    idx = 0

    for row in reader:
        for cell in row:
            if not cell:
                continue
            cell_str = cell.strip()

            for label, url in MD_LINK_RE.findall(cell_str):
                idx += 1
                extracted.append({
                    "index": idx,
                    "label": label.strip() or url.strip(),
                    "url": url.strip().rstrip(".,;:!?)"),
                })

            for match in URL_RE.findall(cell_str):
                url = match.rstrip(".,;:!?)")
                idx += 1
                extracted.append({
                    "index": idx,
                    "label": cell_str,
                    "url": url,
                })

    return extracted



URL_RE = re.compile(r"https?://[^\s<>\"')]+", re.IGNORECASE)
MD_LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^\s)]+)\)")


def txt_md_links(uploaded_file):
    raw = uploaded_file.read()
    text = raw.decode("utf-8-sig", errors="replace") if isinstance(raw, bytes) else str(raw)

    extracted = []
    idx = 0

    for line in text.splitlines():
        line_str = line.strip()
        if not line_str:
            continue

        for label, url in MD_LINK_RE.findall(line_str):
            idx += 1
            extracted.append({
                "index": idx,
                "label": label.strip() or url.strip(),
                "url": url.strip().rstrip(".,;:!?)"),
            })

        for match in URL_RE.findall(line_str):
            url = match.rstrip(".,;:!?)")
            idx += 1
            extracted.append({
                "index": idx,
                "label": line_str,
                "url": url,
            })

    return extracted