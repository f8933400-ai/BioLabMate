# BioLabMate Manual UI Test

This checklist verifies the visible desktop interface. Passing `pytest` confirms calculation logic, but it does not replace opening and manually checking the PySide6 window.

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
   - Plate / Lane Map
   - 实验历史
   - About

## Navigate Modules

1. Click each item in the left navigation.
2. Confirm the right-side content changes and no Python traceback appears.

## Dilution Module

1. Open 配液与稀释.
2. Use the default C1V1 values or enter:
   - Stock concentration: `100`
   - Target concentration: `10`
   - Final volume: `50`
3. Click the dilution calculation button.
4. Confirm the result shows stock volume, diluent volume, and calculation process.

## CFU Module

1. Open 微生物 CFU.
2. Click the demo CSV import button.
3. Confirm simulated demo rows appear.
4. Run the CFU calculation.
5. Confirm CFU/mL, mean, SD, CV, and any count warnings appear.
6. Export an Excel report and confirm the workbook opens.

## Standard Curve Module

1. Open 标准曲线.
2. Click the demo CSV import button.
3. Run the standard curve analysis.
4. Confirm slope, intercept, R², unknown sample results, and range warnings appear.
5. Confirm the chart appears in the right-side chart area.
6. Export the chart PNG and Excel report.

## PCR Master Mix Module

1. Open PCR Master Mix.
2. Enter sample count, replicate count, reaction volume, and overage percent.
3. Enter per-tube volumes for buffer, dNTP, forward primer, reverse primer, polymerase, and template.
4. Run the PCR master mix calculation.
5. Confirm water volume is calculated automatically.
6. Confirm the result shows per-reaction volumes and total volumes.
7. Try component volumes that exceed the reaction volume and confirm a friendly error appears.
8. Save the PCR record to history.
9. Export the PCR Excel report and confirm the workbook opens.

## Plate / Lane Map Module

1. Open Plate / Lane Map.
2. Enter sample prefix, sample count, replicate count, and Blank / Positive Control / Negative Control counts.
3. Generate the plate map.
4. Confirm the 96-well table fills from A1 across each row.
5. Confirm the result table shows `well`, `sample_id`, `role`, and `replicate`.
6. Try a layout that exceeds 96 wells and confirm a friendly error appears.
7. Save the plate map record to history.
8. Export the plate map Excel report and confirm the workbook opens.

## History

1. Save at least one calculated result to history.
2. Open 实验历史.
3. Select the saved record.
4. Confirm the detail panel shows input data, calculation result, notes, and attachment/chart path if applicable.
5. Click 从历史重新导出 Excel.
6. Confirm the exported workbook opens.

## Close The App

1. Close the BioLabMate window.
2. Confirm the terminal or command window returns without an error traceback.
