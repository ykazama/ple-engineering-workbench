"""Render agent-specified 2D geometry as a DXF drawing."""
from io import StringIO
from math import isfinite

import ezdxf
from ezdxf import units


def point(value):
    if len(value) != 2 or not all(isfinite(float(v)) for v in value):
        raise ValueError("Provide finite planar x and y coordinates")
    return tuple(float(v) for v in value)


def planar_points(values):
    if not isinstance(values, (list, tuple)) or not values:
        raise ValueError("Supply points as [[x,y],[x,y],...]")
    if all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in values):
        if len(values) % 2:
            raise ValueError("A flat [x,y,...] coordinate list has an unmatched final coordinate; "
                             "supply the missing coordinate from the project or remove the incomplete pair")
        values = list(zip(values[::2], values[1::2]))
    return [point(v) for v in values]


def drawing_unit(unit, entities):
    declared = {str(e["unit"]).lower() for e in entities if e.get("unit")}
    if unit:
        declared.add(unit.lower())
    if len(declared) != 1 or next(iter(declared)) not in {"ft", "in", "m", "mm"}:
        raise ValueError("Provide one consistent drawing unit: ft, in, m, or mm")
    return declared.pop()


def positive(value):
    n = float(value)
    if not isfinite(n) or n <= 0:
        raise ValueError("Provide a positive dimension")
    return n


def make_drawing(unit, entities, previous=None):
    unit = drawing_unit(unit, entities)
    unit_code = {"m": units.M, "mm": units.MM, "ft": units.FT, "in": units.IN}[unit]
    if not entities:
        raise ValueError("Provide the drawing geometry from the task inputs")
    if previous:
        try:
            drawing = ezdxf.read(StringIO(previous.decode("utf-8-sig")))
        except (ezdxf.DXFError, UnicodeError) as error:
            raise ValueError("The selected file is not a readable DXF. Supply the intended full drawing "
                             "with append=false after confirming the delivery path.") from error
        if drawing.units != unit_code:
            raise ValueError("Use the drawing's existing units")
    else:
        drawing = ezdxf.new("R2013", units=unit_code)
    model = drawing.modelspace()
    for item in entities:
        layer = item["layer"]
        if not layer.strip():
            raise ValueError("Provide a layer name")
        if layer not in drawing.layers:
            drawing.layers.new(layer)
        attrs = {"layer": layer}
        if "points" not in item:
            raise ValueError(f"Supply the measured x,y coordinates in points for {item.get('kind', 'this entity')}")
        pts = planar_points(item["points"])
        kind = item["kind"]
        if kind == "line" and len(pts) == 2:
            model.add_line(*pts, dxfattribs=attrs)
        elif kind in ("line", "polyline") and len(pts) >= 2:
            model.add_lwpolyline(pts, close=bool(item.get("closed")), dxfattribs=attrs)
        elif kind == "circle" and len(pts) == 1:
            model.add_circle(pts[0], positive(item["radius"]), dxfattribs=attrs)
        elif kind == "text" and len(pts) == 1:
            model.add_text(item["text"], height=positive(item["height"]),
                           dxfattribs=attrs).set_placement(pts[0])
        else:
            raise ValueError(f"Incorrect point count or unsupported entity: {kind}")
    stream = StringIO()
    drawing.write(stream)
    serialized = stream.getvalue()
    opened = ezdxf.read(StringIO(serialized))
    if len(opened.modelspace()) != len(model) or opened.units != unit_code:
        raise ValueError("DXF verification failed")
    return serialized.encode("utf8")
