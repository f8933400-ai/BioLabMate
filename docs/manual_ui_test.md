# BioLabMate Manual UI Test

This checklist verifies the visible desktop interface. Passing `pytest` confirms calculation logic, but it does not replace opening and manually checking the PySide6 window.

For the focused v0.7.0-dev release-candidate walkthrough, use `docs/manual_ui_acceptance_v0.7.0-dev.md`. Automated reference screenshots are saved in `docs/screenshots/v0.7.0-dev/`.

## Open The App

1. Start BioLabMate with one of these methods:
   - Source: `python app.py`
   - macOS: double-click `run_macos.command`
   - Packaged macOS one-dir: open `dist/BioLabMate/BioLabMate`
2. Confirm the window appears.
3. Confirm the top title shows `BioLabMate`.
4. Confirm the left navigation shows:
   - 配液与稀释
   - 微生物 CFU
   - 标准曲线
   - PCR Master Mix
   - Primer / DNA Helper
   - Plate / Lane Map
   - Colony Counter
   - 实验历史
   - About

## Navigate Modules

1. Click each item in the left navigation.
2. Confirm the right-side content changes and no Python traceback appears.
3. Resize the main window smaller and larger. Confirm the frame can be resized and large pages remain usable with scroll bars when needed.

## Language Switch

1. Confirm the default language is Chinese.
2. Use the top language selector to choose `English`.
3. Confirm the left navigation changes to `Dilution`, `Microbial CFU`, `Standard Curve`, `PCR Master Mix`, `Primer / DNA Helper`, `Plate / Lane Map`, `Colony Counter`, `History`, and `About`.
4. Confirm the About page boundary statement is shown in English.
5. Open Dilution and confirm the page title is `Dilution Calculator`, the C1V1 group remains `C1V1 = C2V2`, and the primary button reads `Calculate Dilution`.
6. Enter a value in the Dilution stock concentration field, switch back to `中文`, and confirm the typed value remains in the field.
7. Open Microbial CFU and confirm the page title is `Microbial CFU Calculator`, the input group is `Plate Data`, and table headers keep `sample_id`, `dilution_factor`, and `plated_volume_ml` stable.
8. Enter a CFU table value, switch back to `中文`, and confirm the typed table value remains in place.
9. Open Standard Curve and confirm the page title is `Standard Curve Analyzer`, the standards group is `Standards`, and table headers keep `concentration`, `absorbance`, and `sample_id` stable.
10. Enter a standard or unknown table value and a note, switch back to `中文`, and confirm the typed values remain in place.
11. Open PCR Master Mix and confirm the page title is `PCR Master Mix Calculator`, the reaction group is `Reaction Setup`, and component labels keep `buffer`, `dNTP`, `primer`, `polymerase`, `template`, `water`, `overage`, and `uL` stable where applicable.
12. Enter a PCR reaction parameter, component volume, and note, switch back to `中文`, and confirm the typed values remain in place.
13. Open Primer / DNA Helper and confirm the page title stays `Primer / DNA Helper`, with sequence and dilution labels shown in English.
14. Enter a forward primer sequence and notes, switch back to `中文`, and confirm the typed values remain in place.
15. Open Plate / Lane Map and confirm `Mode`, `Generate Map`, `Clear Results`, `Save to History`, and `Export Excel` appear in English.
16. Generate a 96-well plate map, switch back to `中文`, and confirm the selected mode, input values, generated wells, and result summary remain in place.
17. Switch to Gel Lane Map, generate a lane map, switch to `English`, and confirm generated lanes remain in place.
18. Open History and confirm `History`, `Experiment Type`, `All`, `Refresh`, and `Re-export Excel from History` appear in English.
19. Select a filtered history record, switch back to `中文`, and confirm the filter, selected record, detail content, and table rows remain in place.
20. Open Colony Counter and confirm the quick tab shows `Quick Count`, `Import Image and Count`, and an English ready status.
21. Type a sample ID, switch back to `中文`, and confirm the typed value remains in the field.
22. Confirm scientific fields remain stable, including `CFU/mL`, `SD`, `CV`, `sample_id`, `dilution_factor`, `plated_volume_ml`, `slope`, `intercept`, `R²`, `absorbance`, `concentration`, `C1V1 = C2V2`, `PCR`, `master mix`, `buffer`, `dNTP`, `primer`, `polymerase`, `template`, `water`, `overage`, `uL`, `forward primer`, `reverse primer`, `reverse complement`, `GC%`, `Tm`, `stock concentration`, `well`, `lane`, `role`, `replicate`, `Blank`, `Positive Control`, `Negative Control`, `Marker / Ladder`, `expected_size_bp`, `OD600`, `colony_id`, `auto_count`, and `corrected_count`.

