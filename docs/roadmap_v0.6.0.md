# BioLabMate v0.6.0-dev Roadmap

## Goal

v0.6.0-dev adds a Colony Counter MVP for assisted colony image counting. The first version uses traditional image processing plus manual correction only. It does not train models, bundle local AI models, or perform automated experimental review.

## Planned Scope

- Add a `Colony Counter` desktop page.
- Support selecting JPG/PNG images.
- Show original image, mask preview, and overlay annotation preview.
- Collect sample metadata:
  - sample ID
  - dilution factor
  - plated volume in mL
  - medium
  - incubation time
  - notes
- Detect colonies with:
  - grayscale conversion
  - median or Gaussian blur
  - Otsu, adaptive, or manual threshold
  - dark-on-light or light-on-dark polarity
  - connected components and regionprops
  - `min_area`, `max_area`, and `min_circularity` filtering
  - optional watershed for simple touching-colony separation
- Detect likely glare or water-drop artifacts with HSV high-value low-saturation masking, closing, and dilation.
- Record `glare_area_percent`, `artifact_area_percent`, and `image_quality_flag`.
- Warn when artifact area is above 8%.
- Use `Good`, `Moderate`, and `Poor` as the image quality flags.
- Mark `Poor` when artifact area is above 15%.
- Provide manual correction:
  - remove detected colony IDs
  - add a manual count
  - calculate corrected count
- Calculate CFU/mL from selected count, plated volume, and dilution factor.
- Export Colony Counter reports to Excel with:
  - `Experiment_Info`
  - `Detection_Settings`
  - `Colony_Table`
  - `CFU_Result`
  - `Notes`
- Save Colony Counter records to SQLite history.

## Out Of Scope

- AI model training or inference.
- Local AI model packaging.
- Recovering colonies hidden by glare, water droplets, condensation, or occlusion.
- Real experimental image validation.
- Formal SOP/GMP/LIMS replacement.

## Validation Plan

- Use synthetic images only in automated tests.
- Test blank synthetic images.
- Test simple round colony detection.
- Test area and circularity filtering.
- Test manual correction.
- Test CFU/mL calculation.
- Test glare/artifact quality flags.
- Run `python -m pytest`.
- Run `python -m compileall src app.py`.
- Run MainWindow smoke test and confirm the navigation includes `Colony Counter`.
- Run Colony Counter synthetic-image UI smoke test.

## Platform Status

- macOS local source validation remains the current verified path.
- `dist/BioLabMate/BioLabMate` has been rebuilt after the v0.6.0-dev Colony Counter changes and starts in an offscreen smoke test.
- Windows CI is pending because the project currently has no GitHub remote and is not being uploaded to GitHub.
- Windows real-machine manual UI validation remains pending and must not be claimed as complete.

## Boundary Statement

All demo data and automated image tests are simulated. Colony Counter is an assisted counting tool; final counts and CFU/mL calculations require human review. BioLabMate does not replace official laboratory SOPs, GMP systems, LIMS systems, or authorized review.
