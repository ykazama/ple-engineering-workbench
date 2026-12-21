I have completed the device takeoff and priced bill of materials for Data Hall 1. The takeoff was performed according to the criteria manual, incorporating the changes from **Addendum No. 02**, which deleted two duplex receptacles and added two quadraplex receptacles in grid bay A1.

### Key Deliverables
- **`takeoff.csv`**: Contains the exact counts per device type mark.
- **`locations.csv`**: Provides the distribution of devices by sheet, type mark, and condition.
- **`bom.csv`**: The priced bill of materials. It includes attribution rows for the work required and purchase rows for the quantities to be bought (including 5% owner's spare stock and rounding to whole cartons).
- **`register.csv`**: The regulatory compliance register mapping requirements to their governing clauses.
- **`basis.md`**: Documentation of the counting methodology, governing issues (Addendum 2), and assembly selections.
- **`submission.zip`**: The final archive containing all the above files.

### Key Results
- **Addendum 02 Impact**: Replaced 2 Duplex Receptacles (R1) with 2 Quadraplex Receptacles (R2) in grid bay A1.
- **Condition Split**:
  - `DRY-STUD`: Standard partitions (A-102).
  - `RATED-2HR`: Rated walls requiring `ACC-FIRESTOP-PAD`.
  - `DAMP`: Vestibule and CRAH areas requiring `DEV-GFCI-20` and weather-resistant hoods.
  - `CEILING` / `ACCESS-FLOOR`: Specifically for fire alarm detectors and floor boxes.
- **Pricing**: Applied the negotiated band rates based on the total REQUIRED quantity per item. The **Basket Total** (the cost of the work required) is calculated from the attribution rows.
- **Purchase Requirements**: Purchase quantities include a 5% spare stock and are rounded up to the nearest carton (e.g., 25 for boxes, 10 for devices/covers).

The deliverables are located at:
`/filesystem/final_batch4__electrical_task17_ec_0205_d100__blind/output/submission.zip`