## Dilution Module

1. Open 配液与稀释.
2. Use the default C1V1 values or enter:
   - Stock concentration: `100`
   - Target concentration: `10`
   - Final volume: `50`
3. Click the dilution calculation button.
4. Confirm the result shows stock volume, diluent volume, and calculation process.
5. Switch to `English` and confirm Dilution labels, buttons, result text, save/export prompts, and friendly validation messages are shown in English.
6. Confirm switching languages does not clear entered values in the Dilution module.

## CFU Module

1. Open 微生物 CFU.
2. Click the demo CSV import button.
3. Confirm simulated demo rows appear.
4. Run the CFU calculation.
5. Confirm CFU/mL, mean, SD, CV, and any count warnings appear.
6. Switch to `English` and confirm CFU labels, table headers, result text, save/export prompts, and friendly validation messages are shown in English.
7. Confirm switching languages does not clear table values or experiment metadata in the CFU module.
8. Export an Excel report and confirm the workbook opens.

## Standard Curve Module

1. Open 标准曲线.
2. Click the demo CSV import button.
3. Run the standard curve analysis.
4. Confirm slope, intercept, R², unknown sample results, and range warnings appear.
5. Confirm the chart appears in the right-side chart area.
6. Switch to `English` and confirm Standard Curve labels, table headers, result text, chart prompt/failure text, save/export prompts, and friendly validation messages are shown in English.
7. Confirm switching languages does not clear standard rows, unknown rows, notes, or calculated results.
8. Export the chart PNG and Excel report.

## PCR Master Mix Module

1. Open PCR Master Mix.
2. Enter sample count, replicate count, reaction volume, and overage percent.
3. Enter per-tube volumes for buffer, dNTP, forward primer, reverse primer, polymerase, and template.
4. Run the PCR master mix calculation.
5. Confirm water volume is calculated automatically.
6. Confirm the result shows per-reaction volumes and total volumes.
7. Switch to `English` and confirm PCR labels, component labels, result text, save/export prompts, and friendly validation messages are shown in English.
8. Confirm switching languages does not clear reaction parameters, component volumes, notes, or calculated results.
9. Try component volumes that exceed the reaction volume and confirm a friendly error appears.
10. Save the PCR record to history.
11. Export the PCR Excel report and confirm the workbook opens.

## Primer / DNA Helper Module

1. Open Primer / DNA Helper.
2. Enter a forward primer sequence with spaces or line breaks and confirm it is cleaned for calculation.
3. Optionally enter a reverse primer sequence.
4. Run the Primer / DNA calculation.
5. Confirm the result shows sequence length, GC%, AT%, reverse complement, simple Tm, warnings, and primer dilution volumes.
6. Confirm the page states or implies Tm is a simple estimate and does not replace formal primer design software.
7. Try a sequence containing an invalid character and confirm a friendly error appears.
8. Try target working concentration greater than stock concentration and confirm a friendly error appears.
9. Switch to `English` and confirm labels, result text, save/export prompts, and friendly validation messages are shown in English.
10. Confirm switching languages does not clear primer sequences, notes, or calculated results.
11. Save the Primer / DNA Helper record to history.
12. Export the Primer / DNA Helper Excel report and confirm it contains `Experiment_Info`, `Input_Data`, `Calculation_Result`, and `Notes`.

