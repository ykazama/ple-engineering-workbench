"""Preserve observations and check the actual work product during a task."""
import csv
from collections import deque
from dataclasses import dataclass
from io import BytesIO, StringIO
import json
from pathlib import PurePosixPath
import re

from docx import Document
from openpyxl import load_workbook

from cli_contract import archive_name
from office_tools import make_package
from package_builder import unpack_checked


def shorten(text, limit):
    if len(text) <= limit:
        return text
    mid = (limit - 10) // 2
    return text[:mid] + "\n[...]\n" + text[-mid:]


class Observations:
    """Keep a bounded set of source excerpts with the originating requests."""

    def __init__(self):
        self.inventory = ""
        self.samples = deque(maxlen=40)
        self.reads = 0
        self.duplicate_reads = 0

    def add(self, name, args, result):
        if not isinstance(args, dict) or not isinstance(result, str) or not result.strip():
            return
        if name in {"mcp_find", "write_file", "edit_file", "package_deliverables"}:
            return
        if result.startswith(("error:", "Saved ", "Updated ")) or name.startswith(("write_", "fill_")):
            return
        if name == "bash":
            origin = str(args.get("command", ""))[:220]
        else:
            origin = json.dumps(args, ensure_ascii=False, sort_keys=True)[:480]
        entry = f"{name} {origin}\n{shorten(result, 2850)}"
        self.reads += 1
        if entry in self.samples:
            self.duplicate_reads += 1
            return
        self.samples.append(entry)

    def snapshot(self):
        # Extracts stay verbatim, including locations, even after model compaction.
        items = list(self.samples)
        limit = min(2850, 47000 // max(len(items), 1))
        return "\n\n".join([self.inventory, *(shorten(item, limit) for item in items)])


def review_workbook(payload, schema):
    findings = []
    book = load_workbook(BytesIO(payload), read_only=True)
    try:
        for sheet in schema:
            if sheet not in book.sheetnames:
                findings.append(f"missing sheet {sheet}")
        for sheet in book.worksheets:
            if sheet.title not in schema and schema:
                continue
            rows = sheet.iter_rows(max_row=min(sheet.max_row or 150, 150),
                                   max_col=min(sheet.max_column or 120, 120))
            header = [c.value for c in next(rows, ())]
            missing = [c for c in schema.get(sheet.title, []) if c not in header]
            if missing:
                findings.append(f"{sheet.title} missing headers {missing[:10]}")
            has_record = False
            for row in rows:
                values = [c for c in row if c.value is not None]
                if values:
                    has_record = True
                for cell in values:
                    if cell.data_type == "e" or (cell.data_type == "f" and "#REF!" in str(cell.value)):
                        findings.append(f"{sheet.title}!{cell.coordinate} spreadsheet error")
                        break
                if len(findings) > 15:
                    break
            if not has_record and sheet.title in schema:
                findings.append(f"{sheet.title} has no data rows in the first 150 rows")
    finally:
        book.close()
    return findings


def review_member(name, payload, schemas):
    """Return targeted feedback. A structural check cannot certify design safety."""
    ext = PurePosixPath(name).suffix.lower()
    if not payload:
        return ["empty member"]
    if ext == ".xlsx":
        return review_workbook(payload, schemas.get(name, {}))
    if ext == ".json":
        data = json.loads(payload.decode("utf-8-sig"))
        return ["empty JSON structure"] if data in (None, {}, []) else []
    if ext == ".csv":
        reader = csv.reader(StringIO(payload.decode("utf-8-sig")))
        header = next(reader, None)
        if not header or not any(header):
            return ["missing CSV headers"]
        if not next(reader, None):
            return ["CSV has no records"]
    if ext == ".docx":
        doc = Document(BytesIO(payload))
        paragraphs = [p.text for p in doc.paragraphs]
        paragraphs.extend(cell.text for table in doc.tables for row in table.rows[:100] for cell in row.cells)
        body = "\n".join(paragraphs)
        if not body.strip() and not doc.inline_shapes:
            return ["no text or drawing"]
        markers = re.findall(r"\{\{[^{}\n]{1,55}\}\}|\b(?:TODO|PLACEHOLDER)\b", body, re.I)
        if markers:
            return [f"check potential blanks {markers[:4]}"]
    return []


@dataclass
class PackageReview:
    members: dict
    missing: list
    warnings: dict

    @property
    def complete(self):
        return bool(self.members) and not self.missing and not self.warnings

    def report(self):
        summary = [f"On disk: {len(self.members)} members {list(self.members)[:24]}"]
        if self.missing:
            summary.append(f"Missing requested paths: {self.missing[:18]}")
        for name, notes in list(self.warnings.items())[:10]:
            summary.append(f"{name}: {'; '.join(notes[:4])}")
        return shorten("\n".join(summary), 2300)


def inspect_members(members, expected, schemas):
    missing = sorted((set(expected) | set(schemas)) - set(members))
    warnings = {}
    for name, payload in members.items():
        try:
            issues = review_member(name, payload, schemas)
        except Exception as exc:
            issues = [f"cannot parse {type(exc).__name__}: {str(exc)[:200]}"]
        if issues:
            warnings[name] = issues
    return PackageReview(members, missing, warnings)


def combine_generated(previous, generated, expected, folders, schemas):
    """Only repair missing or flagged members. Never discard unrelated valid work."""
    before = inspect_members(previous, expected, schemas)
    combined = dict(previous)
    names = set()
    for name, data in generated.items():
        normalized = archive_name(name, expected, folders)
        if normalized.casefold() in names:
            raise ValueError("Conflicting generated paths " + normalized)
        names.add(normalized.casefold())
        if normalized in previous and normalized not in before.warnings:
            continue
        if normalized in previous and review_member(normalized, data, schemas):
            continue
        combined[normalized] = data
    if len({n.casefold() for n in combined}) != len(combined):
        raise ValueError("Conflicting case in archive member paths")
    package = make_package(combined.items())
    return package, inspect_members(unpack_checked(package), expected, schemas)


def prefer_checkpoint(current, checkpoint, expected, schemas):
    """Restore when a later delivery lost verified, explicitly requested work."""
    required = set(expected) | set(schemas)
    if not required:
        return False
    prior = inspect_members(unpack_checked(checkpoint), expected, schemas)
    latest = inspect_members(unpack_checked(current), expected, schemas)
    good_before = required.intersection(prior.members) - prior.warnings.keys()
    good_after = required.intersection(latest.members) - latest.warnings.keys()
    return good_after < good_before
