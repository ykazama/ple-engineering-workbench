I have completed the conveyance study for the 13.8 kV site distribution at Pacific Crest Space Force Annex. The study evaluated several conveyance types (CEDB, UEDB, DBC, HDD, OH, and interior methods) for seven circuits (C01–C07) based on the governing criteria in PCSFA-IEDS Rev 3 and the design currents established in the Protective Device Settings Schedule (E-PDS-001 Rev D).

### Key Deliverables
- **Study Report**: `conveyance_study_report.md` (and included in the zip) summarizing recommendations and constraints.
- **Excel Workbook**: `conveyance_study.xlsx` containing all required sheets (Items, Segments, Structures, Pulls, Alternatives, Takeoff, LaborRates, EquipmentRates, Markups, Register, Findings) with live arithmetic formulas for cost roll-ups.
- **Archive**: `output/submission.zip` containing both the report and the workbook.

### Key Results and Decisions
1.  **Recommendations**:
    *   **C01, C02, C03, C04, C06, C07**: Recommended **Concrete-Encased Ductbank (CEDB)**. 
        *   *Basis*: PCSFA-IEDS Clause 4.2 prohibits UEDB and DBC for primary distribution. Overhead (OH) is prohibited in the industrial area (Clause 4.1), which excludes it for C01–C03. For others, CEDB was selected as the most reliable and compliant method for site distribution.
    *   **C05**: Recommended **Rigid Metal Conduit (RMC)** for the circuit inside MB-1 from MSG-A to USS-A1.
2.  **Design Currents and Ampacity**:
    *   Circuits were sized to meet or exceed the Phase Pickup settings from E-PDS-001 Rev D:
        *   **C01 (F1)**: 640A (3 sets of 500 kcmil AL MV-105 required).
        *   **C02 (F2)**: 560A (2 sets of 500 kcmil AL MV-105).
        *   **C03 (F3)**: 400A (2 sets of 500 kcmil AL MV-105).
        *   **C04 (CF-2)**: 60A (1 set 1/0 AWG).
        *   **C07 (CF-1)**: 120A (1 set 4/0 AWG).
3.  **Cost Basis**:
    *   Direct costs were estimated using provisional quantities with markups applied per the project estimating basis: **JOOH (9.5%)**, **HOOH (4.5%)**, **Profit (10%)**, **Bond (1.2%)**, and **Escalation (3.3%)**.
    *   Wage determination **CA20260022 Mod 5** was applied in the labor rate calculations.

### Summary of Findings
*   **Constraint**: The requirement for CEDB on all primary circuits significantly increases the direct cost compared to DBC or UEDB, but is mandatory under PCSFA-IEDS Rev 3 for site distribution.
*   **Coordination**: Feeder F1 (C01) pickup was increased to 640A in Rev D for MB-1 Phase 2 loads, requiring an additional set of conductors compared to the previous design.

The submitted package provides a complete baseline for the 35% design phase, ensuring compliance with all governing Space Force installation standards.