I have delivered the Phase 1 foundation strategy for the Cattail Run Data Campus. The complete submission is located at `/filesystem/dc_structural__foundation_strategy__blind/output/submission.zip` and contains the required six files.

### Key Technical Results:
*   **Frost Protection:** Based on the NOAA NCEI Air-Freezing Index (AFI) for station USC00444909 (Lincoln, VA), the 100-year AFI is **556 F-days**. This exceeds the 500 F-day threshold, establishing a **minimum frost depth of 42 inches** per the Loudoun County AHJ amendment letter.
*   **Concrete Durability:** Stratum I soil analysis identified water-soluble sulfate levels of **0.23% (CR-P2)** and **0.26% (CR-P6)**, triggering **Sulfate Exposure Class S2** (ACI 318). These pads require concrete with $f'_c \ge 4500\text{ psi}$ and a maximum $w/cm$ ratio of 0.45. Other pads (S0/S1) use $f'_c = 3000\text{--}4000\text{ psi}$.
*   **Geotechnical Factors of Safety:** Per UFC 3-220-01 Table 2-3, a Factor of Safety of **3.5** was applied to bearing capacity for "Light Industrial, Public" occupancy (P1, P2, P3, P6), **3.0** for "Apartments, Office" (P4), and **2.5** for "Warehouse" (P5).
*   **Foundation Strategy:** 
    *   **Spread Footings:** Deployed on pads CR-P1, CR-P3, CR-P4, and CR-P5.
    *   **Improved Spread Footings (Rammed Aggregate Piers):** Deployed on pads **CR-P2 and CR-P6** to address higher bearing demands and settlement constraints. 
    *   **Mobilization:** One rig is mobilized to serve both improved pads, optimizing the \$40,000 mobilization fee.
*   **Shear-Wall Stability:** Wall footings (W1) are sized to maintain the resultant within the middle third (eccentricity $e \le B/6$) and satisfy a sliding factor of safety using two-thirds of the effective friction angle as the base interface friction.

### Delivered Files in `submission.zip`:
- `foundation_geometry.json`: Revit-ready parameters for all 36 foundations.
- `ground_improvement_plan.json`: Aggregate pier specifications and rig schedule.
- `foundation_schedule.xlsx`: Detailed foundation schedule on the owner's template.
- `foundation_feasibility_matrix.md`: Comparative analysis of spread vs. improved options for each pad.
- `constraint_register.xlsx`: Mapping of requirements to governing clauses (e.g., UFC 3-220-01, ACI 318, BoD Rev 3).
- `design_basis.md`: Comprehensive narrative and summary JSON block.