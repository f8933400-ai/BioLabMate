# BioLabMate v0.6.0-dev Release Candidate Notes

## Project Positioning

BioLabMate is a local desktop toolkit for undergraduate biology lab calculation, simulated data practice, experiment record keeping, and Excel report export. v0.6.0-dev remains a learning and portfolio build.

## Main Addition

v0.6.0-dev adds Colony Counter, an assisted colony image counting MVP. It uses traditional image processing plus manual correction:

- JPG/PNG image loading.
- Grayscale conversion.
- Median or Gaussian blur.
- Otsu, adaptive, or manual thresholding.
- Dark-on-light and light-on-dark polarity.
- Connected components and regionprops filtering.
- Area and circularity filters.
- Optional watershed for simple touching-colony separation.
- Mask and overlay previews.
- Manual removal of detected colony IDs.
- Manual added count.
- Corrected count and CFU/mL calculation.
- SQLite history save.
- Excel export with `Experiment_Info`, `Detection_Settings`, `Colony_Table`, `CFU_Result`, and `Notes`.

## UI Fixes

- The main window is resizable down to `900 x 600`.
- Module pages are wrapped in scrollable containers so large pages such as Colony Counter no longer force an oversized minimum window.
- Colony Counter now defaults to a student-friendly `快速计数` tab where importing a JPG/PNG immediately runs detection and CFU calculation.
- Colony Counter advanced image-processing parameters and manual correction controls now live under a secondary `高级设置` tab.

## What This Is Not

- It does not use AI models.
- It does not train models.
- It does not recover colonies hidden by glare, droplets, condensation, low contrast, or occlusion.
- It does not replace manual review, lab SOPs, GMP systems, LIMS systems, or authorized review.

## Demo Data

`demo_data/colony_counter_demo.png` is a synthetic demo image. It is not a real experimental image and must only be used for testing, teaching, and portfolio demonstration.

## Image Quality And Review Limits

The Colony Counter MVP detects glare-like artifacts with an HSV high-value low-saturation mask, closing, and dilation. It records `glare_area_percent`, `artifact_area_percent`, and `image_quality_flag`.

- Artifact area above 8% should trigger manual review.
- Artifact area above 15% should be treated as poor image quality.
- Reflective glare, droplets, low contrast, crowded plates, and touching colonies require manual review or retaking the image.
- Final colony counts and CFU/mL results require human checking.

## Verified Locally

- `python -m pytest` passes locally.
- `python -m compileall src app.py` passes locally.
- MainWindow smoke test confirms 8 pages and includes `Colony Counter`.
- `demo_data/colony_counter_demo.png` loads in the Colony Counter workflow.
- Demo image detection returns auto count 8 with image quality flag `Good`.
- Colony Counter quick-flow UI smoke test confirms the default `快速计数` tab and automatic count summary.
- Manual correction, CFU/mL calculation, history save, Colony Counter Excel export, and history re-export pass in local smoke tests.
- MainWindow resize smoke test passes at `900 x 600`.
- macOS one-dir package starts in an offscreen smoke test.
- `dist/BioLabMate/_internal/demo_data` contains `colony_counter_demo.png`.

Verified local environment:

- macOS
- Python 3.14.4
- PySide6 6.11.1
- PyInstaller 6.20.0

## Known Limitations

- Windows CI is pending because the project currently has no GitHub remote and is not being uploaded to GitHub.
- Windows real-machine manual UI validation remains pending.
- Public distribution should still be re-tested on Python 3.11 or 3.12.
- macOS visible manual UI acceptance passed on 2026-05-21 for the local source workflow and student-view Colony Counter flow.

## Boundary Statement

All demo data and automated image tests are simulated. Colony Counter is an assisted counting tool; final counts and CFU/mL calculations require human review. BioLabMate does not replace official laboratory SOPs, GMP systems, LIMS systems, or authorized review.
