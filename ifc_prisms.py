"""Write an IFC4 model from centreline and cross-section measurements in metres."""
import math
from functools import lru_cache
from pathlib import Path
import sys

import ifcopenshell
from ifcopenshell.api import aggregate, context, geometry, pset, root, spatial, unit
import numpy as np


@lru_cache(maxsize=256)
def element_type(name):
    """Resolve an IFC4 entity name or an unambiguous predefined element type."""
    schema = ifcopenshell.schema_by_name("IFC4")
    try:
        decl = schema.declaration_by_name(name)
    except RuntimeError:
        decl = None
    if decl is not None and hasattr(decl, "is_abstract") and not decl.is_abstract():
        return decl.name(), None
    term = name.upper().removeprefix("IFC")
    variants = {term, term.removesuffix("SECTION") + "SEGMENT"}
    matches = set()
    for enum in schema.declarations():
        if not enum.name().endswith("TypeEnum") or not hasattr(enum, "enumeration_items"):
            continue
        choices = set(enum.enumeration_items()) & variants
        if not choices:
            continue
        try:
            entity = schema.declaration_by_name(enum.name().removesuffix("TypeEnum"))
        except RuntimeError:
            continue
        if entity.is_abstract():
            continue
        parent = entity
        while parent and parent.name() != "IfcElement":
            parent = parent.supertype()
        if parent and any(attr.name() == "PredefinedType" for attr in entity.all_attributes()):
            matches.update((entity.name(), choice) for choice in choices)
    if len(matches) != 1:
        raise ValueError(f"Choose a concrete, unambiguous IFC4 element class for {name}.")
    return next(iter(matches))


def build(design, destination):
    if not design["elements"]:
        raise ValueError("Supply at least one measured design element")
    model = ifcopenshell.file(schema="IFC4")
    project = root.create_entity(model, ifc_class="IfcProject", name=design["project"])
    units = [unit.add_si_unit(model, unit_type=kind) for kind in
             ("LENGTHUNIT", "AREAUNIT", "VOLUMEUNIT")]
    unit.assign_unit(model, units=units)
    parent = project
    for kind in ("IfcSite", "IfcBuilding", "IfcBuildingStorey"):
        node = root.create_entity(model, ifc_class=kind)
        aggregate.assign_object(model, products=[node], relating_object=parent)
        parent = node
    scene = context.add_context(model, context_type="Model")
    body = context.add_context(model, context_type="Model", context_identifier="Body",
                               target_view="MODEL_VIEW", parent=scene)
    from ifcopenshell.api import system
    systems = {}
    joints = {}
    for item in design["elements"]:
        start = np.asarray(item["start"], dtype=float)
        stop = np.asarray(item["end"], dtype=float)
        if start.shape != (3,) or stop.shape != (3,) or not np.isfinite([start, stop]).all():
            raise ValueError("Endpoints must be three finite coordinates in metres")
        length = float(np.linalg.norm(stop - start))
        if length <= 1e-9:
            raise ValueError("Coincident endpoints for " + item["name"])
        z = (stop - start) / length
        if "width_direction" in item:
            reference = np.asarray(item["width_direction"], dtype=float)
            if reference.shape != (3,) or not np.isfinite(reference).all():
                raise ValueError("Invalid section width direction")
            x = reference - np.dot(reference, z) * z
            if np.linalg.norm(x) < 1e-9:
                raise ValueError("The section width direction must not be parallel to the member")
        else:
            x = np.cross([0., 0., 1.], z)
            if np.linalg.norm(x) < 1e-9:
                x = np.cross([0., 1., 0.], z)
        x /= np.linalg.norm(x)
        matrix = np.eye(4)
        matrix[:3, 0], matrix[:3, 1], matrix[:3, 2], matrix[:3, 3] = x, np.cross(z, x), z, start
        width = float(item["width"])
        if not math.isfinite(width) or width <= 0:
            raise ValueError("Cross-section width must be positive")
        if item["section"] == "circle":
            profile = model.create_entity("IfcCircleProfileDef", ProfileType="AREA", Radius=width / 2)
        elif item["section"] == "rectangle":
            height = float(item["height"])
            if not math.isfinite(height) or height <= 0:
                raise ValueError("Rectangle height must be positive")
            profile = model.create_entity("IfcRectangleProfileDef", ProfileType="AREA", XDim=width, YDim=height)
        else:
            raise ValueError("Unsupported cross-section")
        kind, subtype = element_type(item["ifc_class"])
        part = root.create_entity(model, ifc_class=kind, name=item["name"], predefined_type=subtype)
        if part.is_a("IfcSpace"):
            aggregate.assign_object(model, products=[part], relating_object=parent)
        elif part.is_a("IfcElement"):
            spatial.assign_container(model, products=[part], relating_structure=parent)
        else:
            raise ValueError(f"{kind} must be a concrete element or space.")
        geometry.edit_object_placement(model, product=part, matrix=matrix)
        shape = geometry.add_profile_representation(model, context=body, profile=profile, depth=length)
        geometry.assign_representation(model, product=part, representation=shape)
        if item.get("system"):
            name = item["system"]
            if name not in systems:
                systems[name] = system.add_system(model, ifc_class="IfcDistributionSystem")
                systems[name].Name = name
            system.assign_system(model, products=[part], system=systems[name])
            for point in (start, stop):
                neighbors = joints.setdefault((name, tuple(point)), [])
                for neighbor in neighbors:
                    model.create_entity("IfcRelConnectsElements", GlobalId=ifcopenshell.guid.new(),
                                        RelatingElement=neighbor, RelatedElement=part)
                neighbors.append(part)
        if item.get("properties"):
            group = pset.add_pset(model, product=part, name="DesignProperties")
            pset.edit_pset(model, pset=group, properties=item["properties"])
    destination.parent.mkdir(parents=True, exist_ok=True)
    model.write(str(destination))


# The agent supplies the design from its task inputs.
DESIGN = None

if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(DESIGN["default_output"])
    build(DESIGN, target)
