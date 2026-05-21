"""Standard curve analyzer page."""

from __future__ import annotations

from datetime import datetime
from shutil import copyfile

from PySide6.QtCore import QDate, Qt
from PySide6.QtGui import QPixmap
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
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from src.calculations.standard_curve import (
    StandardCurveError,
    generate_standard_curve_plot,
    linear_regression,
    predict_unknowns,
)
from src.database import DatabaseManager, ExperimentRecord, to_json
from src.export_excel import export_experiment_to_excel
from src.utils import ensure_directory, get_user_data_dir, resource_path, timestamp_for_filename


class StandardCurveWidget(QWidget):
    experiment_type = "Standard Curve"

    def __init__(self, database: DatabaseManager) -> None:
        super().__init__()
        self.database = database
        self.input_data: list[dict[str, object]] = []
        self.result_data: list[dict[str, object]] = []
        self.result_summary = ""
        self.chart_path = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 22, 26, 22)
        layout.setSpacing(12)

        title = QLabel("标准曲线分析器")
        title.setStyleSheet("font-size: 20px; font-weight: 700;")
        layout.addWidget(title)

        layout.addWidget(self._build_metadata_group())

        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(self._build_input_group())
        splitter.addWidget(self._build_result_group())
        splitter.setSizes([560, 520])
        layout.addWidget(splitter, stretch=1)

    def _build_metadata_group(self) -> QGroupBox:
        group = QGroupBox("实验信息")
        grid = QGridLayout(group)
        self.experiment_name = QLineEdit("Standard Curve Practice")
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

    def _build_input_group(self) -> QWidget:
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 8, 0)

        standards_group = QGroupBox("标准品")
        standards_layout = QVBoxLayout(standards_group)
        self.standard_table = QTableWidget(0, 2)
        self.standard_table.setHorizontalHeaderLabels(["浓度", "吸光度"])
        self.standard_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.standard_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        standards_layout.addWidget(self.standard_table)
        standard_buttons = QHBoxLayout()
        add_standard = QPushButton("添加标准品")
        add_standard.clicked.connect(lambda: self.add_standard_row())
        remove_standard = QPushButton("删除选中")
        remove_standard.clicked.connect(lambda: self.remove_selected_rows(self.standard_table))
        standard_buttons.addWidget(add_standard)
        standard_buttons.addWidget(remove_standard)
        standard_buttons.addStretch(1)
        standards_layout.addLayout(standard_buttons)

        unknown_group = QGroupBox("未知样品")
        unknown_layout = QVBoxLayout(unknown_group)
        self.unknown_table = QTableWidget(0, 2)
        self.unknown_table.setHorizontalHeaderLabels(["样本编号", "吸光度"])
        self.unknown_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.unknown_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        unknown_layout.addWidget(self.unknown_table)
        unknown_buttons = QHBoxLayout()
        add_unknown = QPushButton("添加未知样品")
        add_unknown.clicked.connect(lambda: self.add_unknown_row())
        remove_unknown = QPushButton("删除选中")
        remove_unknown.clicked.connect(lambda: self.remove_selected_rows(self.unknown_table))
        demo_button = QPushButton("导入 demo CSV")
        demo_button.clicked.connect(self.load_demo_csv)
        calculate_button = QPushButton("分析标准曲线")
        calculate_button.clicked.connect(self.calculate)
        unknown_buttons.addWidget(add_unknown)
        unknown_buttons.addWidget(remove_unknown)
        unknown_buttons.addWidget(demo_button)
        unknown_buttons.addWidget(calculate_button)
        unknown_buttons.addStretch(1)
        unknown_layout.addLayout(unknown_buttons)

        layout.addWidget(standards_group, stretch=1)
        layout.addWidget(unknown_group, stretch=1)

        for concentration, absorbance in [(0, 0.05), (1, 0.18), (2, 0.31), (4, 0.58), (8, 1.1)]:
            self.add_standard_row({"concentration": concentration, "absorbance": absorbance})
        self.add_unknown_row({"sample_id": "U1", "absorbance": 0.45})
        return container

    def _build_result_group(self) -> QWidget:
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(8, 0, 0, 0)

        result_group = QGroupBox("结果")
        result_layout = QVBoxLayout(result_group)
        self.result_box = QTextEdit()
        self.result_box.setReadOnly(True)
        result_layout.addWidget(self.result_box)

        self.chart_label = QLabel("标准曲线图将在这里显示")
        self.chart_label.setAlignment(Qt.AlignCenter)
        self.chart_label.setMinimumHeight(260)
        self.chart_label.setStyleSheet("background: white; border: 1px solid #cfd9d6; border-radius: 6px;")
        result_layout.addWidget(self.chart_label)

        buttons = QHBoxLayout()
        save_button = QPushButton("保存到历史")
        save_button.clicked.connect(self.save_record)
        export_excel_button = QPushButton("导出 Excel")
        export_excel_button.clicked.connect(self.export_excel)
        export_chart_button = QPushButton("导出图表 PNG")
        export_chart_button.clicked.connect(self.export_chart)
        buttons.addWidget(save_button)
        buttons.addWidget(export_excel_button)
        buttons.addWidget(export_chart_button)
        buttons.addStretch(1)
        result_layout.addLayout(buttons)

        layout.addWidget(result_group)
        return container

    def add_standard_row(self, values: dict[str, object] | None = None) -> None:
        values = values or {"concentration": "", "absorbance": ""}
        row = self.standard_table.rowCount()
        self.standard_table.insertRow(row)
        self.standard_table.setItem(row, 0, QTableWidgetItem(str(values.get("concentration", ""))))
        self.standard_table.setItem(row, 1, QTableWidgetItem(str(values.get("absorbance", ""))))

    def add_unknown_row(self, values: dict[str, object] | None = None) -> None:
        values = values or {"sample_id": "", "absorbance": ""}
        row = self.unknown_table.rowCount()
        self.unknown_table.insertRow(row)
        self.unknown_table.setItem(row, 0, QTableWidgetItem(str(values.get("sample_id", ""))))
        self.unknown_table.setItem(row, 1, QTableWidgetItem(str(values.get("absorbance", ""))))

    def remove_selected_rows(self, table: QTableWidget) -> None:
        selected_rows = sorted({index.row() for index in table.selectedIndexes()}, reverse=True)
        for row in selected_rows:
            table.removeRow(row)

    def load_demo_csv(self) -> None:
        try:
            import pandas as pd

            frame = pd.read_csv(resource_path("demo_data/standard_curve_demo.csv"))
            standards = frame[frame["type"] == "standard"]
            unknowns = frame[frame["type"] == "unknown"]
        except Exception as exc:  # noqa: BLE001
            self._show_error(f"无法读取 demo CSV：{exc}")
            return

        self.standard_table.setRowCount(0)
        for _, row in standards.iterrows():
            self.add_standard_row({"concentration": row["concentration"], "absorbance": row["absorbance"]})
        self.unknown_table.setRowCount(0)
        for _, row in unknowns.iterrows():
            self.add_unknown_row({"sample_id": row["sample_id"], "absorbance": row["absorbance"]})

    def _read_standards(self) -> list[dict[str, float]]:
        rows: list[dict[str, float]] = []
        for row in range(self.standard_table.rowCount()):
            concentration_text = self.standard_table.item(row, 0).text().strip() if self.standard_table.item(row, 0) else ""
            absorbance_text = self.standard_table.item(row, 1).text().strip() if self.standard_table.item(row, 1) else ""
            if not concentration_text and not absorbance_text:
                continue
            try:
                rows.append({"concentration": float(concentration_text), "absorbance": float(absorbance_text)})
            except ValueError as exc:
                raise StandardCurveError(f"标准品第 {row + 1} 行包含无效数字。") from exc
        if len(rows) < 2:
            raise StandardCurveError("请至少输入两个标准品点。")
        return rows

    def _read_unknowns(self) -> list[dict[str, object]]:
        rows: list[dict[str, object]] = []
        for row in range(self.unknown_table.rowCount()):
            sample_id = self.unknown_table.item(row, 0).text().strip() if self.unknown_table.item(row, 0) else ""
            absorbance_text = self.unknown_table.item(row, 1).text().strip() if self.unknown_table.item(row, 1) else ""
            if not sample_id and not absorbance_text:
                continue
            try:
                rows.append({"sample_id": sample_id or f"Unknown {row + 1}", "absorbance": float(absorbance_text)})
            except ValueError as exc:
                raise StandardCurveError(f"未知样品第 {row + 1} 行包含无效数字。") from exc
        return rows

    def calculate(self) -> None:
        try:
            standard_rows = self._read_standards()
            unknown_rows = self._read_unknowns()
            concentrations = [row["concentration"] for row in standard_rows]
            absorbances = [row["absorbance"] for row in standard_rows]
            regression = linear_regression(concentrations, absorbances)
            predictions = predict_unknowns(unknown_rows, regression, concentrations)
            plot_dir = ensure_directory(get_user_data_dir() / "plots")
            filename = "standard_curve_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".png"
            self.chart_path = generate_standard_curve_plot(
                concentrations,
                absorbances,
                regression,
                plot_dir / filename,
                predictions,
            )
        except (ValueError, StandardCurveError) as exc:
            self._show_error(str(exc))
            return

        self.input_data = [{"section": "standard", **row} for row in standard_rows]
        self.input_data.extend({"section": "unknown", **row} for row in unknown_rows)
        self.result_data = [
            {
                "section": "Regression",
                "slope": regression.slope,
                "intercept": regression.intercept,
                "r_squared": regression.r_squared,
                "n_points": regression.n_points,
                "warning": regression.warning,
            }
        ]
        self.result_data.extend({"section": "Unknown Prediction", **row} for row in predictions)

        lines = [
            "线性回归结果：",
            f"斜率 slope = {regression.slope:.6g}",
            f"截距 intercept = {regression.intercept:.6g}",
            f"R² = {regression.r_squared:.6f}",
        ]
        if regression.warning:
            lines.append(regression.warning)
        lines.extend(["", "未知样品浓度："])
        if predictions:
            for row in predictions:
                lines.append(
                    f"{row['sample_id']}: absorbance={row['absorbance']:.6g}, "
                    f"concentration={row['predicted_concentration']:.6g}, status={row['status']}"
                )
                if row["warning"]:
                    lines.append(f"  {row['warning']}")
        else:
            lines.append("未输入未知样品。")
        self.result_summary = f"slope={regression.slope:.4g}, R2={regression.r_squared:.5f}"
        self.result_box.setPlainText("\n".join(lines))
        self._show_chart()

    def _show_chart(self) -> None:
        if not self.chart_path:
            return
        pixmap = QPixmap(str(self.chart_path))
        if pixmap.isNull():
            self.chart_label.setText("图表生成失败。")
            return
        scaled = pixmap.scaled(self.chart_label.width(), 300, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.chart_label.setPixmap(scaled)

    def _experiment_info(self) -> dict[str, object]:
        return {
            "experiment_name": self.experiment_name.text().strip() or "Untitled Experiment",
            "date": self.date.date().toString("yyyy-MM-dd"),
            "operator": self.operator.text().strip() or "Student",
            "experiment_type": self.experiment_type,
        }

    def save_record(self) -> None:
        if not self.result_data:
            self._show_error("请先完成标准曲线分析，再保存实验记录。")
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
                chart_path=str(self.chart_path) if self.chart_path else None,
            )
        )
        QMessageBox.information(self, "已保存", "实验记录已保存到历史。")

    def export_excel(self) -> None:
        if not self.result_data:
            self._show_error("请先完成标准曲线分析，再导出 Excel。")
            return
        default_name = timestamp_for_filename(self.experiment_name.text()) + "_standard_curve.xlsx"
        path, _ = QFileDialog.getSaveFileName(self, "导出 Excel", default_name, "Excel Workbook (*.xlsx)")
        if not path:
            return
        try:
            export_experiment_to_excel(
                path,
                self._experiment_info(),
                self.input_data,
                self.result_data,
                self.notes.toPlainText(),
                self.chart_path,
            )
        except Exception as exc:  # noqa: BLE001
            self._show_error(f"导出失败：{exc}")
            return
        QMessageBox.information(self, "导出完成", f"Excel 已导出到：\n{path}")

    def export_chart(self) -> None:
        if not self.chart_path:
            self._show_error("请先完成标准曲线分析，再导出图表。")
            return
        default_name = timestamp_for_filename(self.experiment_name.text()) + "_standard_curve.png"
        path, _ = QFileDialog.getSaveFileName(self, "导出图表 PNG", default_name, "PNG Image (*.png)")
        if not path:
            return
        try:
            copyfile(self.chart_path, path)
        except OSError as exc:
            self._show_error(f"导出失败：{exc}")
            return
        QMessageBox.information(self, "导出完成", f"图表已导出到：\n{path}")

    def _show_error(self, message: str) -> None:
        QMessageBox.warning(self, "输入需要检查", message)
