from openpyxl import load_workbook

from src.export_excel import export_colony_counter_to_excel, export_experiment_to_excel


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


def test_colony_counter_export_contains_review_sheets(tmp_path):
    output_path = tmp_path / "colony_report.xlsx"

    export_colony_counter_to_excel(
        output_path,
        {"experiment_name": "Colony", "date": "2026-05-21", "operator": "Student", "experiment_type": "Colony Counter"},
        {"threshold_method": "otsu", "artifact_area_percent": 4.2},
        [{"colony_id": 1, "area": 120.0}],
        {
            "auto_count": 1,
            "corrected_count": 1,
            "manual_added_count": 0,
            "manual_removed_count": 0,
            "glare_area_percent": 4.2,
            "image_quality_flag": "Good",
        },
        "Assisted count only.",
    )

    workbook = load_workbook(output_path)

    assert {"Experiment_Info", "Detection_Settings", "Colony_Table", "CFU_Result", "Notes"}.issubset(
        workbook.sheetnames
    )
    assert workbook["Notes"]["B3"].value == "review_statement"


def test_excel_export_serializes_nested_history_payloads(tmp_path):
    output_path = tmp_path / "nested_history_report.xlsx"

    export_experiment_to_excel(
        output_path,
        {"experiment_name": "Nested", "date": "2026-05-21", "operator": "Student", "experiment_type": "Colony Counter"},
        [{"settings": {"threshold_method": "otsu"}}],
        [{"cfu_result": {"corrected_count": 9}, "colony_table": [{"colony_id": 1}]}],
        "Nested payload export test.",
    )

    workbook = load_workbook(output_path)

    assert '"corrected_count": 9' in workbook["Calculation_Result"]["A4"].value
    assert '"colony_id": 1' in workbook["Calculation_Result"]["B4"].value
