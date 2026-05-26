# BioLabMate v0.8.0-dev Release Candidate Notes

## Project Positioning

BioLabMate is a local desktop toolkit for undergraduate biology lab calculation, simulated data practice, experiment record keeping, and Excel report export. v0.8.0-dev remains a learning and portfolio build.

This version does not replace official laboratory SOPs, GMP systems, LIMS systems, formal QC, online BLAST, professional primer design software, or authorized experimental review. Demo data are simulated, and all calculation results require human checking.

## Main Changes

v0.8.0-dev focuses on two local desktop improvements:

- Colony Counter real-photo workflow refinement.
- Primer / DNA Helper as a local companion to PCR Master Mix.

## Colony Counter Updates

- Overlay PNG export for saving numbered candidate-colony annotations.
- ROI controls in Advanced Settings:
  - `Full image`
  - `Auto plate mask`
  - `Manual rectangle`
- Manual rectangle uses numeric `x`, `y`, `width`, and `height` inputs.
- Mask preview is limited to the active ROI.
- Overlay preview and exported overlay PNG include an ROI boundary.
- ROI settings are recorded in payload fields: `roi_mode`, `roi_x`, `roi_y`, `roi_width`, and `roi_height`.

Colony Counter remains traditional image processing plus manual correction. It does not use AI or machine learning. Reflective glare, droplets, low contrast, crowded plates, touching colonies, and low-resolution images require manual review.

## Primer / DNA Helper

The new Primer / DNA Helper provides local calculations for:

- Forward primer and optional reverse primer checks.
- Whitespace cleanup and A/T/G/C/N validation.
- Sequence length.
- GC%.
- AT%.
- Reverse complement.
- Simple Tm estimate:
  - Wallace rule for sequences shorter than 14 bp.
  - Simplified long-primer formula for sequences 14 bp or longer.
- Primer pair warnings for GC%, length, N bases, and Tm difference.
- Primer dilution using `C1V1 = C2V2`.
- History save and Excel export.

The module does not call online BLAST and does not perform automatic primer design.

## Stable Data And Export Rules

Excel sheet names remain stable:

- `Experiment_Info`
- `Input_Data`
- `Calculation_Result`
- `Notes`

Colony Counter specialized export still uses:

- `Experiment_Info`
- `Detection_Settings`
- `Colony_Table`
- `CFU_Result`
- `Notes`

Stable scientific and data fields include `GC%`, `AT%`, `Tm`, `forward primer`, `reverse primer`, `reverse complement`, `stock concentration`, `CFU/mL`, `R²`, `sample_id`, `well`, `lane`, `colony_id`, `auto_count`, and `corrected_count`.

## Verified In This Candidate

- Full automated test suite.
- Python compile check.
- `git diff --check`.
- `pip check`.
- MainWindow Chinese startup smoke test.
- MainWindow English startup smoke test.
- 9-page navigation smoke test.
- Colony Counter demo image smoke test.
- Colony Counter ROI smoke test.
- Primer / DNA Helper History save and Excel export smoke test.

## Local Delivery Artifact

- Package: `release_artifacts/BioLabMate-v0.8.0-dev-macos.zip`
- Checksum: `release_artifacts/BioLabMate-v0.8.0-dev-macos.zip.sha256`
- SHA-256: `1d121c14c07222a5aa7eac3d8307ea0631c9924c1b3faa68ea7c3d24e2493f4a`

The zip should contain the one-dir macOS build under `BioLabMate/` and include simulated demo data under `BioLabMate/_internal/demo_data/`.

Packaging checks completed locally:

- `dist/BioLabMate/BioLabMate` exists and is executable.
- Packaged startup smoke test passed.
- The zip checksum verifies with `shasum -a 256 -c`.
- The zip contains `cfu_demo.csv`, `standard_curve_demo.csv`, `pcr_demo.csv`, and `colony_counter_demo.png`.
- The zip does not contain `__MACOSX`, `._*`, or `.DS_Store` metadata entries.

## Manual Acceptance

The focused visible click-through checklist is:

- `docs/manual_ui_acceptance_v0.8.0-dev.md`

Visible macOS UI acceptance is still pending until the packaged app is opened and checked by hand.

## Known Limits

- Windows validation remains pending because the project is not uploaded to GitHub and no Windows machine has run the app.
- GitHub Actions Windows CI cannot be executed in the current local-only workflow.
- v0.8.0-dev is not a formal release tag.
- Colony Counter remains an assisted count, not an automated final count.
- Primer / DNA Helper provides simple estimates only and does not replace formal primer design software.
- The app remains a local learning tool, not a regulated laboratory system.
