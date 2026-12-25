import sys
import ifcopenshell
import ifcopenshell.api
import numpy as np

def create_model(output_path):
    model = ifcopenshell.file(schema="IFC4")
    
    # Project and Units
    project = model.create_entity("IfcProject", GlobalId=ifcopenshell.guid.new(), Name="DC Model")
    ifcopenshell.api.run("unit.add_si_unit", model, unit_type="LENGTHUNIT", prefix="MILLI")
    
    # Contexts
    context = ifcopenshell.api.run("context.add_context", model, context_type="Model")
    body = ifcopenshell.api.run("context.add_context", model,
        context_type="Model", context_identifier="Body", target_view="MODEL_VIEW", parent=context)

    # Spatial Structure
    site = model.create_entity("IfcSite", GlobalId=ifcopenshell.guid.new(), Name="Site")
    building = model.create_entity("IfcBuilding", GlobalId=ifcopenshell.guid.new(), Name="Building")
    storey = model.create_entity("IfcBuildingStorey", GlobalId=ifcopenshell.guid.new(), Name="Data Hall")

    ifcopenshell.api.run("aggregate.assign_object", model, products=[site], relating_object=project)
    ifcopenshell.api.run("aggregate.assign_object", model, products=[building], relating_object=site)
    ifcopenshell.api.run("aggregate.assign_object", model, products=[storey], relating_object=building)

    def add_box(name, ifc_class, size, position, predefined_type=None, rotation=0, properties=None):
        element = model.create_entity(ifc_class, GlobalId=ifcopenshell.guid.new(), Name=name)
        if predefined_type:
            if ifc_class == "IfcFurniture":
                element.ObjectType = predefined_type
            elif hasattr(element, "PredefinedType"):
                try: element.PredefinedType = predefined_type
                except: element.ObjectType = predefined_type
        
        ifcopenshell.api.run("spatial.assign_container", model, products=[element], relating_structure=storey)
        
        L, W, H = size
        x, y, z = position
        c, s = np.cos(rotation), np.sin(rotation)
        
        pt3d = model.create_entity("IfcCartesianPoint", Coordinates=(float(x)/1000, float(y)/1000, float(z)/1000))
        dir_z = model.create_entity("IfcDirection", DirectionRatios=(0., 0., 1.))
        dir_x = model.create_entity("IfcDirection", DirectionRatios=(float(c), float(s), 0.))
        ax3d = model.create_entity("IfcAxis2Placement3D", Location=pt3d, Axis=dir_z, RefDirection=dir_x)
        placement = model.create_entity("IfcLocalPlacement", RelativePlacement=ax3d)
        element.ObjectPlacement = placement
        
        profile_point = model.create_entity("IfcCartesianPoint", Coordinates=(0., 0.))
        axis2d = model.create_entity("IfcAxis2Placement2D", Location=profile_point)
        profile = model.create_entity("IfcRectangleProfileDef", ProfileType="AREA", XDim=float(L), YDim=float(W), Position=axis2d)
        
        extr_ax = model.create_entity("IfcAxis2Placement3D", Location=model.create_entity("IfcCartesianPoint", Coordinates=(0., 0., 0.)))
        solid = model.create_entity("IfcExtrudedAreaSolid", SweptArea=profile, Position=extr_ax, ExtrudedDirection=dir_z, Depth=float(H))
        
        rep = model.create_entity("IfcShapeRepresentation", ContextOfItems=body, RepresentationIdentifier="Body", RepresentationType="SweptSolid", Items=[solid])
        element.Representation = model.create_entity("IfcProductDefinitionShape", Representations=[rep])
        
        if properties:
            pset = ifcopenshell.api.run("pset.add_pset", model, product=element, name="Pset_DCM_Properties")
            ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties=properties)
        
        return element

    # Layout dimensions
    GRID = 7200
    OFFSET = 150
    TILE = 600
    SOFFIT = 3050

    # 1. Background: Columns (Structural)
    for ix in range(5):
        for iy in range(4):
            add_box(f"COL-{ix}-{iy}", "IfcColumn", (600, 600, SOFFIT), (ix*GRID+OFFSET+300, iy*GRID+OFFSET+300, 0))

    # 2. Racks (94 Total)
    row_configs = [
        ("A", 3, 5, 24, "SOUTH"),
        ("B", 3, 11, 24, "NORTH"),
        ("C", 3, 17, 24, "SOUTH"),
        ("D", 3, 23, 22, "NORTH")
    ]
    for row_id, x_start, y_idx, qty, facing in row_configs:
        rot = 0 if facing == "NORTH" else np.pi
        y_pos = y_idx * TILE + TILE/2
        for i in range(qty):
            x_pos = (x_start + i) * TILE + TILE/2
            add_box(f"RACK-{row_id}{i+1:02d}", "IfcFurniture", (600, 1070, 2000), (x_pos, y_pos, 0), "Rack", rotation=rot)

    # 3. Utilities (CRAHs and PDUs)
    for i in range(4):
        add_box(f"CRAH-{i+1}", "IfcUnitaryEquipment", (1200, 2400, 2200), (1000, 5000 + i*4000, 0), "AIRCONDITIONINGUNIT")
        add_box(f"PDU-{i+1}", "IfcElectricDistributionBoard", (800, 800, 2000), (20000, 5000 + i*4000, 0))

    # 4. Sprinkler Grid (104 Heads)
    for ix in range(13):
        for iy in range(8):
            add_box(f"SPR-{ix}-{iy}", "IfcFireSuppressionTerminal", (100, 100, 100), (ix*2000 + 1000, iy*3000 + 1500, SOFFIT-25), "SPRINKLER")

    # 5. Routed Services (Bypassing conflicts)
    # Tray
    add_box("Tray-Main", "IfcCableCarrierSegment", (25000, 600, 100), (12500, 3000, 2900), "CABLETRAYSEGMENT")
    for i, y in enumerate([3000, 6600, 10200, 13800]):
        add_box(f"Tray-Row-{i}", "IfcCableCarrierSegment", (25000, 600, 50), (12500, y, 2900), "CABLETRAYSEGMENT")
    # Busway
    add_box("Busway-Main", "IfcCableCarrierSegment", (25000, 100, 100), (12500, 4000, 2750), "NOTDEFINED")
    for i, y in enumerate([4000, 7600, 11200, 14800]):
        add_box(f"Busway-Row-{i}", "IfcCableCarrierSegment", (25000, 100, 100), (12500, y, 2750), "NOTDEFINED")
    # Pipe
    add_box("CHW-Main", "IfcPipeSegment", (25000, 200, 200), (12500, 2000, 2620))
    for i, y in enumerate([2000, 5600, 9200, 12800]):
        add_box(f"CHW-Row-{i}", "IfcPipeSegment", (25000, 200, 200), (12500, y, 2620))

    model.write(output_path)

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "output/model.ifc"
    create_model(path)
