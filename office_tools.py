"""Create real Office files from content supplied by the engineering agent."""
from io import BytesIO
import re
from xml.sax.saxutils import escape
from pathlib import PurePosixPath
from zipfile import ZipFile, ZIP_DEFLATED

from docx import Document
from openpyxl import Workbook, load_workbook


def workbook_overview(workbook):
    """Locate promising header rows and their adjacent data without assuming a schema."""
    profile = []
    for sheet in workbook.worksheets[:20]:
        sample = []
        for cells in sheet.iter_rows(max_row=min(sheet.max_row or 24, 24),
                                     max_col=min(sheet.max_column or 30, 30)):
            row = [cell for cell in cells if cell.value is not None and str(cell.value).strip()]
            if not row:
                continue
            strings = sum(cell.data_type == "s" for cell in row)
            sample.append((strings, len(row), row))
        details = {"sheet":sheet.title, "rows":sheet.max_row, "columns":sheet.max_column}
        if sample:
            header = max(range(len(sample)), key=lambda index: sample[index][:2])
            details["possible_header"] = {
                c.coordinate:str(c.value)[:70] for c in sample[header][2][:18]}
            if header + 1 < len(sample):
                details["example"] = {
                    c.coordinate:str(c.value)[:80] for c in sample[header+1][2][:8]}
        profile.append(details)
    return {"profiles":profile, "more_sheets":workbook.sheetnames[len(profile):],
            "sampling":"First 24 rows and 30 columns only. Confirm headers against source sheets."}


def inspect_workbook(data, sheet=None, start_row=1, count=12, query=None, overview=False):
    wb = load_workbook(BytesIO(data), read_only=True, data_only=False)
    try:
        if overview and not query and not sheet:
            return workbook_overview(wb)
        if sheet and sheet not in wb.sheetnames:
            raise ValueError(f"Unknown sheet {sheet}; available: {wb.sheetnames}")
        if query and str(query).strip():
            term = str(query).strip().casefold()
            matches = []
            examined = 0
            limit = max(1, min(40, int(count)))
            for ws in ([wb[sheet]] if sheet else wb.worksheets):
                for cells in ws.iter_rows(min_row=max(1, int(start_row)), max_col=min(100, ws.max_column or 100)):
                    examined += len(cells)
                    if any(cell.value is not None and term in str(cell.value).casefold() for cell in cells):
                        values = {cell.coordinate: str(cell.value)[:300] for cell in cells if cell.value is not None}
                        matches.append({"sheet":ws.title, "cells":values})
                    if len(matches) >= limit or examined >= 100000:
                        return {"matches":matches, "partial":True, "examined_cells":examined}
            return {"matches":matches, "partial":False, "examined_cells":examined}
        ws = wb[sheet] if sheet else wb.active
        first = max(1, int(start_row))
        count = max(1, min(40, int(count)))
        rows = []
        for index, cells in enumerate(ws.iter_rows(min_row=first, max_row=first + count - 1,
                                                  max_col=min(30, ws.max_column or 30)), first):
            values = {cell.coordinate: str(cell.value)[:300] for cell in cells if cell.value is not None}
            if values:
                rows.append(values)
        return {"sheets":wb.sheetnames, "sheet":ws.title, "rows":rows}
    finally:
        wb.close()


def make_workbook(sheets, previous=None):
    if not sheets:
        raise ValueError("Supply a sheet with a name and rows")
    wb = load_workbook(BytesIO(previous)) if previous else Workbook()
    if not previous:
        wb.remove(wb.active)
    updated = set()
    for sheet in sheets:
        name = sheet["name"]
        if not name or len(name) > 31 or name.casefold() in updated:
            raise ValueError("Sheet names must be unique and contain at most 31 characters")
        if not sheet["rows"]:
            raise ValueError("Supply rows for " + name)
        updated.add(name.casefold())
        if name in wb.sheetnames:
            position = wb.sheetnames.index(name)
            del wb[name]
            ws = wb.create_sheet(name, position)
        else:
            ws = wb.create_sheet(name)
        rows = sheet["rows"]
        if all(isinstance(row, dict) for row in rows):
            columns = list(dict.fromkeys(key for row in rows for key in row))
            if not columns:
                raise ValueError("Record rows must contain named fields")
            ws.append(columns)
            for row in rows:
                ws.append([row.get(key) for key in columns])
        else:
            for row in rows:
                if not isinstance(row, list):
                    raise ValueError("Use row arrays consistently, or give each row named fields")
                ws.append(row)
    stream = BytesIO()
    wb.save(stream)
    return stream.getvalue()


def fill_workbook(source, changes):
    if not changes:
        raise ValueError("Provide at least one cell update")
    wb = load_workbook(BytesIO(source))
    for change in changes:
        name = change["sheet"]
        if name not in wb.sheetnames:
            raise ValueError(f"Unknown sheet {name}; existing sheets: {wb.sheetnames}")
        cell = change["cell"]
        ws = wb[name]
        ws[cell].value = change["value"]
    stream = BytesIO()
    wb.save(stream)
    return stream.getvalue()


