# BioLabMate v0.7.0-dev Release Candidate Notes

## Project Positioning

BioLabMate is a local desktop toolkit for undergraduate biology lab calculation, simulated data practice, experiment record keeping, and Excel report export. v0.7.0-dev remains a learning and portfolio build.

This version does not replace official laboratory SOPs, GMP systems, LIMS systems, or authorized experimental review. Demo data are simulated, and calculation results require human checking.

## Main Change

v0.7.0-dev adds a bilingual Chinese / English interface path. Chinese remains the default language. English is intended for portfolio demonstration, overseas applications, and interview walkthroughs.

The bilingual release candidate covers:

- MainWindow navigation and language selector
- About page boundary statement
- Dilution calculator
- Microbial CFU calculator
- Standard Curve analyzer
- PCR Master Mix calculator
- Plate / Lane Map, including 96-well plate and gel lane map modes
- Colony Counter quick counting workflow and advanced controls
- History page filtering, detail display, and re-export prompts

## Stability Rules

The bilingual UI does not change core calculation formulas, database schema, saved record payloads, or Excel export sheet names.

Stable scientific and data fields include `CFU/mL`, `R²`, `sample_id`, `dilution_factor`, `plated_volume_ml`, `slope`, `intercept`, `absorbance`, `concentration`, `PCR`, `master mix`, `well`, `lane`, `role`, `replicate`, `Blank`, `Positive Control`, `Negative Control`, `Marker / Ladder`, `expected_size_bp`, `colony_id`, `auto_count`, and `corrected_count`.

History re-export keeps these workbook sheet names stable:

- `Experiment_Info`
- `Input_Data`
- `Calculation_Result`
- `Notes`

## Verified In This Candidate

- Chinese and English MainWindow startup smoke tests
- Navigation through all 8 pages in an offscreen MainWindow smoke test
- Input preservation when switching language
- Existing calculation result preservation in a Dilution smoke test
- History filter, selected record, detail text, and re-export behavior under language switching
- Shared numeric validation fallback can return English text when requested
- Full automated test suite
- Python compile check
- macOS one-dir PyInstaller rebuild and packaged startup smoke test

## Known Limits

- v0.7.0-dev still needs a visible macOS manual bilingual walkthrough before it should be treated as a polished public demo.
- Windows validation remains pending because the project is not uploaded to GitHub and no Windows machine has run the app.
- GitHub Actions Windows CI cannot be executed in the current local-only workflow.
- Colony Counter remains a traditional image processing plus manual correction MVP. It does not use AI models, and reflective glare, droplets, low contrast, crowded plates, or touching colonies require manual review.
- The app remains a local learning tool, not a regulated laboratory system.
