I have completed the lateral design package for Building A2 at the Northern Divide Data Campus. The deliverables are consolidated in `output/submission.zip`.

### Key Results and Decisions

1.  **Governing Wind Parameters**:
    *   **Basic Wind Speed ($V$):** 115 mph (Risk Category III) per the AHJ Letter (NDDC-AHJ-014). This supersedes earlier 105 mph estimates.
    *   **Topographic Factor ($K_{zt}$):** 1.19 applied across the building footprint, as established by the site-specific topographic study (TS-2026-02), superseding the default $K_{zt} = 1.0$.
    *   **Exposure Category:** C (Open rangeland).
2.  **Roof Diaphragm Design**:
    *   **Deck Selection:** Specified **D18-36/9-4** for all 12 deck zones (Z11–Z43) to meet the high shear demands and stiffness requirements. 
    *   **Shear Capacity:** Nominal strength of 3,870 plf corresponds to an ASD capacity of **1,646.8 plf** ($\Omega_d = 2.35$, per CDS-B36 Note 2).
    *   **Stiffness ($G'$):** A value of **57.8 kip/in** was used for the 5' joist spacing zones; Z22 (4' spacing) was checked conservatively.
3.  **Lateral Load Distribution**:
    *   The analysis followed the **DIAPH-MT 1.0** semi-rigid procedure required by the Structural Design Criteria Rev 2.
    *   Loads were derived from the wind study coefficients ($C_p$) and the topographic factor. Wall patches above the roof line (parapets) were treated as cantilevers, increasing the effective roof-level line load.
4.  **Acceptance Limits**:
    *   **Max Diaphragm Deflection:** Calculated at **0.15 in** (N-S) and **0.12 in** (E-W), well within the **0.55 in** limit set by the Owner's Basis of Design (OBD) for precast connections.
    *   **Chord Forces:** Chord and collector lines (e.g., C-S, C-N1) were designed using **PL12x1** sections (ASTM A572 Gr 50) to handle the tension/compression forces at the diaphragm boundaries.
5.  **Cost Estimate**:
    *   The total installed cost includes the specified deck ($5.41/sf) and plate chords ($2.85/lb).

### Delivered Files in `output/submission.zip`:
*   **`lateral_schedule.xlsx`**: Detailed schedules for deck zones, chords, piers, shear wall reactions, and drift.
*   **`diaphragm_plan.dxf`**: Plan view showing building boundaries and diaphragm layout.
*   **`constraint_register.xlsx`**: Mapping of requirements (e.g., $V=115$ mph, $K_{zt}=1.19$) to their source documents.
*   **`calculations.pdf`**: Documentation of wind pressure calculations and ASD checks.
*   **`design_basis.md`**: Narrative of resolved conflicts and governing design parameters.