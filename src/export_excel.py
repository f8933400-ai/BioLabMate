"""Excel export helpers."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from openpyxl import Workbook
from openpyxl.drawing.image import Image as ExcelImage
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


HEADER_FILL = PatternFill("solid", fgColor="DCEFEA")
TITLE_FILL = PatternFill("solid", fgColor="0F766E")
TITLE_FONT = Font(color="FFFFFF", bold=True)
HEADER_FONT = Font(bold=True, color="111827")


def _normalise_rows(data: Any) -> list[dict[str, Any]]:
    if data is None:
        return []
    if hasattr(data, "to_dict"):
        return list(data.to_dict(orient="records"))
    if isinstance(data, dict):
        return [data]
    if isinstance(data, list):
        if not data:
            return []
        if isinstance(data[0], dict):
            return data
        return [{"value": item} for item in data]
    return [{"value": data}]


def _excel_value(value: Any) -> Any:
    if isinstance(value, (dict, list, tuple)):
        return json.dumps(value, ensure_ascii=False, default=str)
    return value


def _write_title(sheet, title: str) -> None:
    sheet["A1"] = title
    sheet["A1"].fill = TITLE_FILL
    sheet["A1"].font = TITLE_FONT
    sheet["A1"].alignment = Alignment(horizontal="center")
    sheet.merge_cells(start_row=1, start_column=1, end_row=1, end_column=4)


def _write_rows(sheet, data: Any, start_row: int = 3) -> int:
    rows = _normalise_rows(data)
    if not rows:
        sheet.cell(row=start_row, column=1, value="No data")
        return start_row + 1

    headers: list[Any] = []
    for row in rows:
        for key in row:
            if key not in headers:
                headers.append(key)

    for column_index, header in enumerate(headers, start=1):
        cell = sheet.cell(row=start_row, column=column_index, value=str(header))
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center")

    for row_index, row in enumerate(rows, start=start_row + 1):
        for column_index, header in enumerate(headers, start=1):
            sheet.cell(row=row_index, column=column_index, value=_excel_value(row.get(header)))
    return start_row + len(rows) + 1


def _autosize(sheet) -> None:
    for column_cells in sheet.columns:
        column_letter = get_column_letter(column_cells[0].column)
        max_length = 12
        for cell in column_cells:
            value = cell.value
            if value is not None:
                max_length = max(max_length, min(len(str(value)) + 2, 48))
        sheet.column_dimensions[column_letter].width = max_length
    sheet.freeze_panes = "A4"


def export_experiment_to_excel(
    output_path: str | Path,
    experiment_info: dict[str, Any],
    input_data: Any,
    calculation_result: Any,
    notes: str = "",
    chart_image_path: str | Path | None = None,
) -> Path:
    """Create an .xlsx report with required BioLabMate sheets."""

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    workbook = Workbook()
    workbook.remove(workbook.active)

    sheets = {
        "Experiment_Info": experiment_info,
        "Input_Data": input_data,
        "Calculation_Result": calculation_result,
        "Notes": {"notes": notes},
    }

    for sheet_name, data in sheets.items():
        sheet = workbook.create_sheet(sheet_name)
        _write_title(sheet, sheet_name)
        _write_rows(sheet, data)
        _autosize(sheet)

    if chart_image_path:
        chart_path = Path(chart_image_path)
        if chart_path.exists():
            chart_sheet = workbook.create_sheet("Chart")
            _write_title(chart_sheet, "Standard Curve Chart")
            image = ExcelImage(str(chart_path))
            image.anchor = "A3"
            chart_sheet.add_image(image)
            chart_sheet.column_dimensions["A"].width = 24

    workbook.save(path)
    return path


def export_colony_counter_to_excel(
    output_path: str | Path,
    experiment_info: dict[str, Any],
    detection_settings: Any,
    colony_table: Any,
    cfu_result: Any,
    notes: str = "",
) -> Path:
    """Create a Colony Counter report with review-oriented sheets."""

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    workbook = Workbook()
    workbook.remove(workbook.active)

    sheets = {
        "Experiment_Info": experiment_info,
        "Detection_Settings": detection_settings,
        "Colony_Table": colony_table,
        "CFU_Result": cfu_result,
        "Notes": {
            "notes": notes,
            "review_statement": (
                "Colony Counter is an assisted counting tool. Final counts require human review."
            ),
        },
    }

    for sheet_name, data in sheets.items():
        sheet = workbook.create_sheet(sheet_name)
        _write_title(sheet, sheet_name)
        _write_rows(sheet, data)
        _autosize(sheet)

    workbook.save(path)
    return path
