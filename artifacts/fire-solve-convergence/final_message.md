To: Sartaj Bhatia, Mulshi Simulation Labs
From: Engineering Review
Date: 10/10/2025
Subject: **Disposition on Ocotillo Desert-Fire Case (CFDME-2025-041) – Attempt 3 and Authorization for Attempt 4**

### 1. Evaluation of Steady-Solve Attempt 3
Steady-solve Attempt 3 (Log: `log.solve_20251009_attempt3.txt`) reached a residual plateau that confirms the problem is inherently unsteady.
*   **Theoretical Basis:** For a fire diameter ($D^*$) of 3.76 m (derived from 30.1 MW HRR), the expected puffing frequency is **0.77 Hz** with a characteristic period of **1.30 s**.
*   **Run Results:** Attempt 3 exhibited oscillations in the plume centerline probes (T and Uz) with an observed period of **1.15 s**.
*   **Residual Plateau:** $U_x \approx 6.4 \times 10^{-4}$ and $p \approx 2.5 \times 10^{-5}$.
*   **Comparison:** The observed period (1.15 s) is **11.54%** shorter than the theoretical value (1.30 s).
*   **Determination:** A steady solution **does not exist** for this problem. Buoyant fire plumes are inherently non-stationary; Attempt 3 was a non-conforming bring-up device. The remainder of the setup conforms to standards, but the use of a steady-state solver for production is the primary non-conforming item.

### 2. Authorization for Attempt 4 (Transient)
The following time-control settings are authorized for Attempt 4, adhering to the firm's reference ceilings for wildfire scenarios:
*   **Shortest End Time:** **34.00 s** (calculated as 20 periods of 1.30 s plus an 8.00 s initial transient).
*   **Largest Write Interval:** **0.1300 s** (set at $T/10$ to satisfy statistical sampling standards).
*   **Comparison with Mulshi's Block:**
    *   `endTime`: **34.00** vs 2000 (iterations)
    *   `deltaT`: **Adjustable (maxCo 0.9)** vs 0.01 (fixed)
    *   `writeInterval`: **0.1300** vs 100 (iterations)
    *   `adjustTimeStep`: **yes** vs no
*   **Mesh & Verification:** Attempt 4 will run on the **FINE mesh (~11.2M cells)**. Verification covers LES resolution ($D^*/dx = 7.5$) and Pope index (84%) on the revC geometry. It does **not** cover the secondary effects of the revD parapet added to the roof.
*   **Carry-Forward:** The inlet settings ($U_{ref} = 8.0$ m/s, $Z_{ref} = 6.1$ m, $z_0 = 0.03$ m, Direction 240°) and the EDC combustion/fvDOM radiation models are approved.

### 3. Cost Analysis (Solver Wall Clock)
Based on the firm's projection basis (linear scaling from the 40.00 s transient "run of record" on the FINE grid):
*   **Authorized Case (34.00 s):** **4h 53m**.
*   **Full Matrix (6 cases per SOW 3.1):** **29h 20m**.
*   **Basis Check:** This projection can be met assuming the Borrego cluster performance remains consistent with the study run. The implied average time step of $\sim 2.2 \times 10^{-3}$ s at a Courant margin of 0.9 is sufficient for stability.
*   **Attempt 3 Consumption:** Attempt 3 consumed **6h 41m**. This is roughly **1.37 times** the cost of a single authorized transient case. 
*   **Usability:** The Attempt 3 final field is usable as an initial condition for Attempt 4 to accelerate the clearing of the initial transient.

**Reviewer:** Marguerite Falk, PE (AZ PE #42798)
**Stamp Block:** This document is a technical disposition issued under the authority of the Technical Director. The analysis described herein is governed by the CFDME Quality Assurance program and the stamp boundary conditions defined in `CFDME_Validation_Procedure_rev2.pdf`.

**File Delivered:** `/filesystem/CFDME-2025-041_transient_solve_disposition_revA.docx`