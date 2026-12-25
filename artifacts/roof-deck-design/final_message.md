I have completed the structural design of the roof deck for Building A of the DC-2 Helena data centre. The design addresses gravity loads (including snow drifts), wind uplift, and lateral diaphragm forces for the 240 ft by 180 ft facility.

### Key Results and Design Decisions
- **Deck Selection**: A two-zone design was implemented to balance cost and performance. 
    - **Zone Z1 (Interior)**: 22-gage B-36 deck with a 36/4 support pattern and 3 sidelap screws per span.
    - **Zone Z2 (Perimeter, 30' wide)**: 20-gage B-36 deck with a 36/7 support pattern and 3 sidelap screws per span to handle higher uplift pressures and collector force transfer.
- **Loading Basis**:
    - **Balanced Snow**: $p_f = 43.7$ psf (based on $p_g = 63$ psf, $C_e = 0.9$, $C_t = 1.0$, $I_s = 1.1$).
    - **Seismic**: Effective seismic weight $W_p = 26.7$ psf (including 20% snow). Total diaphragm force $F_{px} = 195.3$ kips ($C_s = 0.169$ for $R = 3.25$).
    - **Wind**: Design wind forces of 118 kips (X) and 152 kips (Y).
- **Diaphragm Performance**: The diaphragm is classified as **Semi-rigid**. Distribution to the eight perimeter braced frames was calculated using the provided frame stiffnesses (ranging from 18 to 68 kip/in). The maximum collector force is approximately 55 kips, staying within the 58-kip splice capacity limit.
- **Drift Management**: Peak snow drift surcharges were calculated for MEP-PH-1 (75.9 psf), SCR-N (33.9 psf), Parapet (34.0 psf), and RTU-1 (111.7 psf). These are accommodated by the 20-gage perimeter deck and joist spacing.

### Deliverables
The following files have been generated and bundled into `/filesystem/final_batch4__structural_task7_roof_deck_design__blind/output/submission.zip`:

1.  **`deck_design.xlsx`**: Contains the full schedule of zones, design basis parameters, drift calculations, calculation summaries for each zone/scenario, and the bill of materials (BOM).
2.  **`roof_deck_plan.dxf`**: A framing and deck zoning plan showing the extents of the 20-gage and 22-gage regions.
3.  **`constraint_register.xlsx`**: A record of the governing clauses from the Structural Design Criteria (EOR-DC-RD-01) and Lateral Analysis Report (LAT-2026-003).
4.  **`design_basis.md`**: A detailed narrative of the analysis methodology, load path, and structural assumptions.

The design satisfies all documented strength and serviceability requirements while minimizing costs by utilizing 22-gage deck in the large interior region.