# BioLabMate v0.2.0 Roadmap

BioLabMate v0.2.0 development starts from the `v0.2.0-dev` branch. The v0.1.0 tag remains unchanged as the macOS-validated MVP baseline.

## Goal

The primary v0.2.0 goal is to add a PCR master mix calculator for undergraduate teaching and portfolio demonstration.

## Planned Scope

- Add a PCR master mix calculation module.
- Calculate water volume from reaction volume minus listed per-tube component volumes.
- Calculate total reaction count from sample count and replicate count.
- Apply overage percentage to total master mix volumes.
- Save PCR records to the existing SQLite history.
- Export PCR inputs and results to Excel with the existing report structure.

## Out Of Scope For v0.2.0

- 96-well plate layout.
- Lane map.
- PCR protocol automation.
- LIMS, GMP, audit trail, electronic signature, or SOP replacement behavior.

## Validation Status

- macOS v0.1.0 source launch, manual UI test, and one-dir package launch passed.
- Windows remains pending. GitHub Actions can build a Windows artifact in the future, but real Windows manual UI validation is still required.

## Boundary

BioLabMate v0.2.0 remains a learning and portfolio project. It does not replace official laboratory SOPs, GMP systems, LIMS systems, or authorized review. Demo data are simulated and calculation results require human checking.
