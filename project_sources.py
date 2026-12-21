"""Compact reading aids for source documents in the assigned workspace."""
from io import BytesIO
from pathlib import PurePosixPath

from docx import Document
from pypdf import PdfReader


INVENTORY = """python3 - <<'PLE_FILES'
import os
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree

root = Path.cwd()
if root == Path("/"):
    raise SystemExit
count = 0
for folder, dirs, files in os.walk(root):
    dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d != "__pycache__")
    for name in sorted(files):
        path = Path(folder) / name
        if name.startswith(".") or path.is_symlink() or not path.is_file():
            continue
        count += 1
        if count > 140:
            print("Additional files omitted; use a targeted search.")
            raise SystemExit
        detail = ""
        if path.suffix.lower() in (".xlsx", ".xlsm"):
            try:
                with ZipFile(path) as workbook:
                    header = workbook.getinfo("xl/workbook.xml")
                    if header.file_size < 2000000:
                        tree = ElementTree.fromstring(workbook.read(header))
                        names = [s.get("name", "") for s in tree.iterfind(".//{*}sheet")]
                        detail = " | sheets: " + ", ".join(names)[:350]
            except Exception:
                detail = " | sheet index unavailable"
        print(str(path.relative_to(root)) + " (" + str(path.stat().st_size) + " bytes)" + detail)
PLE_FILES"""


def text_blocks(data, suffix):
    if suffix == ".pdf":
        pdf = PdfReader(BytesIO(data))
        for index, page in enumerate(pdf.pages, 1):
            yield f"page {index}", page.extract_text() or ""
    elif suffix == ".docx":
        doc = Document(BytesIO(data))
        for index, paragraph in enumerate(doc.paragraphs, 1):
            yield f"paragraph {index}", paragraph.text
        for number, table in enumerate(doc.tables, 1):
            for row, cells in enumerate(table.rows, 1):
                yield f"table {number} row {row}", " | ".join(cell.text for cell in cells.cells)
    else:
        if b"\0" in data[:8192]:
            raise ValueError("Use a reader for the file's binary format")
        for index, line in enumerate(data.decode("utf-8-sig", errors="replace").splitlines(), 1):
            yield f"line {index}", line


def excerpts(data, path, terms, limit=6000):
    """Show source locations and a bounded window around each match."""
    terms = [word.strip().casefold() for word in terms if word.strip()]
    results = []
    remaining = limit
    for location, text in text_blocks(data, PurePosixPath(path).suffix.lower()):
        text = " ".join(text.split())
        if not text:
            continue
        if not terms:
            chunks = [text]
        else:
            lower = text.casefold()
            starts = sorted({max(0, lower.index(term) - 160) for term in terms if term in lower})
            chunks = [text[start:start+540] for start in starts]
        for chunk in chunks:
            line = f"{location}: {chunk}"
            results.append(line[:remaining])
            remaining -= len(line) + 1
            if remaining <= 0:
                results.append("[excerpt limit reached]")
                return "\n".join(results)
    return "\n".join(results) or "No matching extractable text; check scanned pages visually."
