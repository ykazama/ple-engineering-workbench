"""Author the contents of each expressly requested artifact; file names come from the brief."""
from io import BytesIO
import json
from pathlib import PurePosixPath

from office_tools import make_document, make_report, make_workbook, validate_member_bytes
from drawing_tools import make_drawing


def request_shape(member):
    return {
        ".xlsx": '{"sheets":[{"name":"sheet name","rows":[["column names"],["data"]]}]}',
        ".dxf": '{"unit":"ft|in|m|mm","entities":[{"kind":"line|polyline|circle|text",'
                '"layer":"specified layer","points":[[0,0],[1,1]]}]} '
                '(use the actual coordinates, including radius for circles or text and height for labels)',
        ".docx": '{"title":"document title","sections":[{"heading":"heading","paragraphs":["content"]}]}',
        ".pdf": '{"title":"report title","sections":[{"heading":"heading","paragraphs":["content"]}]}',
        ".md": '{"text":"complete Markdown content"}',
        ".txt": '{"text":"complete text content"}',
        ".csv": '{"text":"complete CSV, including header"}',
        ".json": '{"data":"the requested JSON value in its requested structure"}',
    }.get(PurePosixPath(member).suffix.lower())


def render(member, content, schema):
    ext = PurePosixPath(member).suffix.lower()
    if ext == ".xlsx":
        sheets = content["sheets"]
        if schema:
            # Validate named columns against the brief while retaining the agent's values.
            from openpyxl import load_workbook
            data = make_workbook(sheets)
            wb = load_workbook(BytesIO(data), read_only=True)
            try:
                for name, columns in schema.items():
                    if name not in wb.sheetnames:
                        raise ValueError(f"Missing sheet {name}")
                    row = next(wb[name].values, ())
                    if not set(columns).issubset(row):
                        raise ValueError(f"Use these columns for {name}: {columns}")
            finally:
                wb.close()
            return data
        return make_workbook(sheets)
    if ext == ".dxf":
        return make_drawing(content.get("unit"), content["entities"])
    if ext == ".pdf":
        return make_report(content["title"], content["sections"])
    if ext == ".docx":
        return make_document(content["title"], content["sections"])
    if ext == ".json":
        return json.dumps(content["data"], ensure_ascii=False).encode()
    value = content["text"]
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Provide substantive text")
    data = value.encode()
    validate_member_bytes(member, data)
    return data
