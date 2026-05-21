# BioLabMate Validation Notes

BioLabMate is a teaching and portfolio project. These notes describe lightweight validation checks for the MVP and are not a formal laboratory validation package.

## Scope

- C1V1 dilution calculation.
- Mass, molarity, molecular weight conversion.
- Serial dilution planning.
- CFU/mL calculation and multi-plate summary statistics.
- Standard curve linear regression, R², and unknown concentration prediction.
- Excel export with required sheets.

## Manual Checks

1. Run `pytest` and confirm all unit tests pass.
2. Start the desktop app with `python app.py`.
3. Open each module and calculate with the prefilled simulated demo values.
4. Confirm invalid zero or negative inputs show friendly messages instead of Python tracebacks.
5. Export an Excel report and confirm the workbook contains:
   - `Experiment_Info`
   - `Input_Data`
   - `Calculation_Result`
   - `Notes`
6. In the standard curve module, confirm a PNG chart is generated and can be exported.
7. Save at least one record from each module and confirm it appears in History.

## Important Boundary

All demo data are simulated. BioLabMate does not replace official laboratory SOPs, GMP systems, LIMS systems, or authorized review. Calculation results require human checking.

