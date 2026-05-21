# BioLabMate Validation Notes

BioLabMate is a teaching and portfolio project. These notes describe lightweight validation checks for the MVP and are not a formal laboratory validation package.

## Scope

- C1V1 dilution calculation.
- Mass, molarity, molecular weight conversion.
- Serial dilution planning.
- CFU/mL calculation and multi-plate summary statistics.
- Standard curve linear regression, R², and unknown concentration prediction.
- PCR master mix per-reaction and total volume calculation.
- Plate / Lane Map 96-well row-major layout calculation.
- Gel Lane Map lane assignment calculation.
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

## Plate / Lane Map Checks

- Plate capacity is 96 wells.
- Rows are `A` through `H`.
- Columns are `1` through `12`.
- Fill order is row-major from `A1` to `H12`.
- Layout order is Blank, Positive Control, Negative Control, then Sample wells.
- Sample wells use `sample_count x replicates` wells.
- Output rows include `well`, `sample_id`, `role`, and `replicate`.

Plate / Lane Map boundary conditions:

- Sample prefix is required.
- Sample count and replicate count must be positive integers.
- Blank, Positive Control, and Negative Control counts must be non-negative integers.
- Layouts requiring more than 96 wells are invalid and should show a friendly error.

## Gel Lane Map Checks

- Lane count is the gel capacity, such as 8, 12, or 16 lanes.
- Fill order is Marker / Ladder, Positive Control, Negative Control, then Sample lanes.
- Sample IDs are generated from `sample_prefix` and `sample_count`.
- Output rows include `lane`, `sample_id`, `role`, `expected_size_bp`, and `notes`.
- `expected_size_bp` is optional, but when provided it must be a positive integer.

Gel Lane Map boundary conditions:

- Lane count must be a positive integer.
- Sample prefix is required.
- Sample count must be a positive integer.
- Marker / Ladder, Positive Control, and Negative Control counts must be non-negative integers.
- Layouts requiring more lanes than the selected lane count are invalid and should show a friendly error.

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
9. In the Plate / Lane Map module, confirm layouts exceeding 96 wells are rejected.
10. In Gel Lane Map mode, confirm layouts exceeding the selected lane count are rejected.

## Important Boundary

All demo data are simulated. BioLabMate does not replace official laboratory SOPs, GMP systems, LIMS systems, or authorized review. Calculation results require human checking.
