"""Replay a declared Python CLI inside the task container with a fresh output."""
import csv
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zipfile


def overlapping_boxes(model):
    """Find positive-volume overlap of confirmed axis-aligned rectangular solids."""
    import ifcopenshell.geom
    import ifcopenshell.util.shape
    import numpy as np
    settings = ifcopenshell.geom.settings()
    settings.set(settings.USE_WORLD_COORDS, True)
    boxes = []
    for element in model.by_type("IfcElement"):
        if not element.Representation:
            continue
        try:
            shape = ifcopenshell.geom.create_shape(settings, element)
            vertices = np.asarray(shape.geometry.verts).reshape(-1, 3)
            lo, hi = vertices.min(axis=0), vertices.max(axis=0)
            extent = hi - lo
            if np.min(extent) <= 1e-6:
                continue
            near_low = np.isclose(vertices, lo, atol=1e-6, rtol=0)
            near_high = np.isclose(vertices, hi, atol=1e-6, rtol=0)
            if not (near_low | near_high).all() or len(set(map(tuple, near_high))) != 8:
                continue
            volume = abs(ifcopenshell.util.shape.get_volume(shape.geometry))
            if not np.isclose(volume, np.prod(extent), rtol=1e-5, atol=1e-10):
                continue
            boxes.append((lo, hi, str(element.Name or element.GlobalId), element.is_a()))
        except (ValueError, RuntimeError):
            continue
    boxes.sort(key=lambda b: float(b[0][0]))
    clashes = []
    for i, (low, high, name, kind) in enumerate(boxes):
        for other_low, other_high, other, other_kind in boxes[i+1:]:
            if other_low[0] >= high[0] - 1e-6:
                break
            overlap = np.minimum(high, other_high) - np.maximum(low, other_low)
            if np.min(overlap) > 1e-6:
                clashes.append({"a":name, "a_type":kind, "b":other, "b_type":other_kind,
                                "overlap_m":overlap.round(4).tolist()})
    return {"checked_boxes":len(boxes),"overlap_count":len(clashes),"examples":clashes[:6]}


def verify(path, check_clearance=False):
    if not path.is_file() or path.stat().st_size == 0:
        raise ValueError("The program produced no nonempty file at the supplied destination")
    kind = path.suffix.lower()
    if kind == ".ifc":
        import ifcopenshell
        model = ifcopenshell.open(str(path))
        if not next(iter(model), None):
            raise ValueError("The IFC model contains no entities")
        if check_clearance:
            return overlapping_boxes(model)
    elif kind == ".json":
        json.loads(path.read_text(encoding="utf-8"))
    elif kind in (".xlsx", ".docx", ".pptx"):
        with zipfile.ZipFile(path) as archive:
            if "[Content_Types].xml" not in archive.namelist() or archive.testzip():
                raise ValueError("Invalid Office document")
    elif kind == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as stream:
            if not next(csv.reader(stream), []):
                raise ValueError("Empty CSV")
    elif kind == ".pdf":
        if not path.read_bytes()[:1024].lstrip().startswith(b"%PDF-"):
            raise ValueError("Missing PDF header")


def check(spec):
    root = Path.cwd().resolve()
    script = (root / spec["script"]).resolve()
    if not script.is_relative_to(root) or script.suffix != ".py" or not script.is_file():
        raise ValueError("Requested Python deliverable is missing under the task work directory")
    suffix = spec["suffix"]
    if not re.fullmatch(r"\.[A-Za-z0-9]{1,10}", suffix):
        raise ValueError("Invalid output file extension")
    args = spec["args"]
    if not isinstance(args, list) or args.count("{output}") != 1 or not all(isinstance(a, str) for a in args):
        raise ValueError("The declared invocation must provide one output path")
    with tempfile.TemporaryDirectory() as temp:
        out = Path(temp) / ("result" + suffix)
        argv = [str(out) if a == "{output}" else a for a in args]
        with tempfile.TemporaryFile() as log:
            proc = subprocess.run([sys.executable, str(script), *argv], cwd=root,
                                  stdout=log, stderr=subprocess.STDOUT, timeout=55)
            if proc.returncode:
                log.seek(max(0, log.tell() - 1400))
                raise ValueError(f"Exit {proc.returncode}: " + log.read().decode(errors="replace"))
        report = verify(out, spec.get("check_clearance") is True)
        if report is not None:
            print("GEOMETRY_CHECK " + json.dumps(report))
        return f"Output reopened successfully ({out.stat().st_size} bytes). Engineering score unmeasured."


if __name__ == "__main__":
    try:
        print(check(json.loads(sys.argv[1])))
    except Exception as error:
        print(f"Runtime output check failed: {type(error).__name__}: {error}")
        sys.exit(1)
