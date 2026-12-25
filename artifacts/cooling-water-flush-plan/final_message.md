The Process Cooling Water (PCW) flushing, cleaning, and passivation programme for the Tull Creek Data Hall has been developed and documented in the turnover package. The campaign covers eight circuits (C1–C8) defined by the tie-in points on the P&ID and isometric drawings (M-PID-101 to 104 and M-ISO-201 to 204).

### Key Technical Results:
- **Hydraulics:** The flushing duty is governed by the 4.0 ft/s minimum velocity requirement for circuits with cold-plate or plate heat exchanger components (C2, C3, C5, C6) and 2.0 ft/s for others, as per Spec 23 25 16 cl.3.3. The rented FS-1200 skid provides sufficient head (up to 120 ft w.c.) to meet these flows against the calculated circuit resistance.
- **Chemistry:** The programme utilizes CL-100 for chemical cleaning and IN-300 (Nitrite-based) for passivation, consistent with UFC 3-230-13 and VD-06. Passivation is held for a minimum of 24 occupied hours to ensure film formation.
- **Water & Discharge:** Total programme water consumption is managed within the 540,000-gallon sewer discharge cap (RFI-031). Rinse endpoints are determined using the exponential displacement model (Spec cl.3.6), ensuring conductivity returns to within the acceptance band of the makeup water (7.6 pH, 615 µS/cm per SW-02).
- **Compliance:** Every circuit was verified against its governing constraint. The binding constraint for the larger circuits (C1) is the available pump head at the required flush flow, while for smaller branch circuits (C7, C8), the rinse endpoint duration governs the occupancy.

### Deliverables under `/filesystem/final_batch4__mechanical_task5_pcw_flush_mop__blind/output/`:
- `submission.zip`: The complete turnover package containing:
    - `flush_plan.csv`: Hydraulic and volumetric plan for all 7 stages per circuit.
    - `chemistry_plan.csv`: Detailed chemical dosing and application criteria.
    - `acceptance_matrix.csv`: Thresholds for RINSE, PASSIVATION, DISCHARGE, and TURNOVER gates.
    - `schedule.csv`: Sequence of activities, crew assignments, and water draw profile.
    - `resources.json`: Fleet assignment, cost breakdown (total USD), and chemical order lead times.
    - `constraint_register.csv`: Audit trail of requirements from Spec 23 25 16, UFC 3-230-13, and site memos.
    - `MOP.md`: Execution narrative and design basis with governing margins.

All values were computed according to the thermodynamics and fluid flow standards (DOE-HDBK-1012/3-92) and project-specific conventions.