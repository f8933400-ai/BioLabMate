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
    review_statement = "Assisted count only; final count requires human review."

    export_colony_counter_to_excel(
        output_path,
        {"experiment_name": "Colony", "date": "2026-05-21", "operator": "Student", "experiment_type": "Colony Counter"},
        {"threshold_method": "auto", "polarity": "auto", "artifact_area_percent": 4.2},
        [{"colony_id": 1, "area": 120.0}],
        {
            "selected_count_source": "corrected_count",
            "auto_count": 1,
            "corrected_count": 1,
            "manual_added_count": 0,
            "manual_removed_count": 0,
            "glare_area_percent": 4.2,
            "image_quality_flag": "Good",
            "review_statement": review_statement,
        },
        "Assisted count only.",
    )

    workbook = load_workbook(output_path)

    assert {"Experiment_Info", "Detection_Settings", "Colony_Table", "CFU_Result", "Notes"}.issubset(
        workbook.sheetnames
    )
    settings = {
        workbook["Detection_Settings"].cell(row=3, column=column).value: workbook["Detection_Settings"].cell(
            row=4, column=column
        ).value
        for column in range(1, workbook["Detection_Settings"].max_column + 1)
    }
    cfu_result = {
        workbook["CFU_Result"].cell(row=3, column=column).value: workbook["CFU_Result"].cell(row=4, column=column).value
        for column in range(1, workbook["CFU_Result"].max_column + 1)
    }

    assert settings["threshold_method"] == "auto"
    assert settings["polarity"] == "auto"
    assert cfu_result["selected_count_source"] == "corrected_count"
    assert cfu_result["auto_count"] == 1
    assert cfu_result["corrected_count"] == 1
    assert cfu_result["manual_added_count"] == 0
    assert cfu_result["manual_removed_count"] == 0
    assert cfu_result["image_quality_flag"] == "Good"
    assert cfu_result["review_statement"] == review_statement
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
