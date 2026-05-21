"""CFU calculator page."""

from __future__ import annotations

from dataclasses import asdict

from PySide6.QtCore import QDate
from PySide6.QtWidgets import (
    QAbstractItemView,
    QDateEdit,
    QFileDialog,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from src.calculations.cfu import CFUCalculationError, calculate_plate_results, summarize_by_sample
from src.database import DatabaseManager, ExperimentRecord, to_json
from src.export_excel import export_experiment_to_excel
from src.utils import resource_path, timestamp_for_filename


class CFUWidget(QWidget):
    experiment_type = "CFU"

    def __init__(self, database: DatabaseManager) -> None:
        super().__init__()
        self.database = database
        self.input_data: list[dict[str, object]] = []
        self.result_data: list[dict[str, object]] = []
        self.result_summary = ""

        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 22, 26, 22)
        layout.setSpacing(12)

        title = QLabel("微生物 CFU 计算器")
        title.setStyleSheet("font-size: 20px; font-weight: 700;")
        layout.addWidget(title)

        layout.addWidget(self._build_metadata_group())
        layout.addWidget(self._build_input_group(), stretch=2)
        layout.addWidget(self._build_result_group(), stretch=1)

    def _build_metadata_group(self) -> QGroupBox:
        group = QGroupBox("实验信息")
        grid = QGridLayout(group)
        self.experiment_name = QLineEdit("CFU Practice")
        self.operator = QLineEdit("Student")
        self.date = QDateEdit(QDate.currentDate())
        self.date.setCalendarPopup(True)
        self.notes = QTextEdit()
        self.notes.setFixedHeight(58)
        grid.addWidget(QLabel("实验名称"), 0, 0)
        grid.addWidget(self.experiment_name, 0, 1)
        grid.addWidget(QLabel("日期"), 0, 2)
        grid.addWidget(self.date, 0, 3)
        grid.addWidget(QLabel("操作者"), 1, 0)
        grid.addWidget(self.operator, 1, 1)
        grid.addWidget(QLabel("备注"), 1, 2)
        grid.addWidget(self.notes, 1, 3)
        return group

    def _build_input_group(self) -> QGroupBox:
        group = QGroupBox("平板数据")
        layout = QVBoxLayout(group)
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["样本编号", "稀释倍数", "涂布体积 mL", "菌落数"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        layout.addWidget(self.table)

        buttons = QHBoxLayout()
        add_button = QPushButton("添加行")
        add_button.clicked.connect(lambda: self.add_row())
        remove_button = QPushButton("删除选中行")
        remove_button.clicked.connect(self.remove_selected_rows)
        demo_button = QPushButton("导入 demo CSV")
        demo_button.clicked.connect(self.load_demo_csv)
        calculate_button = QPushButton("计算 CFU")
        calculate_button.clicked.connect(self.calculate)
        buttons.addWidget(add_button)
        buttons.addWidget(remove_button)
        buttons.addWidget(demo_button)
        buttons.addWidget(calculate_button)
        buttons.addStretch(1)
        layout.addLayout(buttons)

        self.add_row({"sample_id": "S1", "dilution_factor": 100000, "plated_volume_ml": 0.1, "colonies": 52})
        self.add_row({"sample_id": "S1", "dilution_factor": 100000, "plated_volume_ml": 0.1, "colonies": 48})
        return group

    def _build_result_group(self) -> QGroupBox:
        group = QGroupBox("结果")
        layout = QVBoxLayout(group)
        self.result_box = QTextEdit()
        self.result_box.setReadOnly(True)
        layout.addWidget(self.result_box)

        buttons = QHBoxLayout()
        save_button = QPushButton("保存到历史")
        save_button.clicked.connect(self.save_record)
        export_excel_button = QPushButton("导出 Excel")
        export_excel_button.clicked.connect(self.export_excel)
        export_csv_button = QPushButton("导出结果 CSV")
        export_csv_button.clicked.connect(self.export_result_csv)
        buttons.addWidget(save_button)
        buttons.addWidget(export_excel_button)
        buttons.addWidget(export_csv_button)
        buttons.addStretch(1)
        layout.addLayout(buttons)
        return group

    def add_row(self, values: dict[str, object] | None = None) -> None:
        values = values or {"sample_id": "", "dilution_factor": "", "plated_volume_ml": "", "colonies": ""}
        row = self.table.rowCount()
        self.table.insertRow(row)
        columns = ["sample_id", "dilution_factor", "plated_volume_ml", "colonies"]
        for column, key in enumerate(columns):
            self.table.setItem(row, column, QTableWidgetItem(str(values.get(key, ""))))

    def remove_selected_rows(self) -> None:
        selected_rows = sorted({index.row() for index in self.table.selectedIndexes()}, reverse=True)
        for row in selected_rows:
            self.table.removeRow(row)

    def _records_from_table(self) -> list[dict[str, object]]:
        records: list[dict[str, object]] = []
        for row in range(self.table.rowCount()):
            values = [
                self.table.item(row, column).text().strip() if self.table.item(row, column) else ""
                for column in range(4)
            ]
            if not any(values):
                continue
            sample_id, dilution, volume, colonies = values
            try:
                records.append(
                    {
                        "sample_id": sample_id or f"Sample {row + 1}",
                        "dilution_factor": float(dilution),
                        "plated_volume_ml": float(volume),
                        "colonies": colonies,
                    }
                )
            except ValueError as exc:
                raise CFUCalculationError(f"第 {row + 1} 行包含无效数字。") from exc
        if not records:
            raise CFUCalculationError("请至少输入一行平板数据。")
        return records

    def load_demo_csv(self) -> None:
        try:
            import pandas as pd

            demo_path = resource_path("demo_data/cfu_demo.csv")
            frame = pd.read_csv(demo_path)
            records = frame.to_dict(orient="records")
        except Exception as exc:  # noqa: BLE001 - GUI should show friendly errors.
            self._show_error(f"无法读取 demo CSV：{exc}")
            return
        self.table.setRowCount(0)
        for record in records:
            self.add_row(record)

    def calculate(self) -> None:
        try:
            records = self._records_from_table()
            plate_results = calculate_plate_results(records)
            summaries = summarize_by_sample(plate_results)
        except CFUCalculationError as exc:
            self._show_error(str(exc))
            return

        self.input_data = records
        self.result_data = []
        lines = ["单平板结果："]
        for result in plate_results:
            row = asdict(result)
            row["section"] = "Plate Result"
            self.result_data.append(row)
            lines.append(
                f"{result.sample_id}: {result.colonies} colonies, CFU/mL = {result.cfu_per_ml:.6g}, {result.warning}"
            )

        lines.append("")
        lines.append("样本汇总：")
        for summary in summaries:
            row = asdict(summary)
            row["section"] = "Summary"
            self.result_data.append(row)
            lines.append(
                f"{summary.sample_id}: n={summary.plate_count}, mean={summary.mean_cfu_per_ml:.6g}, "
                f"SD={summary.sd_cfu_per_ml:.6g}, CV={summary.cv_percent:.2f}%"
            )

        first_summary = summaries[0]
        self.result_summary = (
            f"{len(summaries)} sample(s), first mean CFU/mL {first_summary.mean_cfu_per_ml:.4g}"
        )
        self.result_box.setPlainText("\n".join(lines))

    def _experiment_info(self) -> dict[str, object]:
        return {
            "experiment_name": self.experiment_name.text().strip() or "Untitled Experiment",
            "date": self.date.date().toString("yyyy-MM-dd"),
            "operator": self.operator.text().strip() or "Student",
            "experiment_type": self.experiment_type,
        }

    def save_record(self) -> None:
        if not self.result_data:
            self._show_error("请先完成 CFU 计算，再保存实验记录。")
            return
        info = self._experiment_info()
        self.database.add_experiment(
            ExperimentRecord(
                experiment_name=str(info["experiment_name"]),
                date=str(info["date"]),
                operator=str(info["operator"]),
                experiment_type=self.experiment_type,
                result_summary=self.result_summary,
                notes=self.notes.toPlainText(),
                input_data_json=to_json(self.input_data),
                result_data_json=to_json(self.result_data),
            )
        )
        QMessageBox.information(self, "已保存", "实验记录已保存到历史。")

    def export_excel(self) -> None:
        if not self.result_data:
            self._show_error("请先完成 CFU 计算，再导出 Excel。")
            return
        default_name = timestamp_for_filename(self.experiment_name.text()) + "_cfu.xlsx"
        path, _ = QFileDialog.getSaveFileName(self, "导出 Excel", default_name, "Excel Workbook (*.xlsx)")
        if not path:
            return
        try:
            export_experiment_to_excel(path, self._experiment_info(), self.input_data, self.result_data, self.notes.toPlainText())
        except Exception as exc:  # noqa: BLE001
            self._show_error(f"导出失败：{exc}")
            return
        QMessageBox.information(self, "导出完成", f"Excel 已导出到：\n{path}")

    def export_result_csv(self) -> None:
        if not self.result_data:
            self._show_error("请先完成 CFU 计算，再导出 CSV。")
            return
        default_name = timestamp_for_filename(self.experiment_name.text()) + "_cfu_results.csv"
        path, _ = QFileDialog.getSaveFileName(self, "导出结果 CSV", default_name, "CSV (*.csv)")
        if not path:
            return
        try:
            import pandas as pd

            pd.DataFrame(self.result_data).to_csv(path, index=False)
        except Exception as exc:  # noqa: BLE001
            self._show_error(f"导出失败：{exc}")
            return
        QMessageBox.information(self, "导出完成", f"CSV 已导出到：\n{path}")

    def _show_error(self, message: str) -> None:
        QMessageBox.warning(self, "输入需要检查", message)
