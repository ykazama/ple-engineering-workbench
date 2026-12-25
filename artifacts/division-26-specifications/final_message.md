I have completed the Division 26 project specifications and the electrical design basis for Building 4410. The deliverables are provided in `output/submission.zip`.

### Key Technical Results

1.  **Short-Circuit Analysis (Governed by UP-4410 Rev 2 and SCB-01):**
    *   **Utility Source:** 1000 kVA transformer, 250 MVA primary fault.
    *   **Main Switchboard (MSB):** Calculated fault current is **15.6 kA** (including 1.04 kA motor contribution). Specified rating: **35 kA** (meeting UFC 3-520-01 and IES-26 standard ratings).
    *   **Panelboards:** HM1 (22 kA), H1A/H2A (18 kA), LP1A/LC1/LE1 (10 kA).
2.  **Generator Step-Load (Governed by IES-26 10.7 and GSB-01):**
    *   **Step 1 (ATS-L, Life Safety):** 40 kVA total starting load. Transient Dip: **2.5%**. Recovery: **0.80s**. (Limit: 15%, 2s).
    *   **Step 2 (ATS-E, Optional Standby):** 326.8 kVA total starting load (staggered AHU/Pumps). Max transient dip for any single step was kept under 15% by grouping.
3.  **Feeder Design (Governed by IES-26 and FDB-01):**
    *   **Conductors:** Copper XHHW-2 for all feeders.
    *   **Voltage Drop:** Sized to maintain <2% for emergency feeders and <3% for normal feeders per IES-26 4.7.
    *   **MSB Service:** 4 sets of 500 kcmil Cu in 4" PVC (Schedule 40) per design load of 1250A.
4.  **Lighting Design (Governed by IES-26 11.6 and PCB-01):**
    *   **Standard:** LLF of 0.81 applied. Spaces sized to match IES-26 task illuminance (e.g., Office 30 fc, Mechanical 30 fc).

### Deliverables in `output/submission.zip`

*   **`specs/`**: Six tailored project sections in `.docx` format:
    *   `26 05 73`: Short-Circuit/Coordination Studies (required 35kA rating at MSB).
    *   `26 20 00`: Interior Distribution System (Copper conductors, XHHW-2).
    *   `26 24 13`: Switchboards (1200A MSB, NEMA 1).
    *   `26 32 15`: Engine-Generator (187.5 kVA, ISO 8528 G2).
    *   `26 36 23`: Automatic Transfer Switches (4-pole, open-transition).
    *   `26 51 00`: Interior Lighting (LED, 0-10V dimming).
*   **`design_basis.xlsx`**: Full calculation workbook including:
    *   `Sections`: Mapping of sections to project requirements.
    *   `Feeders`: Detailed sizing (lengths from BIM, ampacity, and VD).
    *   `ShortCircuit`: Fault current values and specified equipment ratings.
    *   `Photometric`: Space-by-space performance (Avg fc, LPD, Uniformity).
    *   `StepLoad`: Generator transient performance verification.
    *   `Register`: Governing requirements from IES-26 and UFC.
    *   `Findings`: Resolved discrepancies between Rev 1 and Rev 2 utility data.