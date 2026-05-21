# BioLabMate v0.4.0-dev Roadmap

## Goal

v0.4.0-dev adds a minimal Gel Lane Map workflow as a supplement to the existing Plate / Lane Map page. The goal is undergraduate teaching, simulated data practice, and portfolio demonstration.

## Planned Scope

- Keep the existing 96-well Plate Map workflow stable.
- Add a mode switch inside Plate / Lane Map:
  - `96-well Plate Map`
  - `Gel Lane Map`
- Support common gel lane counts such as 8, 12, and 16.
- Support Marker / Ladder lanes.
- Support Positive Control and Negative Control lanes.
- Auto-generate sample IDs from sample prefix and sample count.
- Store `expected_size_bp` and `notes` in each lane result row.
- Reject layouts that exceed lane capacity with a friendly validation message.
- Save Gel Lane Map records to SQLite history.
- Export Gel Lane Map inputs, results, notes, and metadata to Excel.

## Out Of Scope

- Gel image rendering.
- Band detection or electrophoresis image analysis.
- Drag-and-drop lane editing.
- LIMS workflow control, audit trails, electronic signatures, or authorization review.

## Validation Plan

- Unit tests for normal lane map assignment.
- Unit tests for Marker / Ladder lanes.
- Unit tests for Positive Control and Negative Control lanes.
- Unit tests for lane capacity overflow.
- Existing v0.3.0-dev tests must continue to pass.
- Run `python -m pytest`.
- Run `python -m compileall src app.py`.
- Run MainWindow smoke test and confirm the app still has 7 pages.
- Run Plate Map and Gel Lane Map core logic smoke tests.
- Run Excel export smoke test for Gel Lane Map results.

## Platform Status

- macOS local validation is the primary local development path.
- Windows CI is pending because the project currently has no GitHub remote and is not being uploaded to GitHub.
- Windows real-machine manual UI validation remains pending and must not be claimed as complete.

## Boundary Statement

All demo data are simulated. BioLabMate does not replace official laboratory SOPs, GMP systems, LIMS systems, or authorized review. Calculation outputs must be checked by a person before use.
