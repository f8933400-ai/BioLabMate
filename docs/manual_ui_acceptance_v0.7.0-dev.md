# BioLabMate v0.7.0-dev Manual UI Acceptance Checklist

This checklist is for the visible macOS local release-candidate walkthrough. Automated tests and offscreen screenshots have passed, but the boxes below should be checked by opening the real desktop window and clicking through the app.

## Build Under Test

- Branch: `v0.7.0-dev`
- App-code build commit: `434a8eb Prepare v0.7 bilingual release candidate`
- Local acceptance documentation commit: `df9ede5 Package v0.7 local release candidate`
- Local package: `release_artifacts/BioLabMate-v0.7.0-dev-macos.zip`
- Checksum file: `release_artifacts/BioLabMate-v0.7.0-dev-macos.zip.sha256`
- Screenshot folder: `docs/screenshots/v0.7.0-dev/`

## Acceptance Status As Of 2026-05-23

- [x] Code integrity checks passed: `pytest`, `compileall`, `git diff --check`, and `pip check`.
- [x] Delivery zip exists and SHA-256 checksum verification passed.
- [x] Delivery zip contains `BioLabMate/BioLabMate`.
- [x] Delivery zip contains simulated demo data: `cfu_demo.csv`, `standard_curve_demo.csv`, `pcr_demo.csv`, and `colony_counter_demo.png`.
- [x] Packaged app was opened from `dist/BioLabMate/BioLabMate` for visible local acceptance preparation.
- [x] Packaged app restart smoke test passed.
- [x] macOS default data directory was confirmed: `~/Library/Application Support/BioLabMate`.
- [x] SQLite database was confirmed at `~/Library/Application Support/BioLabMate/biolabmate.sqlite3`.
- [x] A clearly named acceptance record, `v0.7 acceptance persistence check`, was saved and remained present after packaged app restart.
- [x] Automated Chinese/English page screenshots are available in `docs/screenshots/v0.7.0-dev/`.
- [ ] Full button-by-button visual walkthrough below still needs final human signoff in the opened desktop window.

Note: a desktop `screencapture` attempt failed in the current automation environment, so the checked screenshot evidence is the generated PySide6 screenshot set rather than a live full-screen capture.

## Launch And Language

- [ ] Open the packaged app from `dist/BioLabMate/BioLabMate`.
- [ ] Confirm the app starts in Chinese by default.
- [ ] Switch the language selector to `English`.
- [ ] Confirm the navigation shows `Dilution`, `Microbial CFU`, `Standard Curve`, `PCR Master Mix`, `Plate / Lane Map`, `Colony Counter`, `History`, and `About`.
- [ ] Switch back to `中文`.
- [ ] Confirm switching languages does not clear any visible input field.

## Window Behavior

- [ ] Resize the window to about `900 x 600`.
- [ ] Confirm all pages remain usable with scroll bars where needed.
- [ ] Return to the default size.
- [ ] Enlarge the window and confirm tables and previews remain readable.

## Page Walkthrough

- [ ] Open 配液与稀释 / `Dilution`.
- [ ] Open 微生物 CFU / `Microbial CFU`.
- [ ] Open 标准曲线 / `Standard Curve`.
- [ ] Open `PCR Master Mix`.
- [ ] Open `Plate / Lane Map`.
- [ ] Open `Colony Counter`.
- [ ] Open 实验历史 / `History`.
- [ ] Open `About`.

## Dilution

- [ ] Run the default C1V1 calculation.
- [ ] Confirm the result text includes `C1V1 = C2V2`.
- [ ] Export Excel and confirm the workbook opens.

## CFU

- [ ] Import `demo_data/cfu_demo.csv`.
- [ ] Calculate CFU.
- [ ] Confirm `CFU/mL`, `SD`, and `CV` are shown.
- [ ] Export Excel and confirm the workbook opens.

## Standard Curve

- [ ] Import `demo_data/standard_curve_demo.csv`.
- [ ] Run the analysis.
- [ ] Confirm `slope`, `intercept`, and `R²` are shown.
- [ ] Confirm the chart appears.
- [ ] Export Excel and chart PNG.

## PCR Master Mix

- [ ] Run the default PCR master mix calculation.
- [ ] Confirm `water` and total master mix volumes are shown.
- [ ] Try component volumes exceeding reaction volume and confirm a friendly error.
- [ ] Export Excel and confirm the workbook opens.

## Plate / Lane Map

- [ ] Generate the default 96-well plate map.
- [ ] Confirm the result table shows `well`, `sample_id`, `role`, and `replicate`.
- [ ] Switch to `Gel Lane Map`.
- [ ] Generate the lane map.
- [ ] Confirm the result table shows `lane`, `sample_id`, `role`, `expected_size_bp`, and `notes`.
- [ ] Export Excel and confirm the workbook opens.

## Colony Counter

- [ ] Click `导入图片并计数` / `Import Image and Count`.
- [ ] Select `demo_data/colony_counter_demo.png`.
- [ ] Confirm `auto_count`, `corrected_count`, `CFU/mL`, and `image_quality_flag` appear.
- [ ] Confirm the overlay annotation image appears.
- [ ] Open advanced settings and confirm threshold, area filters, watershed, removed `colony_id`, and manual added count remain available.
- [ ] Export Excel and confirm the workbook opens.

## History

- [ ] Save at least one result to History.
- [ ] Filter by the saved experiment type.
- [ ] Select the saved record.
- [ ] Confirm detail sections show experiment info, input data, calculation result, notes, and attachment/chart path when present.
- [ ] Switch language and confirm the filter, selected record, detail content, and table rows remain.
- [ ] Re-export Excel from History.
- [ ] Confirm the workbook opens and contains `Experiment_Info`, `Input_Data`, `Calculation_Result`, and `Notes`.

## About And Boundary Statement

- [ ] Confirm About states the project is for learning and portfolio demonstration.
- [ ] Confirm About states demo data are simulated.
- [ ] Confirm About states BioLabMate does not replace SOP, GMP, LIMS, or authorized review.
- [ ] Confirm About states calculation results require human checking.

## Platform Status

- macOS local automated checks: passed.
- macOS packaged startup smoke: passed.
- macOS packaged data persistence check: passed.
- macOS full visual click-through signoff: pending human confirmation.
- Windows real-machine validation: pending.
- GitHub Actions Windows CI: pending because the project is not being uploaded to GitHub.
