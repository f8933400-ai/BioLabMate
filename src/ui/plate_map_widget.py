"""96-well plate and gel lane map planning page."""

from __future__ import annotations

from PySide6.QtCore import QDate, Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QDateEdit,
    QFileDialog,
    QFormLayout,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from src.calculations.lane_map import LaneMapError, create_lane_map
from src.calculations.plate_map import COLUMNS, ROWS, PlateMapError, create_plate_map
from src.database import DatabaseManager, ExperimentRecord, to_json
from src.export_excel import export_experiment_to_excel
from src.utils import timestamp_for_filename


ROLE_COLORS = {
    "Blank": QColor("#eef2ff"),
    "Marker / Ladder": QColor("#fef3c7"),
    "Positive Control": QColor("#dcfce7"),
    "Negative Control": QColor("#fee2e2"),
    "Sample": QColor("#ecfeff"),
}


class PlateMapWidget(QWidget):
    experiment_type = "Plate / Lane Map"
    lane_experiment_type = "Gel Lane Map"

    def __init__(self, database: DatabaseManager) -> None:
        super().__init__()
        self.database = database
        self.input_data: list[dict[str, object]] = []
        self.result_data: list[dict[str, object]] = []
        self.result_summary = ""

        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 22, 26, 22)
        layout.setSpacing(12)

        title_row = QHBoxLayout()
        title = QLabel("Plate / Lane Map")
        title.setStyleSheet("font-size: 20px; font-weight: 700;")
        title_row.addWidget(title)
        title_row.addStretch(1)
        title_row.addWidget(QLabel("模式"))
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["96-well Plate Map", "Gel Lane Map"])
        self.mode_combo.currentIndexChanged.connect(self._change_mode)
        title_row.addWidget(self.mode_combo)
        layout.addLayout(title_row)

        layout.addWidget(self._build_metadata_group())

        self.input_stack = QStackedWidget()
        self.input_stack.addWidget(self._build_plate_input_group())
        self.input_stack.addWidget(self._build_lane_input_group())

        self.map_stack = QStackedWidget()
        self.map_stack.addWidget(self._build_plate_group())
        self.map_stack.addWidget(self._build_lane_group())

        top = QHBoxLayout()
        top.addWidget(self.input_stack)
        top.addWidget(self.map_stack, stretch=1)
        layout.addLayout(top, stretch=2)

        layout.addWidget(self._build_result_group(), stretch=1)
        self._configure_result_headers()

    def _build_metadata_group(self) -> QGroupBox:
        group = QGroupBox("实验信息")
        grid = QGridLayout(group)
        self.experiment_name = QLineEdit("Plate Map Practice")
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

    def _build_plate_input_group(self) -> QGroupBox:
        group = QGroupBox("96 孔板排版参数")
        form = QFormLayout(group)
        self.sample_prefix = QLineEdit("S")
        self.sample_count = QLineEdit("12")
        self.replicates = QLineEdit("2")
        self.blank_count = QLineEdit("2")
        self.positive_control_count = QLineEdit("1")
        self.negative_control_count = QLineEdit("1")
        form.addRow("样本前缀", self.sample_prefix)
        form.addRow("样本数量", self.sample_count)
        form.addRow("重复孔数", self.replicates)
        form.addRow("Blank 数量", self.blank_count)
        form.addRow("Positive Control 数量", self.positive_control_count)
        form.addRow("Negative Control 数量", self.negative_control_count)
        form.addRow(self._build_action_buttons())
        return group

    def _build_lane_input_group(self) -> QGroupBox:
        group = QGroupBox("Gel Lane Map 参数")
        form = QFormLayout(group)
        self.lane_count = QLineEdit("12")
        self.lane_sample_prefix = QLineEdit("S")
        self.lane_sample_count = QLineEdit("8")
        self.marker_lane_count = QLineEdit("1")
        self.lane_positive_control_count = QLineEdit("1")
        self.lane_negative_control_count = QLineEdit("1")
        self.expected_size_bp = QLineEdit("500")
        self.lane_notes = QLineEdit("Expected PCR product")
        form.addRow("Lane 数量", self.lane_count)
        form.addRow("样本前缀", self.lane_sample_prefix)
        form.addRow("样本数量", self.lane_sample_count)
        form.addRow("Marker / Ladder lane 数量", self.marker_lane_count)
        form.addRow("Positive Control 数量", self.lane_positive_control_count)
        form.addRow("Negative Control 数量", self.lane_negative_control_count)
        form.addRow("expected_size_bp", self.expected_size_bp)
        form.addRow("Lane notes", self.lane_notes)
        form.addRow(self._build_action_buttons())
        return group

    def _build_action_buttons(self) -> QHBoxLayout:
        buttons = QHBoxLayout()
        calculate_button = QPushButton("生成排版")
        calculate_button.clicked.connect(self.calculate)
        save_button = QPushButton("保存到历史")
        save_button.clicked.connect(self.save_record)
        export_button = QPushButton("导出 Excel")
        export_button.clicked.connect(self.export_excel)
        buttons.addWidget(calculate_button)
        buttons.addWidget(save_button)
        buttons.addWidget(export_button)
        return buttons

    def _build_plate_group(self) -> QGroupBox:
        group = QGroupBox("96 孔板")
        layout = QVBoxLayout(group)
        self.plate_table = QTableWidget(len(ROWS), len(COLUMNS))
        self.plate_table.setHorizontalHeaderLabels([str(column) for column in COLUMNS])
        self.plate_table.setVerticalHeaderLabels(list(ROWS))
        self.plate_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.plate_table.verticalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.plate_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.plate_table.setSelectionMode(QAbstractItemView.NoSelection)
        for row_index in range(len(ROWS)):
            for column_index in range(len(COLUMNS)):
                item = QTableWidgetItem("")
                item.setTextAlignment(Qt.AlignCenter)
                self.plate_table.setItem(row_index, column_index, item)
        layout.addWidget(self.plate_table)
        return group

    def _build_lane_group(self) -> QGroupBox:
        group = QGroupBox("Gel Lane Map")
        layout = QVBoxLayout(group)
        self.lane_table = QTableWidget(0, 5)
        self.lane_table.setHorizontalHeaderLabels(["lane", "sample_id", "role", "expected_size_bp", "notes"])
        self.lane_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.lane_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.lane_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        layout.addWidget(self.lane_table)
        return group

    def _build_result_group(self) -> QGroupBox:
        group = QGroupBox("排版结果")
        layout = QVBoxLayout(group)
        self.result_table = QTableWidget(0, 4)
        self.result_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.result_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        layout.addWidget(self.result_table)
        self.result_box = QTextEdit()
        self.result_box.setReadOnly(True)
        self.result_box.setFixedHeight(70)
        layout.addWidget(self.result_box)
        return group

    def _is_lane_mode(self) -> bool:
        return self.mode_combo.currentIndex() == 1

    def _current_experiment_type(self) -> str:
        return self.lane_experiment_type if self._is_lane_mode() else self.experiment_type

    def _change_mode(self, index: int) -> None:
        self.input_stack.setCurrentIndex(index)
        self.map_stack.setCurrentIndex(index)
        current_name = self.experiment_name.text().strip()
        if index == 1 and current_name == "Plate Map Practice":
            self.experiment_name.setText("Gel Lane Map Practice")
        elif index == 0 and current_name == "Gel Lane Map Practice":
            self.experiment_name.setText("Plate Map Practice")
        self._clear_results()
        self._configure_result_headers()

    def _configure_result_headers(self) -> None:
        if self._is_lane_mode():
            headers = ["lane", "sample_id", "role", "expected_size_bp", "notes"]
        else:
            headers = ["well", "sample_id", "role", "replicate"]
        self.result_table.setColumnCount(len(headers))
        self.result_table.setHorizontalHeaderLabels(headers)
        self.result_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

    def _experiment_info(self) -> dict[str, object]:
        return {
            "experiment_name": self.experiment_name.text().strip() or "Untitled Experiment",
            "date": self.date.date().toString("yyyy-MM-dd"),
            "operator": self.operator.text().strip() or "Student",
            "experiment_type": self._current_experiment_type(),
        }

    def _input_payload(self) -> dict[str, object]:
        return self._lane_input_payload() if self._is_lane_mode() else self._plate_input_payload()

    def _plate_input_payload(self) -> dict[str, object]:
        return {
            "sample_prefix": self.sample_prefix.text().strip(),
            "sample_count": self.sample_count.text().strip(),
            "replicates": self.replicates.text().strip(),
            "blank_count": self.blank_count.text().strip(),
            "positive_control_count": self.positive_control_count.text().strip(),
            "negative_control_count": self.negative_control_count.text().strip(),
        }

    def _lane_input_payload(self) -> dict[str, object]:
        return {
            "lane_count": self.lane_count.text().strip(),
            "sample_prefix": self.lane_sample_prefix.text().strip(),
            "sample_count": self.lane_sample_count.text().strip(),
            "marker_lane_count": self.marker_lane_count.text().strip(),
            "positive_control_count": self.lane_positive_control_count.text().strip(),
            "negative_control_count": self.lane_negative_control_count.text().strip(),
            "expected_size_bp": self.expected_size_bp.text().strip(),
            "notes": self.lane_notes.text().strip(),
        }

    def calculate(self) -> None:
        self._clear_results()
        if self._is_lane_mode():
            self._calculate_lane_map()
        else:
            self._calculate_plate_map()

    def _calculate_plate_map(self) -> None:
        payload = self._plate_input_payload()
        try:
            rows = create_plate_map(**payload)
        except PlateMapError as exc:
            self._show_error(str(exc))
            return

        self.input_data = [payload]
        self.result_data = rows
        self.result_summary = f"{len(rows)} wells planned"
        self._render_plate(rows)
        self._render_results(rows, ["well", "sample_id", "role", "replicate"])
        self.result_box.setPlainText(
            f"已生成 {len(rows)} 个孔位。填充顺序：Blank -> Positive Control -> Negative Control -> Sample。"
        )

    def _calculate_lane_map(self) -> None:
        payload = self._lane_input_payload()
        try:
            rows = create_lane_map(**payload)
        except LaneMapError as exc:
            self._show_error(str(exc))
            return

        self.input_data = [payload]
        self.result_data = rows
        self.result_summary = f"{len(rows)} lanes planned"
        self._render_lane(rows)
        self._render_results(rows, ["lane", "sample_id", "role", "expected_size_bp", "notes"])
        self.result_box.setPlainText(
            f"已生成 {len(rows)} 条 lane。填充顺序：Marker / Ladder -> Positive Control -> Negative Control -> Sample。"
        )

    def _clear_results(self) -> None:
        self.input_data = []
        self.result_data = []
        self.result_summary = ""
        for row_index in range(len(ROWS)):
            for column_index in range(len(COLUMNS)):
                item = self.plate_table.item(row_index, column_index)
                item.setText("")
                item.setBackground(QColor("#ffffff"))
        self.lane_table.setRowCount(0)
        self.result_table.setRowCount(0)
        self.result_box.clear()

    def _render_plate(self, rows: list[dict[str, int | str]]) -> None:
        for row_index in range(len(ROWS)):
            for column_index in range(len(COLUMNS)):
                item = self.plate_table.item(row_index, column_index)
                item.setText("")
                item.setBackground(QColor("#ffffff"))

        row_lookup = {row_name: index for index, row_name in enumerate(ROWS)}
        for entry in rows:
            well = str(entry["well"])
            row_index = row_lookup[well[0]]
            column_index = int(well[1:]) - 1
            item = self.plate_table.item(row_index, column_index)
            item.setText(f"{entry['sample_id']}\nR{entry['replicate']}")
            item.setBackground(ROLE_COLORS.get(str(entry["role"]), QColor("#ffffff")))

    def _render_lane(self, rows: list[dict[str, int | str]]) -> None:
        self._render_results(rows, ["lane", "sample_id", "role", "expected_size_bp", "notes"], self.lane_table)

    def _render_results(
        self,
        rows: list[dict[str, int | str]],
        keys: list[str],
        table: QTableWidget | None = None,
    ) -> None:
        target = table or self.result_table
        target.setColumnCount(len(keys))
        target.setHorizontalHeaderLabels(keys)
        target.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        target.setRowCount(len(rows))
        for row_index, row in enumerate(rows):
            role = str(row.get("role", ""))
            for column_index, key in enumerate(keys):
                item = QTableWidgetItem(str(row.get(key, "")))
                item.setTextAlignment(Qt.AlignCenter)
                item.setBackground(ROLE_COLORS.get(role, QColor("#ffffff")))
                target.setItem(row_index, column_index, item)

    def save_record(self) -> None:
        if not self.result_data:
            self._show_error("请先生成排版，再保存实验记录。")
            return
        info = self._experiment_info()
        self.database.add_experiment(
            ExperimentRecord(
                experiment_name=str(info["experiment_name"]),
                date=str(info["date"]),
                operator=str(info["operator"]),
                experiment_type=str(info["experiment_type"]),
                result_summary=self.result_summary,
                notes=self.notes.toPlainText(),
                input_data_json=to_json(self.input_data),
                result_data_json=to_json(self.result_data),
            )
        )
        QMessageBox.information(self, "已保存", "实验记录已保存到历史。")

    def export_excel(self) -> None:
        if not self.result_data:
            self._show_error("请先生成排版，再导出 Excel。")
            return
        suffix = "_lane_map.xlsx" if self._is_lane_mode() else "_plate_map.xlsx"
        default_name = timestamp_for_filename(self.experiment_name.text()) + suffix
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
            )
        except Exception as exc:  # noqa: BLE001
            self._show_error(f"导出失败：{exc}")
            return
        QMessageBox.information(self, "导出完成", f"Excel 已导出到：\n{path}")

    def _show_error(self, message: str) -> None:
        QMessageBox.warning(self, "输入需要检查", message)
