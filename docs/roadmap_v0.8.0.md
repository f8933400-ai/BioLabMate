# BioLabMate v0.8.0-dev Roadmap

## Stage Goal

v0.8.0-dev focuses on making Colony Counter more useful with real or semi-real plate photos while preserving the v0.7.0-dev bilingual local demo candidate. This stage also adds a small local Primer / DNA Helper as a natural PCR Master Mix companion for undergraduate molecular biology practice.

Windows validation remains pending because the project is not being uploaded to GitHub and no Windows machine is available in the current workflow.

## Scope

- Improve Colony Counter quick mode for real-photo workflows.
- Build a small validation set workflow using simulated images and user-provided local images.
- Keep real user images out of the repository unless the user explicitly approves adding a specific file.
- Keep advanced threshold, watershed, area, and circularity controls inside Advanced Settings.
- Keep ROI and crop controls inside Advanced Settings unless a later visible acceptance pass shows a simpler first-level affordance is needed.
- Improve warnings for low-resolution images and suspicious candidate counts.
- Improve overlay readability and support overlay export to PNG for review records.
- Keep Excel exports review-oriented by recording auto_count, corrected_count, manual_added, manual_removed, selected_count_source, image_quality_flag, review_statement, threshold_method, and polarity.
- Add a local Primer / DNA Helper for sequence cleanup, GC%, AT%, reverse complement, simple Tm estimate, pair warnings, and primer dilution.

## Out of Scope for the First v0.8 Pass

- No local AI model training.
- No cloud image processing.
- No replacement for manual review, course SOP, GMP system, LIMS system, or authorized review.
- No online BLAST, external network service, or automatic primer design.
- No formal primer design replacement; primer results still require human/software review.
- No new PCR, plate, lane, or unrelated calculator feature beyond the local Primer / DNA Helper companion module.
- No complex image parameters in the first-level quick workflow.

## Colony Counter Priorities

1. Real image acceptance records
   - Use `demo_data/colony_counter_demo.png` as the stable synthetic baseline.
   - Use user-provided local photos only for validation notes.
   - Record photo context, background, polarity, auto_count, human estimate, missed colonies, false positives, quality flag, and recommended manual correction.

2. Quick mode default experience
   - Importing an image should immediately produce a candidate count where possible.
   - The mask preview should not be an all-black dead end for normal plate photos.
   - The overlay should show readable candidate colony IDs.
   - Quick mode should show a short reminder that candidate counts require manual review.

3. Low-resolution and image-quality handling
   - Low-resolution photos should produce a friendly warning.
   - Glare, droplets, strong shadows, low contrast, crowded plates, and touching colonies should be flagged for manual review or retake.
   - The app should not try to recover colonies hidden by glare or water droplets.

4. ROI and cropping design
   - Provide `Full image`, `Auto plate mask`, and `Manual rectangle` ROI modes.
   - Keep manual rectangle as numeric `x`, `y`, `width`, and `height` inputs in Advanced Settings for the first MVP pass.
   - Cropping should help reduce tabletop/background false positives without hiding the review requirement.

5. Export and history traceability
   - Excel exports should preserve stable field names.
   - History records should keep image settings, image-quality fields, count source, manual correction, and review statement.
   - Re-export from history should continue to use stable sheet names and raw saved payloads.

## First Batch of Small Changes

- Add or preserve tests for low-resolution warnings. Done in the v0.8 baseline.
- Add or preserve tests for dark-background, light-colony photos. Done in the v0.8 baseline.
- Add or preserve tests that blank images still return zero. Done in the v0.8 baseline.
- Add tests that generated overlay images are non-empty when colonies are detected. Done in the v0.8 baseline.
- Strengthen Excel export tests for image quality and manual review fields. Done in the v0.8 baseline.
- Add image capture and validation guidelines for users. Done in the v0.8 baseline.
- Add overlay PNG export from the Colony Counter page so students can save the numbered candidate-colony visualization for review.

## Implemented in v0.8.0-dev

- Colony Counter overlay PNG export button in the quick workflow.
- Localized Chinese and English overlay export labels, warnings, success messages, and failure messages.
- Friendly warning when overlay export is requested before colony detection.
- Exported PNG uses the current `detection_result.overlay` image and does not alter core counting algorithms.
- `overlay_export_path` is included in the Colony Counter input/export payload when an overlay PNG has been saved.
- UI tests cover button labels, no-detection warning, PNG creation, non-empty PNG output, suffix handling, and language switching after detection.
- ROI controls in Advanced Settings: `Full image`, `Auto plate mask`, and `Manual rectangle`.
- Manual rectangle ROI uses numeric `x`, `y`, `width`, and `height` inputs and returns friendly warnings for out-of-bounds or too-small rectangles.
- Detection settings payload includes stable ROI fields: `roi_mode`, `roi_x`, `roi_y`, `roi_width`, and `roi_height`.
- Mask preview only shows detected pixels inside the active ROI, and overlay preview/export includes the ROI boundary for review.
- Primer / DNA Helper module with local forward/reverse primer checks, sequence length, GC%, AT%, reverse complement, simple Tm estimate, primer pair warnings, primer dilution calculation, History save, Excel export, and bilingual UI.

## Validation Plan

- Run `python -m pytest`.
- Run `python -m compileall -q src tests app.py`.
- Run `git diff --check`.
- Run `pip check`.
- For visible acceptance, test both source and packaged macOS builds after any production code change.

## Release Notes Draft Points

- Colony Counter remains a traditional image-processing and manual-correction MVP.
- No AI model is used.
- Demo images are synthetic unless a file is explicitly documented as user-provided local validation input.
- Final colony counts require human review.
- Windows manual validation and Windows CI remain pending until the project is uploaded or a Windows machine is available.
