# BioLabMate Validation Notes

BioLabMate is a teaching and portfolio project. These notes describe lightweight validation checks for the MVP and are not a formal laboratory validation package.

## Scope

- C1V1 dilution calculation.
- Mass, molarity, molecular weight conversion.
- Serial dilution planning.
- CFU/mL calculation and multi-plate summary statistics.
- Standard curve linear regression, R², and unknown concentration prediction.
- PCR master mix per-reaction and total volume calculation.
- Excel export with required sheets.

## PCR Formula Checks

- `reaction_count = sample_count x replicates`
- `effective_reaction_count = reaction_count x (1 + overage_percent / 100)`
- `water_per_reaction = reaction_volume - buffer - dNTP - forward_primer - reverse_primer - polymerase - template`
- `component_total = component_per_reaction x effective_reaction_count`
- `total_volume = reaction_volume x effective_reaction_count`

PCR boundary conditions:

- Sample count and replicate count must be positive integers.
- Reaction volume must be greater than 0.
- Overage must be non-negative.
- Component volumes must be non-negative.
- Negative water volume is invalid and should show a friendly error.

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
8. In the PCR module, confirm negative water volume is rejected.

## Important Boundary

All demo data are simulated. BioLabMate does not replace official laboratory SOPs, GMP systems, LIMS systems, or authorized review. Calculation results require human checking.