def make_document(title, sections):
    if not sections:
        raise ValueError("Supply the document content")
    doc = Document()
    if title:
        doc.add_heading(title, 0)
    for section in sections:
        if section.get("heading"):
            doc.add_heading(section["heading"], 1)
        paragraphs = section["paragraphs"]
        if isinstance(paragraphs, str):
            paragraphs = [part.strip() for part in paragraphs.splitlines() if part.strip()]
        if not paragraphs or not all(isinstance(part, str) for part in paragraphs):
            raise ValueError("A document section needs a list of text paragraphs")
        for paragraph in paragraphs:
            doc.add_paragraph(paragraph)
    stream = BytesIO()
    doc.save(stream)
    return stream.getvalue()


def fill_document(source, changes):
    """Apply anchored substitutions across Word runs, including table cells."""
    doc = Document(BytesIO(source))
    paragraphs = list(doc.paragraphs)
    cells_seen = set()
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell._tc not in cells_seen:
                    paragraphs.extend(cell.paragraphs)
                    cells_seen.add(cell._tc)
    if not changes:
        raise ValueError("Supply at least one revision")
    count = 0
    for change in changes:
        old, new = change["find"], change["replace"]
        if not old or not isinstance(new,str) or old == new:
            raise ValueError("A substitution needs a nonempty anchor and different replacement text")
        selected = []
        for paragraph in paragraphs:
            runs = paragraph.runs
            text = "".join(run.text for run in runs)
            hits = list(re.finditer(re.escape(old), text))
            if hits:
                selected.append((runs,hits))
        total = sum(len(hits) for _,hits in selected)
        if not total or (total > 1 and not change.get("all_occurrences")):
            raise ValueError(f"Found {total} occurrences of {old[:80]!r}. Choose a unique anchor or explicitly request all occurrences.")
        for runs, hits in selected:
            starts = []
            offset = 0
            for run in runs:
                starts.append(offset)
                offset += len(run.text)
            for hit in reversed(hits):
                for run, start in zip(runs, starts):
                    if start >= hit.end() or start + len(run.text) <= hit.start() or not run.text:
                        continue
                    if run._r.xpath(".//w:drawing | .//w:object | .//w:fldChar | .//w:instrText"):
                        raise ValueError("The selected text shares a run with an embedded object or field")
                    before = run.text[:max(0,hit.start()-start)]
                    after = run.text[hit.end()-start:]
                    run.text = before + (new if start <= hit.start() else "") + after
        count += total
    stream = BytesIO()
    doc.save(stream)
    data = stream.getvalue()
    Document(BytesIO(data))
    return data, count


def make_specification(number, title, general, products, execution):
    """Format agent-authored clauses in a three-part construction specification."""
    number = number.strip()
    if not re.fullmatch(r"\d{2}(?:[ .-]?\d{2}){2}(?:[.]\d{2})?", number):
        raise ValueError("Use the section identifier from the project documentation")
    if not title.strip():
        raise ValueError("Supply the project section title")
    doc = Document()
    doc.add_paragraph(f"SECTION {number} - {title.strip()}", style="Title")
    for i, (heading, body) in enumerate((("GENERAL", general), ("PRODUCTS", products),
                                        ("EXECUTION", execution)), 1):
        paragraphs = [p.strip() for p in body.splitlines() if p.strip()]
        if not paragraphs:
            raise ValueError(f"Supply requirements or explain nonapplicability for {heading}")
        doc.add_heading(f"PART {i} - {heading}", level=1)
        for paragraph in paragraphs:
            doc.add_paragraph(paragraph)
    stream = BytesIO()
    doc.save(stream)
    return stream.getvalue()


def validate_member_bytes(name, data):
    suffix = PurePosixPath(name).suffix.lower()
    if suffix in (".md", ".txt", ".csv", ".json"):
        if data.startswith(b"PK") or b"\0" in data:
            raise ValueError(f"{name}: binary data supplied for a text file")
        data.decode("utf-8-sig")
    elif suffix == ".pdf":
        from pypdf import PdfReader
        if not PdfReader(BytesIO(data)).pages:
            raise ValueError(f"{name}: empty PDF")
    elif suffix == ".dxf":
        from io import StringIO
        import ezdxf
        drawing = ezdxf.read(StringIO(data.decode("utf-8-sig")))
        if not len(drawing.modelspace()):
            raise ValueError(f"{name}: no modelspace entities")
    elif not suffix and data.startswith(b"PK"):
        raise ValueError(f"{name}: a binary archive or Office file must keep its requested filename")


