"""Write an IFC4 model from centreline and cross-section measurements in metres."""
import math
from pathlib import Path
import sys

import ifcopenshell
from ifcopenshell.api import aggregate, context, geometry, pset, root, spatial, unit
import numpy as np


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
        kind = item["ifc_class"]
        decl = ifcopenshell.schema_by_name("IFC4").declaration_by_name(kind)
        if decl.is_abstract():
            raise ValueError(f"{kind} is abstract. Choose a concrete class for {item['name']}.")
        part = root.create_entity(model, ifc_class=kind, name=item["name"])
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
DESIGN = {'project': 'hall_seed005_d100', 'default_output': 'output/model.ifc', 'elements': [{'name': 'COLUMN-A1', 'ifc_class': 'IfcColumn', 'start': [7.05, 12.665, 0.0], 'end': [7.05, 12.665, 3.05], 'section': 'rectangle', 'width': 0.5, 'height': 0.5}, {'name': 'COLUMN-B1', 'ifc_class': 'IfcColumn', 'start': [14.25, 12.665, 0.0], 'end': [14.25, 12.665, 3.05], 'section': 'rectangle', 'width': 0.5, 'height': 0.5}, {'name': 'COLUMN-C1', 'ifc_class': 'IfcColumn', 'start': [21.45, 12.665, 0.0], 'end': [21.45, 12.665, 3.05], 'section': 'rectangle', 'width': 0.5, 'height': 0.5}, {'name': 'PDU-01', 'ifc_class': 'IfcElectricDistributionBoard', 'center': (24.5, 3.0, 1.0), 'size': [0.762, 0.813, 1.959], 'start': [24.5, 3.0, 0.020499999999999963], 'end': [24.5, 3.0, 1.9795], 'section': 'rectangle', 'width': 0.762, 'height': 0.813}, {'name': 'CRAH-01-1', 'ifc_class': 'IfcUnitaryEquipment', 'center': (3.0, 0.45, 1.0), 'size': [1.2, 0.9, 2.0], 'start': [3.0, 0.45, 0.0], 'end': [3.0, 0.45, 2.0], 'section': 'rectangle', 'width': 1.2, 'height': 0.9}, {'name': 'CRAH-01-2', 'ifc_class': 'IfcUnitaryEquipment', 'center': (9.0, 0.45, 1.0), 'size': [1.2, 0.9, 2.0], 'start': [9.0, 0.45, 0.0], 'end': [9.0, 0.45, 2.0], 'section': 'rectangle', 'width': 1.2, 'height': 0.9}, {'name': 'CRAH-01-3', 'ifc_class': 'IfcUnitaryEquipment', 'center': (15.0, 0.45, 1.0), 'size': [1.2, 0.9, 2.0], 'start': [15.0, 0.45, 0.0], 'end': [15.0, 0.45, 2.0], 'section': 'rectangle', 'width': 1.2, 'height': 0.9}, {'name': 'CRAH-01-4', 'ifc_class': 'IfcUnitaryEquipment', 'center': (21.0, 0.45, 1.0), 'size': [1.2, 0.9, 2.0], 'start': [21.0, 0.45, 0.0], 'end': [21.0, 0.45, 2.0], 'section': 'rectangle', 'width': 1.2, 'height': 0.9}, {'name': 'RACK-ROW-A', 'ifc_class': 'IfcFurniture', 'center': (10.0, 4.0, 1.0), 'size': [15.6, 1.2, 2.0], 'start': [10.0, 4.0, 0.0], 'end': [10.0, 4.0, 2.0], 'section': 'rectangle', 'width': 15.6, 'height': 1.2}, {'ifc_class': 'IfcBusbar', 'section': 'rectangle', 'width': 0.1, 'height': 0.2, 'name': 'POWER-BUSWAY-1', 'start': [21.0, 1.0, 2.8], 'end': [26.0, 1.0, 2.8], 'system': 'POWER-BUSWAY'}, {'ifc_class': 'IfcBusbar', 'section': 'rectangle', 'width': 0.1, 'height': 0.2, 'name': 'POWER-BUSWAY-2', 'start': [21.0, 4.0, 2.8], 'end': [26.0, 4.0, 2.8], 'system': 'POWER-BUSWAY'}, {'ifc_class': 'IfcBusbar', 'section': 'rectangle', 'width': 0.1, 'height': 0.2, 'name': 'POWER-BUSWAY-3', 'start': [21.0, 8.0, 2.8], 'end': [26.0, 8.0, 2.8], 'system': 'POWER-BUSWAY'}, {'ifc_class': 'IfcBusbar', 'section': 'rectangle', 'width': 0.1, 'height': 0.2, 'name': 'POWER-BUSWAY-4', 'start': [21.0, 12.0, 2.8], 'end': [26.0, 12.0, 2.8], 'system': 'POWER-BUSWAY'}, {'ifc_class': 'IfcBusbar', 'section': 'rectangle', 'width': 0.1, 'height': 0.2, 'name': 'POWER-BUSWAY-5', 'start': [21.0, 1.0, 2.8], 'end': [21.0, 4.0, 2.8], 'system': 'POWER-BUSWAY'}, {'ifc_class': 'IfcBusbar', 'section': 'rectangle', 'width': 0.1, 'height': 0.2, 'name': 'POWER-BUSWAY-6', 'start': [21.0, 4.0, 2.8], 'end': [21.0, 8.0, 2.8], 'system': 'POWER-BUSWAY'}, {'ifc_class': 'IfcBusbar', 'section': 'rectangle', 'width': 0.1, 'height': 0.2, 'name': 'POWER-BUSWAY-7', 'start': [21.0, 8.0, 2.8], 'end': [21.0, 12.0, 2.8], 'system': 'POWER-BUSWAY'}, {'ifc_class': 'IfcBusbar', 'section': 'rectangle', 'width': 0.1, 'height': 0.2, 'name': 'POWER-BUSWAY-8', 'start': [21.0, 12.0, 2.8], 'end': [21.0, 23.0, 2.8], 'system': 'POWER-BUSWAY'}, {'ifc_class': 'IfcBusbar', 'section': 'rectangle', 'width': 0.1, 'height': 0.2, 'name': 'POWER-BUSWAY-9', 'start': [26.0, 1.0, 2.8], 'end': [26.0, 4.0, 2.8], 'system': 'POWER-BUSWAY'}, {'ifc_class': 'IfcBusbar', 'section': 'rectangle', 'width': 0.1, 'height': 0.2, 'name': 'POWER-BUSWAY-10', 'start': [26.0, 4.0, 2.8], 'end': [26.0, 8.0, 2.8], 'system': 'POWER-BUSWAY'}, {'ifc_class': 'IfcBusbar', 'section': 'rectangle', 'width': 0.1, 'height': 0.2, 'name': 'POWER-BUSWAY-11', 'start': [26.0, 8.0, 2.8], 'end': [26.0, 12.0, 2.8], 'system': 'POWER-BUSWAY'}, {'ifc_class': 'IfcCableCarrierFitting', 'section': 'rectangle', 'width': 0.45, 'height': 0.1, 'name': 'DATA-TRAY-1', 'start': [0.5, 1.0, 2.7], 'end': [5.0, 1.0, 2.7], 'system': 'DATA-TRAY'}, {'ifc_class': 'IfcCableCarrierFitting', 'section': 'rectangle', 'width': 0.45, 'height': 0.1, 'name': 'DATA-TRAY-2', 'start': [0.5, 4.0, 2.7], 'end': [5.0, 4.0, 2.7], 'system': 'DATA-TRAY'}, {'ifc_class': 'IfcCableCarrierFitting', 'section': 'rectangle', 'width': 0.45, 'height': 0.1, 'name': 'DATA-TRAY-3', 'start': [0.5, 8.0, 2.7], 'end': [5.0, 8.0, 2.7], 'system': 'DATA-TRAY'}, {'ifc_class': 'IfcCableCarrierFitting', 'section': 'rectangle', 'width': 0.45, 'height': 0.1, 'name': 'DATA-TRAY-4', 'start': [0.5, 12.0, 2.7], 'end': [5.0, 12.0, 2.7], 'system': 'DATA-TRAY'}, {'ifc_class': 'IfcCableCarrierFitting', 'section': 'rectangle', 'width': 0.45, 'height': 0.1, 'name': 'DATA-TRAY-5', 'start': [0.5, 1.0, 2.7], 'end': [0.5, 4.0, 2.7], 'system': 'DATA-TRAY'}, {'ifc_class': 'IfcCableCarrierFitting', 'section': 'rectangle', 'width': 0.45, 'height': 0.1, 'name': 'DATA-TRAY-6', 'start': [0.5, 4.0, 2.7], 'end': [0.5, 8.0, 2.7], 'system': 'DATA-TRAY'}, {'ifc_class': 'IfcCableCarrierFitting', 'section': 'rectangle', 'width': 0.45, 'height': 0.1, 'name': 'DATA-TRAY-7', 'start': [0.5, 8.0, 2.7], 'end': [0.5, 12.0, 2.7], 'system': 'DATA-TRAY'}, {'ifc_class': 'IfcCableCarrierFitting', 'section': 'rectangle', 'width': 0.45, 'height': 0.1, 'name': 'DATA-TRAY-8', 'start': [5.0, 1.0, 2.7], 'end': [5.0, 4.0, 2.7], 'system': 'DATA-TRAY'}, {'ifc_class': 'IfcCableCarrierFitting', 'section': 'rectangle', 'width': 0.45, 'height': 0.1, 'name': 'DATA-TRAY-9', 'start': [5.0, 4.0, 2.7], 'end': [5.0, 8.0, 2.7], 'system': 'DATA-TRAY'}, {'ifc_class': 'IfcCableCarrierFitting', 'section': 'rectangle', 'width': 0.45, 'height': 0.1, 'name': 'DATA-TRAY-10', 'start': [5.0, 8.0, 2.7], 'end': [5.0, 12.0, 2.7], 'system': 'DATA-TRAY'}, {'ifc_class': 'IfcCableCarrierFitting', 'section': 'rectangle', 'width': 0.45, 'height': 0.1, 'name': 'DATA-TRAY-11', 'start': [5.0, 12.0, 2.7], 'end': [5.0, 23.0, 2.7], 'system': 'DATA-TRAY'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.15, 'height': 0.15, 'name': 'CHW-SYSTEM-1', 'start': [2.0, 22.0, 2.9], 'end': [13.5, 22.0, 2.9], 'system': 'CHW-SYSTEM'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.15, 'height': 0.15, 'name': 'CHW-SYSTEM-2', 'start': [13.5, 22.0, 2.9], 'end': [25.0, 22.0, 2.9], 'system': 'CHW-SYSTEM'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.15, 'height': 0.15, 'name': 'CHW-SYSTEM-3', 'start': [2.0, 23.5, 2.9], 'end': [13.5, 23.5, 2.9], 'system': 'CHW-SYSTEM'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.15, 'height': 0.15, 'name': 'CHW-SYSTEM-4', 'start': [13.5, 23.5, 2.9], 'end': [25.0, 23.5, 2.9], 'system': 'CHW-SYSTEM'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.15, 'height': 0.15, 'name': 'CHW-SYSTEM-5', 'start': [2.0, 22.0, 2.9], 'end': [2.0, 23.0, 2.9], 'system': 'CHW-SYSTEM'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.15, 'height': 0.15, 'name': 'CHW-SYSTEM-6', 'start': [2.0, 23.0, 2.9], 'end': [2.0, 23.5, 2.9], 'system': 'CHW-SYSTEM'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.15, 'height': 0.15, 'name': 'CHW-SYSTEM-7', 'start': [13.5, 22.0, 2.9], 'end': [13.5, 23.5, 2.9], 'system': 'CHW-SYSTEM'}, {'ifc_class': 'IfcPipeSegment', 'section': 'circle', 'width': 0.15, 'height': 0.15, 'name': 'CHW-SYSTEM-8', 'start': [25.0, 23.0, 2.9], 'end': [25.0, 23.5, 2.9], 'system': 'CHW-SYSTEM'}]}

if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(DESIGN["default_output"])
    build(DESIGN, target)
