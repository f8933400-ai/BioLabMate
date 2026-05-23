# BioLabMate v0.7.0-dev Release Candidate Checklist

Use this checklist while checking the v0.7.0-dev bilingual release candidate. All demo data used during this checklist must remain simulated.

## Current Verification Environment

- macOS local development environment
- Python 3.14.4
- PySide6 6.11.1
- PyInstaller 6.20.0

## Environment

- [x] Install release/dev dependencies with `python -m pip install -r requirements-dev.txt -c constraints.txt`.
- [x] Install Colony Counter image-processing dependencies: `opencv-python-headless`, `scikit-image`, and `scipy`.
- [x] Run `python -m pytest` and confirm all tests pass.
- [x] Run `python -m compileall src app.py` and confirm compilation passes.
- [x] Run MainWindow smoke test and confirm 8 pages are present.
- [x] Run MainWindow Chinese startup smoke test.
- [x] Run MainWindow English startup smoke test.
- [x] Run every-page navigation smoke test in the main window.
- [x] Run MainWindow resize smoke test and confirm the window can resize to `900 x 600`.
- [ ] Complete visible macOS manual UI acceptance before treating this branch as a completed release candidate.
- [ ] Re-test on a clean Python 3.11 or 3.12 environment before public distribution.

## Launch App

- [x] Start the app from source with `python app.py` / `.venv/bin/python app.py` on macOS.
- [x] macOS local source launch and non-interactive smoke checks passed.
- [x] Confirm the main window title shows `BioLabMate`.
- [x] Confirm the left navigation contains dilution, CFU, standard curve, PCR Master Mix, Plate / Lane Map, Colony Counter, history, and About.
- [x] Confirm the About page states the learning/portfolio boundary and simulated demo data disclaimer.

## Bilingual UI

- [x] Confirm Chinese is the default language.
- [x] Confirm the main window can start directly in English.
- [x] Confirm language switching updates the left navigation without recreating pages.
- [x] Confirm About, Dilution, CFU, Standard Curve, PCR Master Mix, Plate / Lane Map, Colony Counter, History visible labels are localized.
- [x] Confirm switching languages does not clear current inputs in automated smoke tests.
- [x] Confirm switching languages does not clear an existing Dilution calculation result in automated smoke tests.
- [x] Confirm History preserves experiment type filter, selected record, detail content, and loaded table rows while switching languages.
- [x] Confirm History re-export keeps stable sheet names: `Experiment_Info`, `Input_Data`, `Calculation_Result`, and `Notes`.
- [x] Confirm scientific/data fields stay stable: `CFU/mL`, `R²`, `sample_id`, `well`, `lane`, `auto_count`, and `corrected_count`.
- [x] Confirm shared numeric validation fallback can return English text when a caller requests English UI.
- [ ] Complete a visible macOS bilingual UI walkthrough from `docs/manual_ui_test.md`.
- [x] Generate automated UI screenshot set in `docs/screenshots/v0.7.0-dev/`.
- [x] Add focused visible acceptance checklist: `docs/manual_ui_acceptance_v0.7.0-dev.md`.

## Dilution Calculator

- [x] Open the dilution module.
- [x] Run the default C1V1 calculation.
- [x] Confirm stock volume, diluent volume, and calculation process are shown.
- [x] Try an invalid zero or negative volume and confirm a friendly validation message appears.
- [x] Export an Excel file and confirm it contains `Experiment_Info`, `Input_Data`, `Calculation_Result`, and `Notes`.

## CFU Calculator

- [x] Open the CFU module.
- [x] Import `demo_data/cfu_demo.csv` from the demo import button.
- [x] Run CFU calculation.
- [x] Confirm CFU/mL, mean, SD, CV, and count-range warnings are shown.
- [x] Export the Excel report.
- [x] Export the CSV result file.

## Standard Curve Analyzer

- [x] Open the standard curve module.
- [x] Import `demo_data/standard_curve_demo.csv`.
- [x] Run linear regression.
- [x] Confirm slope, intercept, R², unknown concentrations, and range status/warnings are shown.
- [x] Confirm the standard curve chart renders in the app.
- [x] Export the Excel report and confirm the chart sheet or external chart image path is handled as expected.
- [x] Export the PNG chart.

## PCR Master Mix

- [x] Open PCR Master Mix.
- [x] Run the default PCR master mix calculation.
- [x] Confirm water volume and total mix volumes are shown.
- [x] Try component volumes that exceed reaction volume and confirm a friendly validation message appears.
- [x] Export an Excel report.

## Plate / Lane Map

- [x] Open Plate / Lane Map on macOS local source UI.
- [x] Confirm the mode switch contains `96-well Plate Map` and `Gel Lane Map`.
- [x] Run the default plate map generation.
- [x] Confirm a 96-well table and result table are shown.
- [x] Try a layout over 96 wells and confirm a friendly validation message appears.
- [x] Save a plate map to history.
- [x] Export a plate map Excel report.
- [x] Switch to Gel Lane Map mode.
- [x] Run the default gel lane map generation.
- [x] Confirm lane results show `lane`, `sample_id`, `role`, `expected_size_bp`, and `notes`.
- [x] Try a layout over the lane capacity and confirm a friendly validation message appears.
- [x] Save a gel lane map to history.
- [x] Export a gel lane map Excel report.

## History And Traceability

