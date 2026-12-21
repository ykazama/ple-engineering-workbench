I have completed the roof deck design for Building A of the DC-2 Helena data centre. The design addresses gravity loads (including snow drifts), wind uplift, and lateral diaphragm forces for a 240 ft by 180 ft building footprint.

### Key Deliverables
- **Submission Archive**: `/filesystem/final_batch4__structural_task7_roof_deck_design__blind/output/submission.zip`
  - `deck_design.xlsx`: Detailed design zones, design basis values, drift calculations, and diaphragm analysis results.
  - `roof_deck_plan.dxf`: Roof framing and deck zoning plan.
  - `constraint_register.xlsx`: Summary of governing requirements from EOR-DC-RD-01 and LAT-2026-003.
  - `design_basis.md`: Narrative of the design approach and document reconciliation.

### Key Design Results
- **Deck Selection**: A single zone **Z1** covers the entire roof using **20-gage** steel deck.
- **Attachment**: Support pattern **36/7** (fasteners at 6" OC) with **4 screw sidelap connectors** per 6 ft span. This configuration was selected to satisfy the high shear demands and corner wind uplift.
- **Loads**:
  - **Flat Roof Snow ($p_f$)**: 43.7 psf (based on $p_g = 63$ psf, $C_e=0.9$, $C_t=1.0$, $I_s=1.1$).
  - **Snow Drifts**: Peak surcharges calculated for MEP-PH-1 (104 psf), SCR-N (65 psf), and Parapets (34 psf).
  - **Seismic**: Diaphragm design force $F_{px}$ based on an effective seismic weight of 26.7 psf (including 20% snow).
- **Diaphragm Analysis**: The roof is classified as a **Semi-Rigid Diaphragm**. The analysis accounted for the significant stiffness asymmetry in the X-direction (BF-X1/X2 at 110 kip/in vs BF-X3/X4 at 36 kip/in), with forces limited by the **38.0 kip chord splice** and **58.0 kip collector splice** capacities specified in LAT-2026-003.
- **Wind**: Velocity pressure $q_h = 29.9$ psf, with uplift zones determined using a width parameter $a = 12.8$ ft.

The design ensures all strength and serviceability limits are met while minimizing installation complexity by utilizing a uniform deck gage and fastening pattern across the roof.