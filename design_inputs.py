"""Check model-provided dimensions before saving a design. Never infer missing sizes."""
from math import dist, isfinite


def scalar(value):
    if isinstance(value, bool):
        raise ValueError("Boolean dimension")
    result = float(value)
    if not isfinite(result):
        raise ValueError("Nonfinite dimension")
    return result


def vector(values):
    if not isinstance(values, (list, tuple)) or len(values) != 3:
        raise ValueError("Expected three coordinates in metres")
    return [scalar(v) for v in values]


def normalized(item):
    if not isinstance(item, dict) or not all(isinstance(item.get(k), str) and item[k].strip()
                                             for k in ("name", "ifc_class")):
        raise ValueError("Supply a name and IFC class")
    item = dict(item)
    if "center" in item or "size" in item:
        center, size = vector(item["center"]), vector(item["size"])
        if min(size) <= 0:
            raise ValueError("A box needs three positive physical extents")
        x, y, z = center
        w, d, h = size
        item.update(start=[x, y, z-h/2], end=[x, y, z+h/2],
                    section="rectangle", width=w, height=d)
    start, end = vector(item["start"]), vector(item["end"])
    if dist(start,end) <= 1e-9:
        raise ValueError("Coincident endpoints. Supply measured endpoints or an explicit box center and size.")
    if item["section"] not in ("circle","rectangle") or scalar(item["width"]) <= 0:
        raise ValueError("Supply a supported section and positive width")
    if item["section"] == "rectangle" and scalar(item["height"]) <= 0:
        raise ValueError("Rectangle height must be positive")
    item.update(start=start,end=end)
    return item


def partition(elements):
    accepted, errors = [], []
    for i, item in enumerate(elements):
        try:
            accepted.append(normalized(item))
        except (ValueError, TypeError, KeyError, OverflowError) as exc:
            label = item.get("name", i) if isinstance(item, dict) else i
            errors.append(f"{label}: {exc}")
    return accepted, errors
