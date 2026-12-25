I have completed the technical note required to resolve the "Resolution-basis" Item 4 on the Ocotillo peer-review checklist. The note settles the technical questions regarding the LES resolution and provides the specific path to closure for Marguerite Falk, PE.

### Deliverable
*   **Word Note:** `/filesystem/CFDME-2025-041_resolution_note_revA.docx`

### Key Results and Technical Basis
*   **Plume Resolution Index ($D^*/dx$):** The index lands at **7.52** (reported as 7.5 in the verification logs).
    *   **Basis:** Characteristic plume diameter $D^* = 3.76\text{ m}$ (calculated at $Q = 30.1\text{ MW}$ and standard atmosphere) and a fine-grid cell size $dx = 0.5\text{ m}$.
    *   **Status:** The result is within the required **5 to 10 band** per *QA Verification Standard rev 3, §5.1*.
*   **Resolved Energy (Pope Index):** The resolved-TKE fraction on the fine grid is **0.84 (84%)**.
    *   **Basis:** This exceeds the **80% minimum** required by the firm standard.
    *   **Probe Location:** The figure was taken at a centerline probe **$0.75 D^*$ (~2.8 m)** above the fire source, which is correctly within the buoyancy-dominated region.
*   **Site Condition Sensitivity:**
    *   The site at **Avra Valley** (~730m elevation) has a lower air density ($\sim1.035\text{ kg/m}^3$) than the standard values used for verification ($1.204\text{ kg/m}^3$).
    *   At site conditions, $D^*$ increases to **~3.88 m**, raising the resolution index to **~7.76**. The current verification is therefore conservative.
*   **Resolution Acceptance:** Acceptance rests on meeting both the $D^*/dx$ band and the Pope Index threshold. These are firm-wide criteria; **no project-specific decision is required from Marguerite** regarding this basis.

### Closure Recommendation
Item 4 **cannot close yet** solely on this note; it requires a formatting change to the report. To settle the item, the resolution metrics ($D^*$, $dx$, $D^*/dx$, and Pope fraction) must be moved from **Appendix C** into the body of **Section 6**, as strictly required by *QA Verification Standard rev 3 §6*. No new simulations are required. Once these values are moved to the report body, Marguerite can sign off on Phase 1 rev B.