## Plate / Lane Map Module

1. Open Plate / Lane Map.
2. Select `96-well Plate Map`.
3. Enter sample prefix, sample count, replicate count, and Blank / Positive Control / Negative Control counts.
4. Generate the plate map.
5. Confirm the 96-well table fills from A1 across each row.
6. Confirm the result table shows `well`, `sample_id`, `role`, and `replicate`.
7. Switch to `English` and confirm Plate / Lane Map labels, mode names, button text, result text, and friendly validation messages are shown in English.
8. Confirm switching languages does not clear the selected mode, input values, notes, generated map, or result summary.
9. Try a layout that exceeds 96 wells and confirm a friendly error appears.
10. Save the plate map record to history.
11. Export the plate map Excel report and confirm the workbook opens.

## Gel Lane Map Mode

1. Open Plate / Lane Map.
2. Select `Gel Lane Map`.
3. Enter lane count, sample prefix, sample count, Marker / Ladder count, Positive Control count, Negative Control count, expected size in bp, and lane notes.
4. Generate the lane map.
5. Confirm the lane table fills from lane 1 downward.
6. Confirm the result table shows `lane`, `sample_id`, `role`, `expected_size_bp`, and `notes`.
7. Switch languages and confirm generated lane rows, selected mode, input values, notes, and result summary remain in place.
8. Try a layout that exceeds the lane count and confirm a friendly error appears.
9. Save the gel lane map record to history.
10. Export the gel lane map Excel report and confirm the workbook opens.

## Colony Counter Module

1. Open Colony Counter.
2. Confirm the default tab is `快速计数`.
3. Choose `demo_data/colony_counter_demo.png` with `导入图片并计数`.
4. Confirm the app automatically runs colony detection and updates the quick status summary with `auto_count`, `corrected_count`, `CFU/mL`, and `image_quality_flag`.
5. Fill or review `sample_id`, dilution factor, plated volume, medium, incubation time, and notes.
6. Without opening `高级设置`, save the Colony Counter record to history and export the Excel report.
7. Confirm the original image, mask preview, and overlay annotation image are visible after scrolling when needed in a 900 x 600 window.
8. Click `导出 overlay PNG` and confirm the PNG file opens and shows the numbered candidate-colony overlay.
9. Confirm the colony table shows `colony_id`, centroid, area, diameter, and circularity.
10. Open the `高级设置` tab.
11. Confirm threshold, polarity, blur, area, circularity, watershed, ROI mode, removed colony IDs, and manual added count are available there.
12. Confirm ROI mode offers `Full image`, `Auto plate mask`, and `Manual rectangle`.
13. Select `Manual rectangle`, enter pixel values for `x`, `y`, `width`, and `height`, and confirm detection is limited to that rectangle.
14. Try an out-of-bounds manual rectangle and confirm a friendly warning appears.
15. Enter removed colony IDs such as `1,4,8` and a manual added count.
16. Calculate corrected count and CFU/mL.
17. Confirm low count or TNTC/crowded warnings appear when count is outside 30-300.
18. Confirm artifact or glare warnings are reviewed manually; the app must not claim to recover blocked colonies.
19. Export the Colony Counter Excel report and confirm it contains `Experiment_Info`, `Detection_Settings`, `Colony_Table`, `CFU_Result`, and `Notes`.
20. Confirm the user-facing interpretation remains clear: Colony Counter is traditional image processing plus manual correction, does not use AI models, and the demo image is synthetic data.
21. Confirm reflective glare, droplets, low contrast, crowded plates, and touching colonies are treated as manual-review conditions.

## History

1. Save at least one calculated result to history.
2. Open 实验历史.
3. Select the saved record.
4. Confirm the detail panel shows input data, calculation result, notes, and attachment/chart path if applicable.
5. Switch to `English` and confirm History labels, table headers, detail section titles, and export prompts are shown in English.
6. Confirm switching languages does not clear the current experiment-type filter, selected record, detail content, or loaded table rows.
7. Confirm `全部` / `All` uses the same all-records filter and does not hide saved records.
8. Click 从历史重新导出 Excel / `Re-export Excel from History`.
9. Confirm the exported workbook opens and still contains `Experiment_Info`, `Input_Data`, `Calculation_Result`, and `Notes`.

