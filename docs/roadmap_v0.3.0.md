# BioLabMate v0.3.0 Roadmap

BioLabMate v0.3.0 development starts from the `v0.3.0-dev` branch. The v0.1.0 tag remains unchanged as the stable macOS-validated MVP baseline.

## Goal

The primary v0.3.0 goal is to add a minimal Plate / Lane Map planning module for undergraduate lab layout practice.

## Planned Scope

- Add a 96-well plate layout calculator.
- Support 8 rows (`A` to `H`) and 12 columns (`1` to `12`).
- Support sample prefix, sample count, replicate count, Blank count, Positive Control count, and Negative Control count.
- Fill wells in row-major order from `A1` to `H12`.
- Reject layouts that exceed 96 wells.
- Display the 96-well table in the desktop UI.
- Save plate map records to SQLite history.
- Export plate map inputs and results to Excel.

## Out Of Scope For v0.3.0

- Advanced 96-well plate design modes.
- Drag-and-drop well editing.
- Gel electrophoresis lane image rendering.
- LIMS, GMP, audit trail, electronic signature, or SOP replacement behavior.

## Validation Status

- macOS v0.1.0 source launch, manual UI test, and one-dir package launch passed.
- v0.2.0-dev added PCR master mix planning.
- Windows remains pending. GitHub Actions can build a Windows artifact in the future, but real Windows manual UI validation is still required.

## Boundary

BioLabMate v0.3.0 remains a learning and portfolio project. It does not replace official laboratory SOPs, GMP systems, LIMS systems, or authorized review. Demo data are simulated and calculation results require human checking.
