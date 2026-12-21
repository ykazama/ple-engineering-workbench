"""Read sheet coordinates and overlay model-authored vector revisions on a PDF."""
from collections import defaultdict
from io import BytesIO
from math import isfinite

from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen.canvas import Canvas


def sheet_geometry(page):
    box = page.cropbox
    return dict(width=float(box.width), height=float(box.height),
                left=float(box.left), bottom=float(box.bottom), rotation=page.rotation,
                points_per_unit=float(page.user_unit))


def inspect_sheet(data, number, query=None):
    reader = PdfReader(BytesIO(data))
    if not 1 <= number <= len(reader.pages):
        raise ValueError(f"Choose a page in 1..{len(reader.pages)}")
    page = reader.pages[number - 1]
    matches = []
    box = sheet_geometry(page)

    def visitor(text, cm, tm, font, size):
        text = text.strip()
        if not text or (query and query.casefold() not in text.casefold()):
            return
        x, y = tm[4], tm[5]
        matches.append(dict(text=text[:240], x=round(cm[0]*x + cm[2]*y + cm[4] - box["left"], 2),
                            y=round(cm[1]*x + cm[3]*y + cm[5] - box["bottom"], 2)))

    page.extract_text(visitor_text=visitor)
    return dict(pages=len(reader.pages), geometry=box, matches=matches[:50], matches_found=len(matches))


def revise_sheets(data, marks):
    reader = PdfReader(BytesIO(data))
    writer = PdfWriter(clone_from=reader)
    by_page = defaultdict(list)
    if not marks:
        raise ValueError("Supply the revisions required by the project")
    for mark in marks:
        number = mark["page"]
        if type(number) is not int or not 1 <= number <= len(reader.pages):
            raise ValueError("Invalid 1-based page number")
        by_page[number].append(mark)

    for number, edits in by_page.items():
        page = writer.pages[number-1]
        box = sheet_geometry(page)
        overlay = BytesIO()
        canvas = Canvas(overlay, pagesize=(box["width"], box["height"]))
        canvas.setStrokeColorRGB(.70, .10, .06)
        canvas.setFillColorRGB(.70, .10, .06)
        for mark in edits:
            points = mark["points"]
            for point in points:
                if len(point) != 2 or not all(isfinite(v) and 0 <= v <= stop
                    for v, stop in zip(point, (box["width"], box["height"]))):
                    raise ValueError("Use finite coordinates inside the page crop box")
            kind = mark["kind"]
            if kind == "label" and len(points) == 1:
                size = float(mark.get("font_size", 10))
                if not isfinite(size) or size <= 0 or not mark.get("text","").strip():
                    raise ValueError("A label needs its revision text and a positive font size")
                canvas.setFont("Helvetica", size)
                canvas.drawString(*points[0], mark["text"])
            elif kind == "polyline" and len(points) >= 2:
                path = canvas.beginPath()
                path.moveTo(*points[0])
                for point in points[1:]:
                    path.lineTo(*point)
                canvas.drawPath(path)
            else:
                raise ValueError("A label needs one point; a polyline needs at least two")
        canvas.save()
        stamp = PdfReader(BytesIO(overlay.getvalue())).pages[0]
        page.merge_translated_page(stamp, box["left"], box["bottom"], expand=False)

    output = BytesIO()
    writer.write(output)
    result = output.getvalue()
    if len(PdfReader(BytesIO(result)).pages) != len(reader.pages):
        raise ValueError("PDF page count changed")
    return result
