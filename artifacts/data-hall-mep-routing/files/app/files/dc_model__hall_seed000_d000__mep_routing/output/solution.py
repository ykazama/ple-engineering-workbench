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
DESIGN = {'project': 'Meridian Data Center Phase 1 - Data Hall 1', 'default_output': 'output/model.ifc', 'elements': [{'name': 'Column A1', 'ifc_class': 'IfcColumn', 'center': (8.4, 9.6, 1.35), 'size': [0.6, 0.6, 4.5], 'start': [8.4, 9.6, -0.8999999999999999], 'end': [8.4, 9.6, 3.6], 'section': 'rectangle', 'width': 0.6, 'height': 0.6}, {'name': 'Column B1', 'ifc_class': 'IfcColumn', 'center': (16.8, 9.6, 1.35), 'size': [0.6, 0.6, 4.5], 'start': [16.8, 9.6, -0.8999999999999999], 'end': [16.8, 9.6, 3.6], 'section': 'rectangle', 'width': 0.6, 'height': 0.6}, {'name': 'Column C1', 'ifc_class': 'IfcColumn', 'center': (25.2, 9.6, 1.35), 'size': [0.6, 0.6, 4.5], 'start': [25.2, 9.6, -0.8999999999999999], 'end': [25.2, 9.6, 3.6], 'section': 'rectangle', 'width': 0.6, 'height': 0.6}, {'name': 'Column A2', 'ifc_class': 'IfcColumn', 'center': (8.4, 18.0, 1.35), 'size': [0.6, 0.6, 4.5], 'start': [8.4, 18.0, -0.8999999999999999], 'end': [8.4, 18.0, 3.6], 'section': 'rectangle', 'width': 0.6, 'height': 0.6}, {'name': 'Column B2', 'ifc_class': 'IfcColumn', 'center': (16.8, 18.0, 1.35), 'size': [0.6, 0.6, 4.5], 'start': [16.8, 18.0, -0.8999999999999999], 'end': [16.8, 18.0, 3.6], 'section': 'rectangle', 'width': 0.6, 'height': 0.6}, {'name': 'Column C2', 'ifc_class': 'IfcColumn', 'center': (25.2, 18.0, 1.35), 'size': [0.6, 0.6, 4.5], 'start': [25.2, 18.0, -0.8999999999999999], 'end': [25.2, 18.0, 3.6], 'section': 'rectangle', 'width': 0.6, 'height': 0.6}, {'name': 'PDU-01', 'ifc_class': 'IfcElectricDistributionBoard', 'center': (18.6, 3.3, 0.9795), 'size': [0.813, 0.762, 1.959], 'start': [18.6, 3.3, 0.0], 'end': [18.6, 3.3, 1.959], 'section': 'rectangle', 'width': 0.813, 'height': 0.762}, {'name': 'PDU-06', 'ifc_class': 'IfcElectricDistributionBoard', 'center': (18.6, 20.7, 0.9795), 'size': [0.813, 0.762, 1.959], 'start': [18.6, 20.7, 0.0], 'end': [18.6, 20.7, 1.959], 'section': 'rectangle', 'width': 0.813, 'height': 0.762}, {'ifc_class': 'IfcCableTray', 'section': 'rectangle', 'width': 0.683, 'height': 0.127, 'name': 'Telecom Cable Tray-1', 'start': [1.2, 3.3, 3.35], 'end': [25.8, 3.3, 3.35], 'system': 'Telecom Cable Tray'}, {'ifc_class': 'IfcCableTray', 'section': 'rectangle', 'width': 0.683, 'height': 0.127, 'name': 'Telecom Cable Tray-2', 'start': [1.2, 6.3, 3.35], 'end': [25.8, 6.3, 3.35], 'system': 'Telecom Cable Tray'}, {'ifc_class': 'IfcCableTray', 'section': 'rectangle', 'width': 0.683, 'height': 0.127, 'name': 'Telecom Cable Tray-3', 'start': [0.3, 9.3, 3.35], 'end': [1.2, 9.3, 3.35], 'system': 'Telecom Cable Tray'}, {'ifc_class': 'IfcCableTray', 'section': 'rectangle', 'width': 0.683, 'height': 0.127, 'name': 'Telecom Cable Tray-4', 'start': [1.2, 9.3, 3.35], 'end': [25.8, 9.3, 3.35], 'system': 'Telecom Cable Tray'}, {'ifc_class': 'IfcCableTray', 'section': 'rectangle', 'width': 0.683, 'height': 0.127, 'name': 'Telecom Cable Tray-5', 'start': [1.2, 12.3, 3.35], 'end': [25.8, 12.3, 3.35], 'system': 'Telecom Cable Tray'}, {'ifc_class': 'IfcCableTray', 'section': 'rectangle', 'width': 0.683, 'height': 0.127, 'name': 'Telecom Cable Tray-6', 'start': [1.2, 15.3, 3.35], 'end': [25.8, 15.3, 3.35], 'system': 'Telecom Cable Tray'}, {'ifc_class': 'IfcCableTray', 'section': 'rectangle', 'width': 0.683, 'height': 0.127, 'name': 'Telecom Cable Tray-7', 'start': [1.2, 18.3, 3.35], 'end': [25.8, 18.3, 3.35], 'system': 'Telecom Cable Tray'}, {'ifc_class': 'IfcCableTray', 'section': 'rectangle', 'width': 0.683, 'height': 0.127, 'name': 'Telecom Cable Tray-8', 'start': [1.2, 3.3, 3.35], 'end': [1.2, 6.3, 3.35], 'system': 'Telecom Cable Tray'}, {'ifc_class': 'IfcCableTray', 'section': 'rectangle', 'width': 0.683, 'height': 0.127, 'name': 'Telecom Cable Tray-9', 'start': [1.2, 6.3, 3.35], 'end': [1.2, 9.3, 3.35], 'system': 'Telecom Cable Tray'}, {'ifc_class': 'IfcCableTray', 'section': 'rectangle', 'width': 0.683, 'height': 0.127, 'name': 'Telecom Cable Tray-10', 'start': [1.2, 9.3, 3.35], 'end': [1.2, 12.3, 3.35], 'system': 'Telecom Cable Tray'}, {'ifc_class': 'IfcCableTray', 'section': 'rectangle', 'width': 0.683, 'height': 0.127, 'name': 'Telecom Cable Tray-11', 'start': [1.2, 12.3, 3.35], 'end': [1.2, 15.3, 3.35], 'system': 'Telecom Cable Tray'}, {'ifc_class': 'IfcCableTray', 'section': 'rectangle', 'width': 0.683, 'height': 0.127, 'name': 'Telecom Cable Tray-12', 'start': [1.2, 15.3, 3.35], 'end': [1.2, 18.3, 3.35], 'system': 'Telecom Cable Tray'}, {'ifc_class': 'IfcCableTray', 'section': 'rectangle', 'width': 0.683, 'height': 0.127, 'name': 'Telecom Cable Tray-13', 'start': [1.2, 18.3, 3.35], 'end': [1.2, 20.7, 3.35], 'system': 'Telecom Cable Tray'}, {'ifc_class': 'IfcCableTray', 'section': 'rectangle', 'width': 0.683, 'height': 0.127, 'name': 'Telecom Cable Tray-14', 'start': [25.8, 3.3, 3.35], 'end': [25.8, 6.3, 3.35], 'system': 'Telecom Cable Tray'}, {'ifc_class': 'IfcCableTray', 'section': 'rectangle', 'width': 0.683, 'height': 0.127, 'name': 'Telecom Cable Tray-15', 'start': [25.8, 6.3, 3.35], 'end': [25.8, 8.7, 3.35], 'system': 'Telecom Cable Tray'}, {'ifc_class': 'IfcCableTray', 'section': 'rectangle', 'width': 0.683, 'height': 0.127, 'name': 'Telecom Cable Tray-16', 'start': [25.8, 8.7, 3.35], 'end': [25.8, 9.3, 3.35], 'system': 'Telecom Cable Tray'}, {'ifc_class': 'IfcCableTray', 'section': 'rectangle', 'width': 0.683, 'height': 0.127, 'name': 'Telecom Cable Tray-17', 'start': [25.8, 9.3, 3.35], 'end': [25.8, 11.7, 3.35], 'system': 'Telecom Cable Tray'}, {'ifc_class': 'IfcCableTray', 'section': 'rectangle', 'width': 0.683, 'height': 0.127, 'name': 'Telecom Cable Tray-18', 'start': [25.8, 11.7, 3.35], 'end': [25.8, 12.3, 3.35], 'system': 'Telecom Cable Tray'}, {'ifc_class': 'IfcCableTray', 'section': 'rectangle', 'width': 0.683, 'height': 0.127, 'name': 'Telecom Cable Tray-19', 'start': [25.8, 12.3, 3.35], 'end': [25.8, 14.7, 3.35], 'system': 'Telecom Cable Tray'}, {'ifc_class': 'IfcCableTray', 'section': 'rectangle', 'width': 0.683, 'height': 0.127, 'name': 'Telecom Cable Tray-20', 'start': [25.8, 14.7, 3.35], 'end': [25.8, 15.3, 3.35], 'system': 'Telecom Cable Tray'}, {'ifc_class': 'IfcCableTray', 'section': 'rectangle', 'width': 0.683, 'height': 0.127, 'name': 'Telecom Cable Tray-21', 'start': [25.8, 15.3, 3.35], 'end': [25.8, 17.7, 3.35], 'system': 'Telecom Cable Tray'}, {'ifc_class': 'IfcCableTray', 'section': 'rectangle', 'width': 0.683, 'height': 0.127, 'name': 'Telecom Cable Tray-22', 'start': [25.8, 17.7, 3.35], 'end': [25.8, 18.3, 3.35], 'system': 'Telecom Cable Tray'}, {'ifc_class': 'IfcCableTray', 'section': 'rectangle', 'width': 0.683, 'height': 0.127, 'name': 'Telecom Cable Tray-23', 'start': [25.8, 18.3, 3.35], 'end': [25.8, 20.7, 3.35], 'system': 'Telecom Cable Tray'}, {'ifc_class': 'IfcBusbarSection', 'section': 'rectangle', 'width': 0.128, 'height': 0.147, 'name': 'Power Busway-1', 'start': [1.5, 3.3, 3.1], 'end': [25.8, 3.3, 3.1], 'system': 'Power Busway'}, {'ifc_class': 'IfcBusbarSection', 'section': 'rectangle', 'width': 0.128, 'height': 0.147, 'name': 'Power Busway-2', 'start': [1.5, 6.3, 3.1], 'end': [25.8, 6.3, 3.1], 'system': 'Power Busway'}, {'ifc_class': 'IfcBusbarSection', 'section': 'rectangle', 'width': 0.128, 'height': 0.147, 'name': 'Power Busway-3', 'start': [0.3, 9.3, 3.1], 'end': [1.5, 9.3, 3.1], 'system': 'Power Busway'}, {'ifc_class': 'IfcBusbarSection', 'section': 'rectangle', 'width': 0.128, 'height': 0.147, 'name': 'Power Busway-4', 'start': [1.5, 9.3, 3.1], 'end': [25.8, 9.3, 3.1], 'system': 'Power Busway'}, {'ifc_class': 'IfcBusbarSection', 'section': 'rectangle', 'width': 0.128, 'height': 0.147, 'name': 'Power Busway-5', 'start': [1.5, 12.3, 3.1], 'end': [25.8, 12.3, 3.1], 'system': 'Power Busway'}, {'ifc_class': 'IfcBusbarSection', 'section': 'rectangle', 'width': 0.128, 'height': 0.147, 'name': 'Power Busway-6', 'start': [1.5, 15.3, 3.1], 'end': [25.8, 15.3, 3.1], 'system': 'Power Busway'}, {'ifc_class': 'IfcBusbarSection', 'section': 'rectangle', 'width': 0.128, 'height': 0.147, 'name': 'Power Busway-7', 'start': [1.5, 18.3, 3.1], 'end': [25.8, 18.3, 3.1], 'system': 'Power Busway'}, {'ifc_class': 'IfcBusbarSection', 'section': 'rectangle', 'width': 0.128, 'height': 0.147, 'name': 'Power Busway-8', 'start': [1.5, 3.3, 3.1], 'end': [1.5, 6.3, 3.1], 'system': 'Power Busway'}, {'ifc_class': 'IfcBusbarSection', 'section': 'rectangle', 'width': 0.128, 'height': 0.147, 'name': 'Power Busway-9', 'start': [1.5, 6.3, 3.1], 'end': [1.5, 9.3, 3.1], 'system': 'Power Busway'}, {'ifc_class': 'IfcBusbarSection', 'section': 'rectangle', 'width': 0.128, 'height': 0.147, 'name': 'Power Busway-10', 'start': [1.5, 9.3, 3.1], 'end': [1.5, 12.3, 3.1], 'system': 'Power Busway'}, {'ifc_class': 'IfcBusbarSection', 'section': 'rectangle', 'width': 0.128, 'height': 0.147, 'name': 'Power Busway-11', 'start': [1.5, 12.3, 3.1], 'end': [1.5, 15.3, 3.1], 'system': 'Power Busway'}, {'ifc_class': 'IfcBusbarSection', 'section': 'rectangle', 'width': 0.128, 'height': 0.147, 'name': 'Power Busway-12', 'start': [1.5, 15.3, 3.1], 'end': [1.5, 18.3, 3.1], 'system': 'Power Busway'}, {'ifc_class': 'IfcBusbarSection', 'section': 'rectangle', 'width': 0.128, 'height': 0.147, 'name': 'Power Busway-13', 'start': [1.5, 18.3, 3.1], 'end': [1.5, 20.7, 3.1], 'system': 'Power Busway'}, {'ifc_class': 'IfcBusbarSection', 'section': 'rectangle', 'width': 0.128, 'height': 0.147, 'name': 'Power Busway-14', 'start': [25.8, 3.3, 3.1], 'end': [25.8, 6.3, 3.1], 'system': 'Power Busway'}, {'ifc_class': 'IfcBusbarSection', 'section': 'rectangle', 'width': 0.128, 'height': 0.147, 'name': 'Power Busway-15', 'start': [25.8, 6.3, 3.1], 'end': [25.8, 8.7, 3.1], 'system': 'Power Busway'}, {'ifc_class': 'IfcBusbarSection', 'section': 'rectangle', 'width': 0.128, 'height': 0.147, 'name': 'Power Busway-16', 'start': [25.8, 8.7, 3.1], 'end': [25.8, 9.3, 3.1], 'system': 'Power Busway'}, {'ifc_class': 'IfcBusbarSection', 'section': 'rectangle', 'width': 0.128, 'height': 0.147, 'name': 'Power Busway-17', 'start': [25.8, 9.3, 3.1], 'end': [25.8, 11.7, 3.1], 'system': 'Power Busway'}, {'ifc_class': 'IfcBusbarSection', 'section': 'rectangle', 'width': 0.128, 'height': 0.147, 'name': 'Power Busway-18', 'start': [25.8, 11.7, 3.1], 'end': [25.8, 12.3, 3.1], 'system': 'Power Busway'}, {'ifc_class': 'IfcBusbarSection', 'section': 'rectangle', 'width': 0.128, 'height': 0.147, 'name': 'Power Busway-19', 'start': [25.8, 12.3, 3.1], 'end': [25.8, 14.7, 3.1], 'system': 'Power Busway'}, {'ifc_class': 'IfcBusbarSection', 'section': 'rectangle', 'width': 0.128, 'height': 0.147, 'name': 'Power Busway-20', 'start': [25.8, 14.7, 3.1], 'end': [25.8, 15.3, 3.1], 'system': 'Power Busway'}, {'ifc_class': 'IfcBusbarSection', 'section': 'rectangle', 'width': 0.128, 'height': 0.147, 'name': 'Power Busway-21', 'start': [25.8, 15.3, 3.1], 'end': [25.8, 17.7, 3.1], 'system': 'Power Busway'}, {'ifc_class': 'IfcBusbarSection', 'section': 'rectangle', 'width': 0.128, 'height': 0.147, 'name': 'Power Busway-22', 'start': [25.8, 17.7, 3.1], 'end': [25.8, 18.3, 3.1], 'system': 'Power Busway'}, {'ifc_class': 'IfcBusbarSection', 'section': 'rectangle', 'width': 0.128, 'height': 0.147, 'name': 'Power Busway-23', 'start': [25.8, 18.3, 3.1], 'end': [25.8, 20.7, 3.1], 'system': 'Power Busway'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.1143, 'height': 0.1143, 'name': 'Chilled Water Supply-1', 'start': [1.2, 1.5, -0.45], 'end': [27.0, 1.5, -0.45], 'system': 'Chilled Water Supply'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.1143, 'height': 0.1143, 'name': 'Chilled Water Supply-2', 'start': [1.2, 3.3, -0.45], 'end': [25.8, 3.3, -0.45], 'system': 'Chilled Water Supply'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.1143, 'height': 0.1143, 'name': 'Chilled Water Supply-3', 'start': [25.8, 3.3, -0.45], 'end': [27.0, 3.3, -0.45], 'system': 'Chilled Water Supply'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.1143, 'height': 0.1143, 'name': 'Chilled Water Supply-4', 'start': [1.2, 6.3, -0.45], 'end': [25.8, 6.3, -0.45], 'system': 'Chilled Water Supply'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.1143, 'height': 0.1143, 'name': 'Chilled Water Supply-5', 'start': [25.8, 6.3, -0.45], 'end': [27.0, 6.3, -0.45], 'system': 'Chilled Water Supply'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.1143, 'height': 0.1143, 'name': 'Chilled Water Supply-6', 'start': [1.2, 9.3, -0.45], 'end': [25.8, 9.3, -0.45], 'system': 'Chilled Water Supply'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.1143, 'height': 0.1143, 'name': 'Chilled Water Supply-7', 'start': [25.8, 9.3, -0.45], 'end': [27.0, 9.3, -0.45], 'system': 'Chilled Water Supply'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.1143, 'height': 0.1143, 'name': 'Chilled Water Supply-8', 'start': [1.2, 12.3, -0.45], 'end': [25.8, 12.3, -0.45], 'system': 'Chilled Water Supply'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.1143, 'height': 0.1143, 'name': 'Chilled Water Supply-9', 'start': [25.8, 12.3, -0.45], 'end': [27.0, 12.3, -0.45], 'system': 'Chilled Water Supply'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.1143, 'height': 0.1143, 'name': 'Chilled Water Supply-10', 'start': [1.2, 15.3, -0.45], 'end': [25.8, 15.3, -0.45], 'system': 'Chilled Water Supply'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.1143, 'height': 0.1143, 'name': 'Chilled Water Supply-11', 'start': [25.8, 15.3, -0.45], 'end': [27.0, 15.3, -0.45], 'system': 'Chilled Water Supply'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.1143, 'height': 0.1143, 'name': 'Chilled Water Supply-12', 'start': [1.2, 18.3, -0.45], 'end': [25.8, 18.3, -0.45], 'system': 'Chilled Water Supply'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.1143, 'height': 0.1143, 'name': 'Chilled Water Supply-13', 'start': [25.8, 18.3, -0.45], 'end': [27.0, 18.3, -0.45], 'system': 'Chilled Water Supply'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.1143, 'height': 0.1143, 'name': 'Chilled Water Supply-14', 'start': [1.2, 19.5, -0.45], 'end': [27.0, 19.5, -0.45], 'system': 'Chilled Water Supply'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.1143, 'height': 0.1143, 'name': 'Chilled Water Supply-15', 'start': [1.2, 1.5, -0.45], 'end': [1.2, 3.3, -0.45], 'system': 'Chilled Water Supply'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.1143, 'height': 0.1143, 'name': 'Chilled Water Supply-16', 'start': [1.2, 3.3, -0.45], 'end': [1.2, 6.3, -0.45], 'system': 'Chilled Water Supply'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.1143, 'height': 0.1143, 'name': 'Chilled Water Supply-17', 'start': [1.2, 6.3, -0.45], 'end': [1.2, 9.3, -0.45], 'system': 'Chilled Water Supply'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.1143, 'height': 0.1143, 'name': 'Chilled Water Supply-18', 'start': [1.2, 9.3, -0.45], 'end': [1.2, 12.3, -0.45], 'system': 'Chilled Water Supply'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.1143, 'height': 0.1143, 'name': 'Chilled Water Supply-19', 'start': [1.2, 12.3, -0.45], 'end': [1.2, 15.3, -0.45], 'system': 'Chilled Water Supply'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.1143, 'height': 0.1143, 'name': 'Chilled Water Supply-20', 'start': [1.2, 15.3, -0.45], 'end': [1.2, 18.3, -0.45], 'system': 'Chilled Water Supply'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.1143, 'height': 0.1143, 'name': 'Chilled Water Supply-21', 'start': [1.2, 18.3, -0.45], 'end': [1.2, 19.5, -0.45], 'system': 'Chilled Water Supply'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.1143, 'height': 0.1143, 'name': 'Chilled Water Supply-22', 'start': [27.0, 1.5, -0.45], 'end': [27.0, 3.3, -0.45], 'system': 'Chilled Water Supply'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.1143, 'height': 0.1143, 'name': 'Chilled Water Supply-23', 'start': [27.0, 3.3, -0.45], 'end': [27.0, 6.3, -0.45], 'system': 'Chilled Water Supply'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.1143, 'height': 0.1143, 'name': 'Chilled Water Supply-24', 'start': [27.0, 6.3, -0.45], 'end': [27.0, 9.3, -0.45], 'system': 'Chilled Water Supply'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.1143, 'height': 0.1143, 'name': 'Chilled Water Supply-25', 'start': [27.0, 9.3, -0.45], 'end': [27.0, 12.3, -0.45], 'system': 'Chilled Water Supply'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.1143, 'height': 0.1143, 'name': 'Chilled Water Supply-26', 'start': [27.0, 12.3, -0.45], 'end': [27.0, 15.3, -0.45], 'system': 'Chilled Water Supply'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.1143, 'height': 0.1143, 'name': 'Chilled Water Supply-27', 'start': [27.0, 15.3, -0.45], 'end': [27.0, 18.3, -0.45], 'system': 'Chilled Water Supply'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.1143, 'height': 0.1143, 'name': 'Chilled Water Supply-28', 'start': [27.0, 18.3, -0.45], 'end': [27.0, 19.5, -0.45], 'system': 'Chilled Water Supply'}]}

if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(DESIGN["default_output"])
    build(DESIGN, target)