def make_package(members):
    stream = BytesIO()
    seen = set()
    with ZipFile(stream, "w", compression=ZIP_DEFLATED) as archive:
        for name, data in members:
            path = PurePosixPath(name)
            if path.is_absolute() or ".." in path.parts or not path.name or "\\" in name:
                raise ValueError("Use relative archive member names without parent traversal")
            if str(path) in seen or not data:
                raise ValueError("Duplicate or empty member: " + name)
            seen.add(str(path))
            validate_member_bytes(name, data)
            if path.suffix.lower() == ".xlsx":
                wb = load_workbook(BytesIO(data), read_only=True)
                wb.close()
            elif path.suffix.lower() == ".docx":
                Document(BytesIO(data))
            archive.writestr(str(path), data)
    if not seen:
        raise ValueError("Supply at least one archive member")
    return stream.getvalue()


def make_report(title, sections):
    """Render the agent's text and calculations as a searchable PDF."""
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
    from pypdf import PdfReader

    if not sections or not title.strip():
        raise ValueError("Provide the report title and at least one section")
    styles = getSampleStyleSheet()
    story = [Paragraph(escape(title), styles["Title"])]
    for section in sections:
        if section.get("heading"):
            story.append(Paragraph(escape(section["heading"]), styles["Heading2"]))
        paragraphs = section.get("paragraphs", [])
        if isinstance(paragraphs, str):
            paragraphs = [p for p in paragraphs.splitlines() if p.strip()]
        if not paragraphs:
            raise ValueError("Each section needs its substantive content")
        for paragraph in paragraphs:
            story.extend([Paragraph(escape(str(paragraph)).replace("\n", "<br/>"),
                                    styles["BodyText"]), Spacer(1, 5)])
    stream = BytesIO()
    SimpleDocTemplate(stream, pagesize=A4, title=title).build(story)
    data = stream.getvalue()
    if not PdfReader(BytesIO(data)).pages:
        raise ValueError("Generated PDF has no readable pages")
    return data

def check_archive(raw, expected_members=(), workbook_schemas=None):
    """Reopen the ZIP and embedded Office files before declaring delivery."""
    with ZipFile(BytesIO(raw)) as archive:
        items = [i for i in archive.infolist() if not i.is_dir()]
        missing = sorted(set(expected_members) - {i.filename for i in items})
        if missing:
            raise ValueError("Missing explicitly requested archive members: " + ", ".join(missing))
        if not items:
            raise ValueError("Archive contains no files")
        if sum(i.file_size for i in items) > 128 * 1024 * 1024:
            raise ValueError("Archive exceeds the bounded verification size")
        for item in items:
            suffix = PurePosixPath(item.filename).suffix.lower()
            if not item.file_size:
                raise ValueError("Empty member: " + item.filename)
            if suffix in (".docx", ".xlsx"):
                try:
                    data = BytesIO(archive.read(item))
                    if suffix == ".docx":
                        Document(data)
                    else:
                        wb = load_workbook(data, read_only=True)
                        try:
                            workbook_schema = (workbook_schemas or {}).get(item.filename)
                            if workbook_schema:
                                for sheet, headers in workbook_schema.items():
                                    if sheet not in wb.sheetnames:
                                        raise ValueError(f"Missing declared worksheet: {sheet}")
                                    first_row = next(wb[sheet].values, ())
                                    missing_columns = [h for h in headers if h not in first_row]
                                    if missing_columns:
                                        raise ValueError(f"{sheet}: missing declared headers {missing_columns}")
                        finally:
                            wb.close()
                except Exception as error:
                    raise ValueError(f"{item.filename}: {type(error).__name__}: {str(error)[:300]}") from error
    return len(items)


def append_required_records(schemas, prior, sheet, records):
    """Write authored records using only column names declared by the project."""
    if sheet not in schemas:
        raise ValueError(f"Choose one of the declared sheets: {list(schemas)}")
    if not records:
        raise ValueError("Supply source-backed records")
    headers = schemas[sheet]
    rows = []
    for record in records:
        if not isinstance(record, dict):
            raise ValueError("Each record must be a mapping of column name to value")
        extra = set(record) - set(headers)
        if extra or not any(record.get(h) is not None and record.get(h) != "" for h in headers):
            raise ValueError(f"For {sheet}, use the declared fields {headers}; unexpected: {sorted(extra)}")
        rows.append([record.get(h) for h in headers])
    wb = load_workbook(BytesIO(prior)) if prior else Workbook()
    if not prior:
        wb.remove(wb.active)
    for name, columns in schemas.items():
        if name not in wb.sheetnames:
            wb.create_sheet(name).append(columns)
        elif list(next(wb[name].values))[:len(columns)] != columns:
            raise ValueError(f"Conflicting headers on {name}; inspect the current workbook before editing")
    for row in rows:
        wb[sheet].append(row)
    stream = BytesIO()
    wb.save(stream)
    return stream.getvalue()
