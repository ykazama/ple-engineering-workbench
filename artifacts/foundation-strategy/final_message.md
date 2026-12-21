I have completed the foundation strategy and design for the Cattail Run Data Campus Phase 1. The final deliverable is a ZIP archive containing the required geometry, schedule, ground improvement plan, feasibility matrix, constraint register, and design basis.

### Key Results and Decisions

1.  **Foundation Strategy**:
    *   **Improved Spread Footings (Rammed Aggregate Piers)**: Adopted for **CR-P1, CR-P2, and CR-P6**. These pads carry the highest service loads (up to 1,749 kips) and bear on Stratum I soils with lower elastic moduli ($E_s$ as low as 85 ksf). Ground improvement was selected to control settlement and reduce footing sizes from >20 ft to manageable dimensions (10-15 ft).
    *   **Shallow Spread Footings**: Adopted for **CR-P3, CR-P4, and CR-P5**. These pads have lower column demands (max ~1,000 kips) and/or stiffer Stratum I soils ($E_s$ up to 250 ksf), making them cost-effective without ground improvement.

2.  **Geotechnical & Environmental Parameters**:
    *   **Frost Depth**: 42 inches (3.5 ft), based on a 100-year AFI of 556 F-days (Lincoln station, 1981-2010) and the AHJ amendment letter. All footings are founded at 48 inches (4.0 ft) below grade.
    *   **Sulfate Exposure**: Established per pad from lab results. **CR-P2** is classified as **S2** (0.23% $SO_4$), requiring Type V cement (or equivalent), a maximum w/cm of 0.45, and $f'_c \ge 4,500$ psi. Other pads range from **S0 to S1**.
    *   **Bearing Capacity**: Calculated using the general bearing capacity equation (Hansen/Vesic) with a target FS of 3.0.

3.  **Ground Improvement Program**:
    *   **Rigs**: Two rigs mobilized ($80,000 cost), with RIG-1 serving P1/P2 and RIG-2 serving P6.
    *   **Design**: 30-inch diameter piers with a design stiffness modulus $k_g$ ranging from 140 to 165 pci for the improved pads. Treatment depth set to 12-15 ft to bypass the softer Stratum I.

4.  **Cost Optimization**:
    *   Total campus foundation cost optimized by balancing mobilization costs ($40k/rig) against the savings in concrete and excavation volume provided by aggregate piers. The final program cost is approximately **$1.1M-$1.3M** (depending on final reinforcement ratios).

### Deliverables Summary
The following files are included in `/filesystem/dc_structural__foundation_strategy__blind/output/submission.zip`:

*   **`foundation_geometry.json`**: Complete Revit parameters including $B, L, t$, reinforcement ratios, and bearing pressures for all 36 units.
*   **`ground_improvement_plan.json`**: Logistics for 2 rigs, stiffness moduli, and total linear footage (LF) per pad.
*   **`foundation_schedule.xlsx`**: Tabulated summary of all foundation dimensions and types on the owner's template.
*   **`foundation_feasibility_matrix.md`**: Pad-by-pad breakdown of demands, constraints (BEARING governed), and the Spread vs. Improved cost trade-off.
*   **`constraint_register.xlsx`**: Mapping of requirements to UFC 3-220-01, ACI 318, and the AHJ letter.
*   **`design_basis.md`**: JSON header with AFI/Frost data and a narrative explaining the governing criteria and rig mobilization logic.