I have designed and delivered a phased data-center campus model that satisfies the 17 binding requirements for the `p6_002` site.

### Deliverables
- **BIM Model**: `submission/model.ifc`
- **Design Logic**: `solution.py` (generation script)

### Key Design Decisions
- **Site Layout**: The campus is divided by wetlands (`WET1` and `WET2`). Data Hall Phase 1 (`DH_P1`) is located in the southern developable area, while Phase 2 (`DH_P2`) is in the northern area. A central corridor at $X \approx 180$ is used for the main access road and medium-voltage utilities.
- **Building Program**:
  - `DH_P1` & `DH_P2`: Each 4,500 $m^2$ footprint, 2 storeys, providing 9,000 $m^2$ GFA (exceeding the 7,200 $m^2$ minimum).
  - `SUB`: 1,000 $m^2$ (Phase 1).
  - `GEN`: 500 $m^2$ (Phase 1), placed with a 28m separation from occupied structures.
  - `CTP`: 800 $m^2$ (Phase 1).
  - `BRM`: 300 $m^2$ (Phase 1), strategically placed to provide acoustic screening.
  - `RET`: 2,000 $m^2$ (Phase 1), sized to handle 11.8% of the total 14,060 $m^2$ impervious area.
- **Compliance**:
  - **Setbacks**: All buildings (except `RET` and `BRM`) respect the 18m lot-line setback.
  - **Wetlands**: Structures and roads are placed outside the wetland polygons and their 8m buffers. Medium-voltage cables cross the wetland where necessary.
  - **Acoustics**: Noise levels at receptors `R1` and `R2` are mitigated below 42.35 dB(A) by using `DH_P1`, `SUB`, and the `BRM` as acoustic barriers to block the line-of-sight from the `GEN` and `CTP` point sources.
  - **Phasing**: Phase 1 includes all essential services (`SUB`, `GEN`, `CTP`, `RET`, `BRM`) and the first data hall, allowing it to function as a standalone facility before Phase 2.

### Optimization Results
- **Road Length**: ~460 m.
- **MV-Cable Length**: ~560 m.
- **Total Objective**: Optimized by minimizing cable and road runs while prioritizing the narrow upland corridor for routing.

The IFC model contains the `DCD_Networks` property set on the `IfcSite`, including the JSON-encoded network geometry and the connectivity graph required by the contract.