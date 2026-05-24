# Colony Counter Image Guidelines

These guidelines are for BioLabMate v0.8.0-dev validation and student demos. They are not a formal microbiology imaging SOP.

## Capture Recommendations

- Take the image from directly above the plate.
- Keep the plate in focus and avoid motion blur.
- Use even light from the side or a diffuse light source.
- Avoid strong glare, water droplets, condensation, labels, and shadows over the colonies.
- Use a contrasting background so the dish edge and colonies are visible.
- Prefer images where the plate is large in the frame. A long image side of at least 1000 px is recommended for real-photo review.
- Keep the camera lens clean.
- Save as PNG or high-quality JPG.

## What Quick Mode Should Do

- Load the image and produce a candidate count without requiring advanced settings.
- Show the original image, mask preview, and overlay preview.
- Keep overlay colony IDs readable enough for manual review.
- Warn when the image is low resolution, crowded, low contrast, reflective, or likely to need retake.
- Keep the review reminder visible: candidate counts need human checking, and missed colonies can be added in Advanced Settings.

## ROI / Crop Guidance

- Start with `Auto plate mask` for normal plate photos.
- Use `Full image` only when the plate fills nearly the entire image and the background is clean.
- Use `Manual rectangle` when labels, tabletop edges, shadows, or neighboring objects confuse the automatic mask.
- Manual rectangle values are pixel coordinates: `x`, `y`, `width`, and `height`.
- Keep the rectangle large enough to include the plate area being reviewed; too-small or out-of-bounds rectangles should be corrected before counting.
- The overlay PNG export should show the active ROI boundary, so the saved review image records what region was counted.

## Validation Notes to Record

For each validation image, record:

- Image type: synthetic demo, semi-real demo, or user-provided local photo.
- Background and lighting.
- Colony polarity: dark_on_light, light_on_dark, or mixed/unclear.
- auto_count.
- Human estimated count.
- Obvious missed colonies.
- Obvious false positives.
- image_quality_flag.
- Recommended manual correction or retake note.

## Repository Hygiene

- Do not commit user real photos into the repository unless the user explicitly approves a specific file.
- Use simulated images for automated tests.
- If a local real image is used for validation, document the local path and summary only.
- Do not include personal, clinical, regulated, or confidential image data in demo assets.

## Acceptance Standard

BioLabMate Colony Counter is acceptable for the v0.8 quick workflow when:

- Synthetic demo images keep stable counts.
- Blank images return zero.
- Dark-background, light-colony images do not return zero.
- Low-resolution images produce a review warning.
- Overlay output is visibly non-empty when colonies are detected.
- Excel export includes auto_count, corrected_count, manual_added, manual_removed, image_quality_flag, and a human-review statement.

Final counts must still be reviewed manually.
