# BioLabMate v0.1.0 Release Notes

## Project Positioning

BioLabMate is a local desktop toolkit for undergraduate biology lab courses. It supports common wet-lab calculations, simulated data practice, experiment record keeping, and Excel report export for learning and portfolio demonstration.

## Current Features

- Dilution and solution preparation calculator:
  - C1V1 = C2V2 dilution calculation
  - Basic mass, molarity, and molecular weight conversion
  - Serial dilution planning
  - Friendly validation for invalid concentration, volume, and step inputs
- Microbial CFU calculator:
  - CFU/mL calculation
  - Multi-plate mean, SD, and CV
  - Count range warnings
  - Simulated demo CSV import
  - Excel and CSV result export
- Standard curve analyzer:
  - Linear regression
  - Slope, intercept, and R² output
  - Unknown sample concentration prediction
  - Out-of-standard-range warnings
  - PNG chart generation and Excel export
- Experiment history:
  - Local SQLite records
  - Input/result JSON traceability
  - Experiment type filtering
  - Re-export Excel from saved history records

## Verified Content

- macOS source launch has been tested.
- macOS manual desktop UI launch has been tested.
- macOS one-dir PyInstaller package has been built and launched from `dist/BioLabMate/BioLabMate`.
- Unit tests pass in the current local environment.

Verified local environment:

- macOS
- Python 3.14.4
- PySide6 6.11.1
- PyInstaller 6.20.0

## Known Limitations

- v0.1.0 is an MVP intended for learning and portfolio demonstration.
- The current local verification environment is Python 3.14.4; public release should be re-tested on Python 3.11 or 3.12.
- Windows packaging and manual UI testing still require a real Windows machine.
- Authentication, audit trails, electronic signatures, permissions, and LIMS workflow control are not implemented.
- The app stores data locally in SQLite and does not provide cloud sync.

## Boundary Statement

All demo data are simulated. BioLabMate does not replace official laboratory SOPs, GMP systems, LIMS systems, or authorized review. Calculation outputs must be checked by a person before use.

## Windows Verification Status

Windows remains pending real-machine verification. Before distributing a Windows `.exe`, build and test on Windows with Python 3.11 or 3.12, then verify demo CSV import, chart generation, SQLite history, Excel export, and history re-export from the packaged executable.
