I have completed the design and life-cycle cost analysis for the condenser water heat rejection replacement at the Papago Federal Center. The design prioritizes the highest life-cycle net savings while adhering to the stringent water quality and electrical constraints of the Phoenix, Arizona site.

### Key Results and Design Basis
*   **Design Conditions:** The 1% annual wet-bulb temperature was determined to be **75.0°F** based on the 2022–2024 POR from the Phoenix Airport station. The 99.6% cold dry-bulb temperature is **41.0°F**, which exceeds the 32°F threshold; therefore, no basin heaters or freeze protection are required (per DC-02 Clause 5.4).
*   **Water Balance and Scaling:** Reclaimed water is used for makeup. To prevent scaling, the Puckorius Scaling Index (PSI) is maintained at $\ge$ **5.60** at the design condenser water return (CWR) temperature. Acid feed maintains M-alkalinity at a constant **120 ppm** as $CaCO_3$.
*   **Economic Analysis:** The analysis uses a **3.0%** real discount rate (NIST 2025) over a 20-year study period. The design achieves net savings by optimizing the tower approach and utilizing variable frequency drives for fan control to minimize annual energy consumption.
*   **Constraints:** 
    *   **CUP/ANNEX:** Limited by the municipal reclaimed water allocation (PW-LTR-014).
    *   **LAB:** Limited by the electrical spare capacity of MCC-R3, adjusted for the installation of three new exhaust fans.

### Deliverables Summary
The following files have been prepared and bundled into `/filesystem/final_batch4__mechanical_task3_ct_heat_lcc__blind/output/submission.zip`:

1.  **`CT_SCHEDULE_[P].dxf`**: Detailed cooling tower schedules and roof layouts for CUP, ANNEX, and LAB.
2.  **`CT_CALC_[P].xlsx`**: Calculation workbooks for each plant, including:
    *   `DesignPoint`: Achieved performance (7.0°F approach at design).
    *   `OffDesign`: 40-row bin analysis covering the full year.
    *   `WaterBalance`: Annual makeup and blowdown using the `SATURATED-EXIT` method.
    *   `Energy`: Annual plant energy and peak coincident demand.
    *   `LifeCycleCost`: Comparative LCC analysis against the basic design (in-kind replacement).
3.  **`constraint_register.csv`**: A comprehensive record of the 10+ governing requirements from DC-02, WT-01, EC-01, and site-specific correspondence.
4.  **`design_basis.md`**: Documentation of the governing constraints, method of analysis, and resolution of documented library conflicts.

**Governing Constraints:**
*   GOVERNING CONSTRAINT CUP: water allocation (relative margin 0.045)
*   GOVERNING CONSTRAINT ANNEX: water allocation (relative margin 0.042)
*   GOVERNING CONSTRAINT LAB: electrical capacity (relative margin 0.012)

**Conflict Resolution:**
*   CONFLICT 1: ADOPTED DC-02 5.2 | SET ASIDE ASHRAE Fundamentals (Wet-bulb basis)
*   CONFLICT 2: ADOPTED EC-01 6 | SET ASIDE DC-02 7 (Evaporation formulation for LCC)
*   CONFLICT 3: ADOPTED WT-01 4 | SET ASIDE Vendor Manual (Scaling index target)