# BioLabMate v0.1.0 Manual Release Checklist

Use this checklist before tagging or distributing a Windows `.exe` or macOS `.app`. All demo data used during this checklist must remain simulated.

## Environment

- [ ] Create a clean virtual environment with Python 3.11 or 3.12.
- [ ] Install release/dev dependencies with `python -m pip install -r requirements-dev.txt -c constraints.txt`.
- [ ] Run `python -m pytest` and confirm all tests pass.

## Launch App

- [ ] Start the app with `python app.py`.
- [ ] Confirm the main window title shows `BioLabMate`.
- [ ] Confirm the left navigation contains the MVP modules only: dilution, CFU, standard curve, history, and About.
- [ ] Confirm the About page states the learning/portfolio boundary and simulated demo data disclaimer.

## Dilution Calculator

- [ ] Open the dilution module.
- [ ] Run the default C1V1 calculation.
- [ ] Confirm stock volume, diluent volume, and calculation process are shown.
- [ ] Try an invalid zero or negative volume and confirm a friendly validation message appears.
- [ ] Export an Excel file and confirm it contains `Experiment_Info`, `Input_Data`, `Calculation_Result`, and `Notes`.

## CFU Calculator

- [ ] Open the CFU module.
- [ ] Import `demo_data/cfu_demo.csv` from the demo import button.
- [ ] Run CFU calculation.
- [ ] Confirm CFU/mL, mean, SD, CV, and count-range warnings are shown.
- [ ] Export the Excel report.
- [ ] Export the CSV result file.

## Standard Curve Analyzer

- [ ] Open the standard curve module.
- [ ] Import `demo_data/standard_curve_demo.csv`.
- [ ] Run linear regression.
- [ ] Confirm slope, intercept, R², unknown concentrations, and range status/warnings are shown.
- [ ] Confirm the standard curve chart renders in the app.
- [ ] Export the Excel report and confirm the chart sheet or external chart image path is handled as expected.
- [ ] Export the PNG chart.

## History And Traceability

- [ ] Save one dilution calculation to history.
- [ ] Save one CFU calculation to history.
- [ ] Save one standard curve calculation to history.
- [ ] Open the history page and filter by experiment type.
- [ ] Select each saved record and confirm full input data, calculation result, notes, and chart/attachment path appear in the detail panel.
- [ ] Use "从历史重新导出 Excel" and confirm the generated workbook opens.

## macOS Packaging

- [ ] Build on a real macOS machine with Python 3.11 or 3.12.
- [ ] Run `pyinstaller --noconfirm packaging/BioLabMate.spec`.
- [ ] Open `dist/BioLabMate/BioLabMate` or the generated app bundle, depending on the chosen PyInstaller mode.
- [ ] Confirm demo CSV import, chart generation, SQLite history, and Excel export work from the packaged app.
- [ ] Confirm the SQLite database is created under `~/Library/Application Support/BioLabMate`.

## Windows Packaging

- [ ] Build on a real Windows machine with Python 3.11 or 3.12.
- [ ] Run `pyinstaller --noconfirm packaging\BioLabMate.spec`.
- [ ] Open the generated `BioLabMate.exe`.
- [ ] Confirm demo CSV import, chart generation, SQLite history, and Excel export work from the packaged app.
- [ ] Confirm the SQLite database is created under `%LOCALAPPDATA%\BioLabMate`.

## Final Release Notes

- [ ] Confirm no real experimental data is packaged.
- [ ] Confirm `.venv`, `__pycache__`, `.pytest_cache`, `build`, and `dist` are not included in version control.
- [ ] Confirm README, packaging notes, and this checklist match the final release commands.