## Close The App

1. Close the BioLabMate window.
2. Confirm the terminal or command window returns without an error traceback.

## v0.6.0-dev Student-View Conclusion

- Date checked: 2026-05-21
- macOS source UI at 900 x 600: passed.
- Colony Counter default entry: passed. A student can start with `导入图片并计数` and see the key count summary without opening advanced settings.
- Colony Counter demo image: passed. The quick summary shows `auto_count=8`, `corrected_count=8`, `CFU/mL=8e+04`, and `image_quality_flag=Good`.
- Basic Colony Counter record without advanced settings: passed. Save history and Excel export both work from the quick flow.
- Colony Counter overlay PNG export: added in v0.8.0-dev and covered by automated tests; visible UI acceptance is pending after the next packaged build.
- Colony Counter ROI controls: added in v0.8.0-dev and covered by automated tests for full image, auto plate mask, manual rectangle, out-of-bounds warning, payload fields, and overlay export; visible UI acceptance is pending after the next packaged build.
- Advanced settings: passed. Threshold, area filters, watershed, removed colony IDs, and manual added count remain available in the secondary tab.
- History traceability: passed. The saved Colony Counter record can be filtered, inspected, and re-exported.
- Windows validation: pending. This checklist does not claim Windows has been verified.

## v0.7.0-dev Bilingual UI Conclusion

- Date checked: 2026-05-23
- Default Chinese UI: passed.
- English navigation labels: passed.
- Language switching without clearing current user input: passed.
- About page English boundary statement: passed.
- Colony Counter quick entry and quick status in English: passed.
- Dilution full bilingual pass: passed for title, groups, labels, buttons, result text, validation, save/export prompts, and input preservation.
- CFU bilingual automated/offscreen check: passed for title, experiment info, table headers, buttons, result text, validation, save/export prompts, and table input preservation; include this flow in the next visible manual UI run.
- Standard Curve bilingual automated/offscreen check: passed for title, experiment info, table headers, buttons, chart prompt, result rerendering, validation, save/export prompts, and table/notes preservation; include this flow in the next visible manual UI run.
- PCR bilingual automated/offscreen check: passed for title, experiment info, reaction/component labels, result rerendering, validation, save/export prompts, and reaction/component input preservation; include this flow in the next visible manual UI run.
- Primer / DNA Helper bilingual automated/offscreen check: added in v0.8.0-dev for labels, result rerendering, validation, save/export prompts, input preservation, History save, and Excel export; visible UI acceptance is pending after the next packaged build.
- Plate / Lane Map bilingual automated/offscreen check: passed for title, experiment info, mode labels, action buttons, result rerendering, validation, mode/input/notes/map preservation, and stable export fields; include this flow in the next visible manual UI run.
- History bilingual automated/offscreen check: passed for title, filter label, stable `全部`/`All` filter data, table headers, detail sections, selected-record preservation, re-export prompts, and unchanged Excel sheet names; include this flow in the next visible manual UI run.
- MainWindow bilingual release-candidate smoke: passed for Chinese startup, English startup, all v0.7 pages, and one-page input/result preservation after language switching. v0.8.0-dev adds a 9th page, Primer / DNA Helper, covered by automated offscreen tests.
- Shared numeric validation fallback: passed. Future callers can request English error text instead of leaking Chinese fallback text.
- macOS one-dir packaging: rebuilt from current v0.7.0-dev source on 2026-05-23 and passed offscreen startup smoke. Rerun this smoke check after future rebuilds.
- Local delivery package: created at `release_artifacts/BioLabMate-v0.7.0-dev-macos.zip` with checksum file `release_artifacts/BioLabMate-v0.7.0-dev-macos.zip.sha256`.
- Colony Counter scientific fields remain stable: passed.
- Windows validation: pending. This checklist does not claim Windows has been verified.
