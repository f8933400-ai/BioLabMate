# BioLabMate v0.3.0-dev Release Candidate Notes

## Project Positioning

BioLabMate is a local desktop toolkit for undergraduate biology lab calculation, simulated data practice, experiment record keeping, and Excel report export. v0.3.0-dev remains a learning and portfolio build.

## Current Features

- Dilution and solution preparation calculator.
- Microbial CFU calculator with simulated demo CSV import.
- Standard curve analyzer with regression, unknown prediction, chart generation, and export.
- PCR Master Mix calculator with per-reaction and total mix volumes.
- Plate / Lane Map module for minimal 96-well row-major layout planning.
- SQLite experiment history with input/result traceability.
- Excel export for module inputs, results, notes, and experiment metadata.

## v0.3.0-dev Additions

- Added 96-well Plate / Lane Map planning.
- Supports rows `A-H` and columns `1-12`.
- Supports sample prefix, sample count, replicate count, Blank count, Positive Control count, and Negative Control count.
- Fills wells row-major from `A1` through `H12`.
- Rejects layouts that exceed 96 wells with a friendly validation error.
- Shows both a 96-well table and a detailed result table in the desktop UI.
- Supports saving plate maps to history and exporting plate maps to Excel.

## Verified Locally

- `python -m pytest` passes locally.
- `python -m compileall src app.py` passes locally.
- MainWindow starts in a non-interactive smoke test with 7 pages.
- macOS source UI opens locally.
- Plate / Lane Map page opens locally.
- Plate / Lane Map default layout generation, over-capacity validation, history save, and Excel export have been checked locally.

Verified local environment:

- macOS
- Python 3.14.4
- PySide6 6.11.1
- PyInstaller 6.20.0

## Known Limitations

- v0.3.0-dev is not a stable release tag.
- Windows manual UI validation remains pending.
- GitHub Actions Windows CI is prepared, but it has not been run while the project is not uploaded to GitHub.
- Plate / Lane Map is intentionally minimal: no drag-and-drop well editing, no advanced plate design modes, and no rendered gel lane image.
- Authentication, audit trails, electronic signatures, permissions, and LIMS workflow control are not implemented.

## Boundary Statement

All demo data are simulated. BioLabMate does not replace official laboratory SOPs, GMP systems, LIMS systems, or authorized review. Calculation outputs must be checked by a person before use.
