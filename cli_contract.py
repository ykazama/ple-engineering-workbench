"""Recognize a single, explicitly described Python output-path argument."""
import re
from pathlib import PurePosixPath


def explicit_output_contract(instruction):
    snippets = re.findall(r"`([^`\n]+)`", instruction)
    scripts = {s for s in snippets if re.fullmatch(r"[\w./-]+\.py", s)}
    if len(scripts) != 1:
        return None
    text = " ".join(instruction.split())
    positions = re.findall(r"sys\.argv\s*\[\s*(\d+)\s*\]", text)
    if set(positions) != {"1"}:
        return None
    pattern = (r"\b(?:write(?:s)?|save(?:s)?|export(?:s)?)\b[^.;]{0,140}?"
               r"\bto\s+`?sys\.argv\s*\[\s*1\s*\]`?\s*"
               r"\(\s*default(?:s to)?\s*[:=]?\s*`([^`]+)`\s*\)")
    destinations = {m.group(1) for m in re.finditer(pattern, text, re.I)}
    if len(destinations) != 1:
        return None
    suffix = PurePosixPath(destinations.pop()).suffix
    if not re.fullmatch(r"\.[a-zA-Z0-9]{1,10}", suffix):
        return None
    return {"script": scripts.pop(), "args": ["{output}"], "suffix": suffix}

def requested_archive(instruction):
    """Find an explicitly requested archive delivery, not an input attachment."""
    text = " ".join(instruction.split())
    matches = re.findall(
        r"(?:write|save|submit|deliver)\s+(?:(?:your|the|final|completed)\s+)*"
        r"(?:deliverable|archive|package|result|output)?\s*(?:to|as|at)?\s*"
        r"`([^`]+\.zip)`", text, re.I)
    absolute = {p for p in matches if PurePosixPath(p).is_absolute()}
    if len(absolute) == 1:
        return absolute.pop()
    unique = set(matches)
    return unique.pop() if len(unique) == 1 else None


def explicitly_required_office_files(instruction):
    """Literal filenames in a Markdown section describing the delivery."""
    names = set()
    in_delivery = False
    for line in instruction.splitlines():
        if line.lstrip().startswith("#"):
            heading = line.strip("# ").casefold()
            in_delivery = any(word in heading for word in
                              ("deliverable", "what to deliver", "submission requirements", "required outputs"))
        elif in_delivery or re.match(r"^\s*(?:\*\*)?\d+[.)]\s+`", line):
            for literal in re.findall(r"`([^`]+)`", line):
                path = PurePosixPath(literal)
                if (re.fullmatch(r"[\w ./()-]+\.(?:xlsx|docx|csv|pdf|dxf|md|json|txt)", literal, re.I)
                    and not path.is_absolute() and ".." not in path.parts):
                    names.add(str(path))
    return sorted(names)

def declared_archive_dirs(instruction):
    """Literal directory names in the project's delivery requirements."""
    folders = set()
    inside = False
    for line in instruction.splitlines():
        if line.lstrip().startswith("#"):
            heading = line.strip("# ").casefold()
            inside = any(word in heading for word in ("deliverable", "what to deliver", "submission requirements", "required outputs"))
        elif inside:
            for relative in re.findall(r"`([\w ./()-]+/)`", line):
                path = PurePosixPath(relative)
                if not path.is_absolute() and ".." not in path.parts:
                    folders.add(str(path))
    return sorted(folders)


def archive_name(name, expected, folders):
    path = PurePosixPath(name)
    if ".." in path.parts or not path.name or "\\" in name:
        raise ValueError("Invalid archive member name")
    exact = [member for member in expected if PurePosixPath(member).name == path.name]
    if len(exact) == 1:
        return exact[0]
    for folder in sorted(folders, key=len, reverse=True):
        parts = PurePosixPath(folder).parts
        for start in range(len(path.parts) - len(parts)):
            if path.parts[start:start + len(parts)] == parts:
                return str(PurePosixPath(*path.parts[start:]))
    if path.is_absolute():
        raise ValueError("Supply a relative archive member name")
    return str(path)


def declared_sheets(instruction):
    """Read explicit sheet-name / column-name Markdown tables in the brief."""
    schemas = {}
    column_index = sheet_index = None
    for line in instruction.splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            column_index = sheet_index = None
            continue
        cells = [c.strip() for c in stripped.strip("|").split("|")]
        labels = [c.strip("`* ").lower() for c in cells]
        if any(v in ("sheet", "sheet name", "worksheet") for v in labels) and any(
                v in ("columns", "column names", "headers") for v in labels):
            sheet_index = next(i for i,v in enumerate(labels) if v in ("sheet","sheet name","worksheet"))
            column_index = next(i for i,v in enumerate(labels) if v in ("columns","column names","headers"))
            continue
        if sheet_index is None or max(sheet_index,column_index) >= len(cells):
            continue
        name = cells[sheet_index].strip("`* ")
        if not name or set(name) <= {"-", ":"}:
            continue
        headers = re.findall(r"`([^`]+)`", cells[column_index])
        if headers and len(headers) == len(set(headers)):
            schemas[name] = headers
    return schemas


def declared_workbooks(instruction):
    """Separate explicitly declared worksheet schemas by their delivery file."""
    files = {}
    entries = list(re.finditer(
        r"(?m)^\s*(?:\*\*)?\d+[.)]\s+`([^`\n]+\.[A-Za-z0-9]+)`", instruction))
    for i, entry in enumerate(entries):
        name = entry.group(1)
        if not name.lower().endswith(".xlsx") or PurePosixPath(name).is_absolute():
            continue
        stop = entries[i+1].start() if i+1 < len(entries) else len(instruction)
        block = instruction[entry.end():stop]
        schema = declared_sheets(block)
        anchors = list(re.finditer(r"(?im)^\s*[*-]\s+`([^`\n]+)`\s*:|"
                                   r"\bsheet\s+`([^`\n]+)`\s*,?\s*columns?\b", block))
        for j, anchor in enumerate(anchors):
            sheet = anchor.group(1) or anchor.group(2)
            end = anchors[j+1].start() if j+1 < len(anchors) else len(block)
            for literal in re.findall(r"`([^`]+)`", block[anchor.end():end]):
                fields = [v.strip() for v in literal.split(",")]
                if len(fields)>1 and all(re.fullmatch(r"[A-Za-z_][\w .()-]*",v) for v in fields):
                    schema.setdefault(sheet, fields)
                    break
        if schema:
            files[name] = schema
    if not files:
        books = [n for n in explicitly_required_office_files(instruction) if n.lower().endswith(".xlsx")]
        tables = declared_sheets(instruction)
        if len(books) == 1 and tables:
            files[books[0]] = tables
    return files
