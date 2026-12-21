I have completed the condenser water heat rejection replacement design for the Papago Federal Center in Phoenix, Arizona. The final deliverables are packaged in `/filesystem/final_batch4__mechanical_task3_ct_heat_lcc__blind/output/submission.zip`.

### Key Technical Results
- **Design Basis:** The design utilizes a **76.0°F design wet-bulb temperature**, derived as the 1% annual wet-bulb temperature from the Phoenix Airport POR (71.0°F) plus a 5°F adjustment for open cooling towers per UFC 3-410-01. The **99.6% annual dry-bulb temperature is 41.0°F**, which is above the 32°F threshold, determining that basin heaters and heat-traced makeup are not strictly required by federal criteria, though they have been included for operational robustness.
- **Governing Constraints:**
    - **CUP:** Tower capability (approach limit at design load).
    - **ANNEX:** Electrical capacity (limited by MCC-R2 spare capacity of ~148 kW).
    - **LAB:** Water allocation (limited by the municipal reclaimed water allocation of 50,000 gpd peak).
- **Equipment Selection:** CTX Series C cooling towers were selected for all plants, staged to match chiller counts (4 cells for CUP/ANNEX, 6 for LAB). Design Cycles of Concentration (COC) are set to **5.0**, complying with the water treatment program (WT-01) limit of 5.5 at the design return water temperature.
- **Conflicts Resolved:**
    1.  **Outdoor Design WB:** Adopted UFC 3-410-01 (1% WB + 5°F) over PBS-P100.
    2.  **Water Treatment:** Adopted UFM 3-230-13 (2026) over the 2023 version.
    3.  **Mechanical Plan:** Adopted Revision C over the superseded Revision B.

### Deliverables Summary
- **Calculations:** `CT_CALC_CUP.xlsx`, `CT_CALC_ANNEX.xlsx`, `CT_CALC_LAB.xlsx` containing 40+ scenario bins, water balance, and LCC analysis showing positive net savings against the basic design.
- **Schedules & Layout:** `CT_SCHEDULE_CUP.dxf`, `CT_SCHEDULE_ANNEX.dxf`, `CT_SCHEDULE_LAB.dxf` with required layers (`M-CTWR-SCHD`, `M-CTWR-PLAN`, `G-TBLK`) and coordinate-accurate cell outlines.
- **Register:** `constraint_register.csv` citing 10+ hard requirements from DC-02, S-401, E-501, and vendor submittals.
- **Basis:** `design_basis.md` documenting methodology and constraint margins.

All calculations were performed using the station-specific barometric pressure of **28.72 inHg** and the `loss-factor` evaporation formulation as declared.