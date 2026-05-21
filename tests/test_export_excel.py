from openpyxl import load_workbook

from src.export_excel import export_experiment_to_excel


def test_excel_export_contains_required_sheets(tmp_path):
    output_path = tmp_path / "report.xlsx"

    export_experiment_to_excel(
        output_path,
        {"experiment_name": "Smoke", "date": "2026-05-21", "operator": "Student", "experiment_type": "Dilution"},
        [{"stock_concentration": 100, "target_concentration": 10, "final_volume": 50}],
        [{"stock_volume": 5, "diluent_volume": 45}],
        "Simulated export test.",
    )

    workbook = load_workbook(output_path)

    assert {"Experiment_Info", "Input_Data", "Calculation_Result", "Notes"}.issubset(workbook.sheetnames)

