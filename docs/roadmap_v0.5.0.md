# BioLabMate v0.5.0-dev Roadmap

## Goal

v0.5.0-dev focuses on experiment history, traceability, and report review. This phase intentionally avoids adding new calculators so the existing modules become easier to review and re-export.

## Planned Scope

- Keep all v0.4.0-dev calculation modules stable.
- Improve the History page detail panel.
- Show saved records in clearer sections:
  - Experiment Info
  - Input Data
  - Calculation Result
  - Notes
  - Attachments
- Keep experiment-type filtering reliable.
- Ensure filtering by experiment type preserves the correct selected record.
- Support re-exporting the selected history record to Excel.
- Cover history re-export with tests using a temporary SQLite database.

## Out Of Scope

- New wet-lab calculators.
- User accounts, permissions, audit trails, electronic signatures, or LIMS workflow control.
- Cloud sync.
- Formal SOP/GMP/LIMS validation.

## Validation Plan

- Run `python -m pytest`.
- Run `python -m compileall src app.py`.
- Run MainWindow smoke test and confirm 7 pages remain present.
- Run History page smoke test for filtering, detail text, and Excel re-export.
- Confirm Windows CI remains pending while the project has no GitHub remote and is not uploaded.

## Platform Status

- macOS local validation remains the current verified path.
- Windows CI is pending because the project currently has no GitHub remote and is not being uploaded to GitHub.
- Windows real-machine manual UI validation remains pending and must not be claimed as complete.

## Boundary Statement

All demo data are simulated. BioLabMate does not replace official laboratory SOPs, GMP systems, LIMS systems, or authorized review. Calculation outputs must be checked by a person before use.
