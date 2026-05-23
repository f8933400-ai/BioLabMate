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
- Colony Counter quick detection now auto-selects threshold/polarity and masks the visible plate area when possible, so dark-background photos with light colonies can produce an immediate candidate count before manual review.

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
- Automated screenshot set saved in `docs/screenshots/v0.7.0-dev/`
- Local macOS delivery zip created in `release_artifacts/`
- macOS packaged app opened from `dist/BioLabMate/BioLabMate`
- macOS default SQLite path confirmed at `~/Library/Application Support/BioLabMate/biolabmate.sqlite3`
- Packaged app restart smoke test confirmed the acceptance history record persisted
- Colony Counter validation on simulated demo image and user-provided low-resolution plate photo is documented in `docs/colony_counter_validation.md`
- Colony Counter quick mode now shows a concise human-review hint and low-resolution review warnings

## Local Delivery Artifact

- Package: `release_artifacts/BioLabMate-v0.7.0-dev-macos.zip`
- Checksum: `release_artifacts/BioLabMate-v0.7.0-dev-macos.zip.sha256`
- SHA-256: `60e485ce62a3c8d78010d9ac3f7902eac229ae02c205da18c427c4fe6c38a971`

The zip contains the one-dir macOS build under `BioLabMate/` and includes simulated demo data under `BioLabMate/_internal/demo_data/`.

## macOS Local Acceptance Result

The v0.7.0-dev macOS one-dir package is suitable to keep as a local portfolio demonstration candidate. Automated checks, package structure checks, checksum verification, packaged startup, and packaged data persistence checks passed.

The focused visible click-through checklist remains in `docs/manual_ui_acceptance_v0.7.0-dev.md` for final human signoff in the real desktop window.

## Known Limits

- v0.7.0-dev still needs the visible macOS manual bilingual checklist in `docs/manual_ui_acceptance_v0.7.0-dev.md` to be fully checked before it should be treated as a polished public demo.
- Windows validation remains pending because the project is not uploaded to GitHub and no Windows machine has run the app.
- GitHub Actions Windows CI cannot be executed in the current local-only workflow.
- Colony Counter remains a traditional image processing plus manual correction MVP. It does not use AI models, and reflective glare, droplets, low contrast, crowded plates, or touching colonies require manual review.
- Very low-resolution plate photos may still undercount small edge colonies. Use the advanced settings or manual correction when the overlay visibly misses colonies.
- The app remains a local learning tool, not a regulated laboratory system.