- [x] Save one dilution calculation to history.
- [x] Save one CFU calculation to history.
- [x] Save one standard curve calculation to history.
- [x] Save one PCR calculation to history.
- [x] Save one Plate / Lane Map record to history.
- [x] Save one Gel Lane Map record to history.
- [x] Open the history page and filter by experiment type.
- [x] Confirm filtering by experiment type keeps the correct selected record.
- [x] Select a saved record and confirm input data, calculation result, notes, and chart/attachment path appear in clearly labeled detail sections.
- [x] Use "从历史重新导出 Excel" and confirm the generated workbook opens.
- [x] Filter by `Colony Counter` and confirm the selected record detail shows input, result, notes, and attachment path.
- [x] Re-export a Colony Counter history record with nested result payloads.

## Colony Counter

- [x] Open Colony Counter in a MainWindow smoke test.
- [x] Run synthetic-image colony detection.
- [x] Confirm original image, mask preview, and overlay preview can be rendered.
- [x] Confirm empty synthetic image returns zero colonies.
- [x] Confirm simple round synthetic colonies are detected.
- [x] Confirm area and circularity filters remove artifacts.
- [x] Confirm manual correction calculates corrected count.
- [x] Confirm CFU/mL calculation uses selected count, dilution factor, and plated volume.
- [x] Confirm low-count and TNTC/crowded warnings are tested.
- [x] Confirm glare/artifact area quality flag is tested.
- [x] Confirm `demo_data/colony_counter_demo.png` is simulated and detectable.
- [x] Confirm Colony Counter defaults to the `快速计数` tab.
- [x] Confirm importing an image in quick mode automatically updates the count and CFU summary.
- [x] Confirm threshold, area, circularity, watershed, and manual correction controls are available in the secondary `高级设置` tab.
- [x] Run `demo_data/colony_counter_demo.png` release-candidate smoke flow and confirm auto count is 8.
- [x] Confirm `demo_data/colony_counter_demo.png` quality flag is `Good`.
- [x] Apply manual correction and confirm corrected count and CFU/mL.
- [x] Save a Colony Counter demo result to history.
- [x] Export Colony Counter Excel report and confirm `Experiment_Info`, `Detection_Settings`, `Colony_Table`, `CFU_Result`, and `Notes` sheets exist.
- [x] Manually test with simulated JPG/PNG images before treating this branch as a release candidate.

## macOS Packaging

- [x] Rebuild one-dir package on macOS with `pyinstaller --noconfirm packaging/BioLabMate.spec` after the v0.7.0-dev bilingual changes.
- [x] Open the rebuilt `dist/BioLabMate/BioLabMate`.
- [x] Confirm the rebuilt packaged one-dir executable starts the desktop UI.
- [x] Confirm the rebuilt `dist/BioLabMate/BioLabMate` exists and is executable.
- [x] Confirm the rebuilt `dist/BioLabMate/_internal/demo_data` contains `cfu_demo.csv`, `standard_curve_demo.csv`, `pcr_demo.csv`, and `colony_counter_demo.png`.
- [x] Run an offscreen smoke test for the rebuilt `dist/BioLabMate/BioLabMate`.
- [x] Current local note: `dist/BioLabMate/BioLabMate` was rebuilt from the latest v0.7.0-dev source on 2026-05-23 and starts in an offscreen smoke test.
- [x] Create local delivery directory `release_artifacts/`.
- [x] Create macOS one-dir zip: `release_artifacts/BioLabMate-v0.7.0-dev-macos.zip`.
- [x] Generate SHA-256 checksum file: `release_artifacts/BioLabMate-v0.7.0-dev-macos.zip.sha256`.
- [x] Confirm the zip includes `BioLabMate/_internal/demo_data` with CFU, standard curve, PCR, and Colony Counter demo files.
- [x] Confirm the zip was created without `__MACOSX` or `._` resource-fork entries.
- [x] Open packaged app from `dist/BioLabMate/BioLabMate` for visible acceptance preparation.
- [x] Confirm packaged app restart smoke test passes.
- [x] Confirm default macOS SQLite path exists at `~/Library/Application Support/BioLabMate/biolabmate.sqlite3`.
- [x] Confirm a saved acceptance history record remains present after packaged app restart.
- [ ] Confirm demo CSV import, chart generation, SQLite history, and Excel export work from the packaged app.
- [x] Confirm the SQLite database is created under `~/Library/Application Support/BioLabMate`.

## Windows Packaging

- [ ] Build on a real Windows machine with Python 3.11 or 3.12. Pending verification.
- [ ] Follow `docs/windows_validation.md` as the Windows validation procedure.
- [ ] If no Windows machine is available and the project has been uploaded to GitHub, run the GitHub Actions `Windows Build` workflow and download the artifact named in `.github/workflows/windows-build.yml` as a CI-built package.
- [ ] Current local status: Windows CI and artifact download are pending because this project has no GitHub remote and is not being uploaded yet.
- [ ] Run `pyinstaller --noconfirm packaging\BioLabMate.spec`.
- [ ] Open the generated `BioLabMate.exe`.
- [ ] Confirm demo CSV import, chart generation, SQLite history, and Excel export work from the packaged app.
- [ ] Confirm the SQLite database is created under `%LOCALAPPDATA%\BioLabMate`.

## Final Release Notes

- [x] Confirm no real experimental data is packaged.
- [x] Confirm `.venv`, `__pycache__`, `.pytest_cache`, `build`, `dist`, and `release_artifacts` are not included in version control.
- [x] Confirm README, packaging notes, and this checklist match the final release commands.
- [x] Review `docs/roadmap_v0.7.0.md`.
- [x] Write v0.7.0-dev release notes before promoting this branch to a local bilingual release candidate.
