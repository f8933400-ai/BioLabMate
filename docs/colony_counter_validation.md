# Colony Counter Validation Notes

Validation date: 2026-05-23

These notes document BioLabMate v0.7.0-dev Colony Counter behavior on the simulated demo image and one user-provided real/near-real plate photo. The feature remains an assisted counting workflow: candidate counts require human review, and missed colonies can be added in Advanced Settings.

v0.8.0-dev follow-up: Colony Counter now includes an overlay PNG export action so the numbered candidate-colony visualization can be saved for reports or manual review records. It also adds ROI controls in Advanced Settings to reduce desktop background, labels, and edge shadows during detection. These changes do not add AI and do not make the count final without human review.

## Scope

- Algorithm: traditional image processing plus manual correction.
- No AI model is trained or bundled.
- Validation images:
  - `demo_data/colony_counter_demo.png`
  - `/Users/pareo/Desktop/download.jpg`
- The user-provided real image is not committed into the repository or packaged as demo data.

## Quick Mode Checks

- Importing an image immediately runs detection and updates `auto_count`, `corrected_count`, `CFU/mL`, and `image_quality_flag`.
- Default quick mode keeps `threshold_method=auto` and `polarity=auto`.
- Mask preview is nonblank for both validation images.
- Overlay preview shows numbered candidate colonies.
- Overlay PNG export is available after detection and should save the same numbered candidate-colony view shown in the UI.
- ROI modes are available in Advanced Settings: `Full image`, `Auto plate mask`, and `Manual rectangle`.
- Manual rectangle uses numeric `x`, `y`, `width`, and `height` inputs. Out-of-bounds and too-small rectangles should show friendly warnings.
- A fixed quick-mode hint is shown: candidate counts need human review, and missed colonies can be added in Advanced Settings.
- Low-resolution images now receive a friendly review warning.

## Image Results

| Image | Image Type | Background | Colony Polarity | auto_count | Human Estimate | Missed Colonies | False Positives | image_quality_flag | Recommended Correction |
|---|---|---|---|---:|---:|---|---|---|---|
| `demo_data/colony_counter_demo.png` | Simulated demo plate | Light gray plate | dark_on_light | 8 | 8 | No obvious misses | No obvious false positives; glare is marked as artifact | Good | No correction needed for demo; keep final count under human review. |
| `/Users/pareo/Desktop/download.jpg` | User-provided low-resolution plate photo | Dark tabletop, bright dish, mixed reflections | light_on_dark | 38 | Approximately 60-80 by visual rough estimate | Yes, several small or touching colonies are likely missed | A few edge/glare candidates may need review | Good, with low-resolution warning | Review overlay manually; consider adding roughly 25-40 missed colonies or trying watershed in Advanced Settings, then confirm by visual count. |

## Detailed Observations

### Demo Image

- Dimensions: `320 x 320`.
- `auto_count=8`.
- `image_quality_flag=Good`.
- `artifact_area_percent=2.1`.
- Mask nonzero fraction: approximately `0.031`.
- Overlay numbering is readable.
- Result is stable under default auto mode.

### User-Provided Plate Photo

- Dimensions: `307 x 164`.
- `auto_count=38`.
- `image_quality_flag=Good`.
- `artifact_area_percent=2.58`.
- Mask nonzero fraction: approximately `0.081`.
- Quick mode displays a low-resolution warning.
- Overlay numbering is visible, but crowded small colonies are partially merged or missed.
- The default auto mode is intentionally conservative for this low-resolution photo. Advanced Settings should be used for manual correction or watershed-assisted review.

## Release-Candidate Decision

Colony Counter quick mode is acceptable as a student-facing assisted-counting entry point for v0.7.0-dev:

- It gives a usable candidate count immediately after import.
- It no longer presents a black mask for the tested images.
- It shows numbered overlay candidates.
- It can export the numbered overlay as a PNG for review records.
- It can mark the active ROI on the overlay, making manual review and saved PNGs easier to interpret.
- It warns about low-resolution images.
- It keeps advanced thresholding, watershed, removed `colony_id`, and manual added count in the secondary Advanced Settings tab.

This validation does not make Colony Counter an automated final-count system. Final colony counts still require manual review.
