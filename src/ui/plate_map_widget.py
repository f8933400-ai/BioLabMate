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
from src.i18n import normalize_language, tr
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

    def __init__(self, database: DatabaseManager, language: str | None = None) -> None:
        super().__init__()
        self.database = database
        self.language = normalize_language(language)
        self.input_data: list[dict[str, object]] = []
        self.result_data: list[dict[str, object]] = []
        self.result_summary = ""
        self.calculate_buttons: list[QPushButton] = []
        self.clear_buttons: list[QPushButton] = []
        self.save_buttons: list[QPushButton] = []
        self.export_buttons: list[QPushButton] = []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 22, 26, 22)
        layout.setSpacing(12)

        title_row = QHBoxLayout()
        self.title = QLabel()
        self.title.setStyleSheet("font-size: 20px; font-weight: 700;")
        title_row.addWidget(self.title)
        title_row.addStretch(1)
        self.mode_label = QLabel()
        title_row.addWidget(self.mode_label)
        self.mode_combo = QComboBox()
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
        self.set_language(self.language)
        self._configure_result_headers()

    def _build_metadata_group(self) -> QGroupBox:
        self.metadata_group = QGroupBox()
        grid = QGridLayout(self.metadata_group)
        self.experiment_name = QLineEdit("Plate Map Practice")
        self.operator = QLineEdit("Student")
        self.date = QDateEdit(QDate.currentDate())
        self.date.setCalendarPopup(True)
        self.notes = QTextEdit()
        self.notes.setFixedHeight(58)
        self.experiment_name_label = QLabel()
        self.date_label = QLabel()
        self.operator_label = QLabel()
        self.notes_label = QLabel()
        grid.addWidget(self.experiment_name_label, 0, 0)
        grid.addWidget(self.experiment_name, 0, 1)
        grid.addWidget(self.date_label, 0, 2)
        grid.addWidget(self.date, 0, 3)
        grid.addWidget(self.operator_label, 1, 0)
        grid.addWidget(self.operator, 1, 1)
        grid.addWidget(self.notes_label, 1, 2)
        grid.addWidget(self.notes, 1, 3)
        return self.metadata_group

    def _build_plate_input_group(self) -> QGroupBox:
        self.plate_input_group = QGroupBox()
        form = QFormLayout(self.plate_input_group)
        self.sample_prefix = QLineEdit("S")
        self.sample_count = QLineEdit("12")
        self.replicates = QLineEdit("2")
        self.blank_count = QLineEdit("2")
        self.positive_control_count = QLineEdit("1")
        self.negative_control_count = QLineEdit("1")
        self.sample_prefix_label = QLabel()
        self.sample_count_label = QLabel()
        self.replicates_label = QLabel()
        self.blank_count_label = QLabel()
        self.positive_control_count_label = QLabel()
        self.negative_control_count_label = QLabel()
        form.addRow(self.sample_prefix_label, self.sample_prefix)
        form.addRow(self.sample_count_label, self.sample_count)
        form.addRow(self.replicates_label, self.replicates)
        form.addRow(self.blank_count_label, self.blank_count)
        form.addRow(self.positive_control_count_label, self.positive_control_count)
        form.addRow(self.negative_control_count_label, self.negative_control_count)
        form.addRow(self._build_action_buttons())
        return self.plate_input_group

    def _build_lane_input_group(self) -> QGroupBox:
        self.lane_input_group = QGroupBox()
        form = QFormLayout(self.lane_input_group)
        self.lane_count = QLineEdit("12")
        self.lane_sample_prefix = QLineEdit("S")
        self.lane_sample_count = QLineEdit("8")
        self.marker_lane_count = QLineEdit("1")
        self.lane_positive_control_count = QLineEdit("1")
        self.lane_negative_control_count = QLineEdit("1")
        self.expected_size_bp = QLineEdit("500")
        self.lane_notes = QLineEdit("Expected PCR product")
        self.lane_count_label = QLabel()
        self.lane_sample_prefix_label = QLabel()
        self.lane_sample_count_label = QLabel()
        self.marker_lane_count_label = QLabel()
        self.lane_positive_control_count_label = QLabel()
        self.lane_negative_control_count_label = QLabel()
        self.expected_size_bp_label = QLabel()
        self.lane_notes_label = QLabel()
        form.addRow(self.lane_count_label, self.lane_count)
        form.addRow(self.lane_sample_prefix_label, self.lane_sample_prefix)
        form.addRow(self.lane_sample_count_label, self.lane_sample_count)
        form.addRow(self.marker_lane_count_label, self.marker_lane_count)
        form.addRow(self.lane_positive_control_count_label, self.lane_positive_control_count)
        form.addRow(self.lane_negative_control_count_label, self.lane_negative_control_count)
        form.addRow(self.expected_size_bp_label, self.expected_size_bp)
        form.addRow(self.lane_notes_label, self.lane_notes)
        form.addRow(self._build_action_buttons())
        return self.lane_input_group

    def _build_action_buttons(self) -> QHBoxLayout:
        buttons = QHBoxLayout()
        calculate_button = QPushButton()
        calculate_button.clicked.connect(self.calculate)
        clear_button = QPushButton()
        clear_button.clicked.connect(self._clear_results)
        save_button = QPushButton()
        save_button.clicked.connect(self.save_record)
        export_button = QPushButton()
        export_button.clicked.connect(self.export_excel)
        self.calculate_buttons.append(calculate_button)
        self.clear_buttons.append(clear_button)
        self.save_buttons.append(save_button)
        self.export_buttons.append(export_button)
        buttons.addWidget(calculate_button)
        buttons.addWidget(clear_button)
        buttons.addWidget(save_button)
        buttons.addWidget(export_button)
        return buttons

    def _build_plate_group(self) -> QGroupBox:
        self.plate_group = QGroupBox()
        layout = QVBoxLayout(self.plate_group)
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
        return self.plate_group

    def _build_lane_group(self) -> QGroupBox:
        self.lane_group = QGroupBox()
        layout = QVBoxLayout(self.lane_group)
        self.lane_table = QTableWidget(0, 5)
        self.lane_table.setHorizontalHeaderLabels(["lane", "sample_id", "role", "expected_size_bp", "notes"])
        self.lane_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.lane_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.lane_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        layout.addWidget(self.lane_table)
        return self.lane_group

    def _build_result_group(self) -> QGroupBox:
        self.result_group = QGroupBox()
        layout = QVBoxLayout(self.result_group)
        self.result_table = QTableWidget(0, 4)
        self.result_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.result_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        layout.addWidget(self.result_table)
        self.result_box = QTextEdit()
        self.result_box.setReadOnly(True)
        self.result_box.setFixedHeight(70)
        layout.addWidget(self.result_box)
        return self.result_group

    def set_language(self, language: str) -> None:
        self.language = normalize_language(language)
        self.title.setText(tr("plate_lane.title", self.language))
        self.mode_label.setText(tr("plate_lane.mode", self.language))
        self._refresh_mode_combo()
        self.metadata_group.setTitle(tr("plate_lane.experiment_info", self.language))
        self.experiment_name_label.setText(tr("plate_lane.experiment_name", self.language))
        self.date_label.setText(tr("plate_lane.date", self.language))
        self.operator_label.setText(tr("plate_lane.operator", self.language))
        self.notes_label.setText(tr("plate_lane.notes", self.language))
        self.plate_input_group.setTitle(tr("plate_lane.plate_parameters", self.language))
        self.sample_prefix_label.setText(tr("plate_lane.sample_prefix", self.language))
        self.sample_count_label.setText(tr("plate_lane.sample_count", self.language))
        self.replicates_label.setText(tr("plate_lane.replicates", self.language))
        self.blank_count_label.setText(tr("plate_lane.blank_count", self.language))
        self.positive_control_count_label.setText(tr("plate_lane.positive_control_count", self.language))
        self.negative_control_count_label.setText(tr("plate_lane.negative_control_count", self.language))
        self.lane_input_group.setTitle(tr("plate_lane.lane_parameters", self.language))
        self.lane_count_label.setText(tr("plate_lane.lane_count", self.language))
        self.lane_sample_prefix_label.setText(tr("plate_lane.sample_prefix", self.language))
        self.lane_sample_count_label.setText(tr("plate_lane.sample_count", self.language))
        self.marker_lane_count_label.setText(tr("plate_lane.marker_lane_count", self.language))
        self.lane_positive_control_count_label.setText(tr("plate_lane.positive_control_count", self.language))
        self.lane_negative_control_count_label.setText(tr("plate_lane.negative_control_count", self.language))
        self.expected_size_bp_label.setText("expected_size_bp")
        self.lane_notes_label.setText(tr("plate_lane.lane_notes", self.language))
        self.plate_group.setTitle(tr("plate_lane.plate_preview", self.language))
        self.lane_group.setTitle(tr("plate_lane.lane_preview", self.language))
        self.result_group.setTitle(tr("plate_lane.results", self.language))
        for button in self.calculate_buttons:
            button.setText(tr("plate_lane.generate", self.language))
        for button in self.clear_buttons:
            button.setText(tr("plate_lane.clear_results", self.language))
        for button in self.save_buttons:
            button.setText(tr("plate_lane.save_history", self.language))
        for button in self.export_buttons:
            button.setText(tr("plate_lane.export_excel", self.language))
        self._configure_result_headers()
        if self.result_data:
            self._refresh_result_text()

    def _refresh_mode_combo(self) -> None:
        current_index = self.mode_combo.currentIndex()
        if current_index < 0:
            current_index = 0
        self.mode_combo.blockSignals(True)
        self.mode_combo.clear()
        self.mode_combo.addItem(tr("plate_lane.mode.plate", self.language), "plate")
        self.mode_combo.addItem(tr("plate_lane.mode.lane", self.language), "lane")
        self.mode_combo.setCurrentIndex(current_index)
        self.mode_combo.blockSignals(False)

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
            self._show_error(self._translate_error(str(exc)))
            return

        self.input_data = [payload]
        self.result_data = rows
        self._render_plate(rows)
        self._render_results(rows, ["well", "sample_id", "role", "replicate"])
        self._refresh_result_text()

    def _calculate_lane_map(self) -> None:
        payload = self._lane_input_payload()
        try:
            rows = create_lane_map(**payload)
        except LaneMapError as exc:
            self._show_error(self._translate_error(str(exc)))
            return

        self.input_data = [payload]
        self.result_data = rows
        self._render_lane(rows)
        self._render_results(rows, ["lane", "sample_id", "role", "expected_size_bp", "notes"])
        self._refresh_result_text()

    def _refresh_result_text(self) -> None:
        if not self.result_data:
            return
        if self._is_lane_mode():
            self.result_summary = tr("plate_lane.result.lane_summary", self.language).format(count=len(self.result_data))
            self._render_lane(self.result_data)
            self._render_results(self.result_data, ["lane", "sample_id", "role", "expected_size_bp", "notes"])
            self.result_box.setPlainText(
                tr("plate_lane.result.lane_text", self.language).format(count=len(self.result_data))
            )
        else:
            self.result_summary = tr("plate_lane.result.plate_summary", self.language).format(count=len(self.result_data))
            self._render_plate(self.result_data)
            self._render_results(self.result_data, ["well", "sample_id", "role", "replicate"])
            self.result_box.setPlainText(
                tr("plate_lane.result.plate_text", self.language).format(count=len(self.result_data))
            )

    def _translate_error(self, message: str) -> str:
        if message == "Sample prefix is required.":
            return tr("plate_lane.error.sample_prefix_required", self.language)

        field_keys = {
            "Lane count": "plate_lane.lane_count",
            "Sample count": "plate_lane.sample_count",
            "Replicates": "plate_lane.replicates",
            "Blank count": "plate_lane.blank_count",
            "Marker lane count": "plate_lane.marker_lane_count",
            "Positive control count": "plate_lane.positive_control_count",
            "Negative control count": "plate_lane.negative_control_count",
            "Expected size bp": "plate_lane.expected_size_bp",
        }
        for english_field, field_key in field_keys.items():
            field_name = tr(field_key, self.language)
            if message == f"{english_field} must be a positive integer.":
                return tr("plate_lane.error.positive_integer", self.language).format(field=field_name)
            if message == f"{english_field} must be a non-negative integer.":
                return tr("plate_lane.error.non_negative_integer", self.language).format(field=field_name)

        plate_prefix = "Plate map requires "
        plate_suffix = " wells, exceeding the 96-well capacity."
        if message.startswith(plate_prefix) and message.endswith(plate_suffix):
            count = message[len(plate_prefix) : -len(plate_suffix)]
            return tr("plate_lane.error.plate_capacity", self.language).format(count=count)

        lane_prefix = "Lane map requires "
        lane_middle = " lanes, exceeding the "
        lane_suffix = "-lane capacity."
        if message.startswith(lane_prefix) and lane_middle in message and message.endswith(lane_suffix):
            count_and_capacity = message[len(lane_prefix) : -len(lane_suffix)]
            count, capacity = count_and_capacity.split(lane_middle, maxsplit=1)
            return tr("plate_lane.error.lane_capacity", self.language).format(count=count, capacity=capacity)
        return message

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
            self._show_error(tr("plate_lane.error.generate_before_save", self.language))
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
        QMessageBox.information(
            self,
            tr("plate_lane.saved_title", self.language),
            tr("plate_lane.saved_message", self.language),
        )

    def export_excel(self) -> None:
        if not self.result_data:
            self._show_error(tr("plate_lane.error.generate_before_export", self.language))
            return
        suffix = "_lane_map.xlsx" if self._is_lane_mode() else "_plate_map.xlsx"
        default_name = timestamp_for_filename(self.experiment_name.text()) + suffix
        path, _ = QFileDialog.getSaveFileName(
            self,
            tr("plate_lane.export_dialog_title", self.language),
            default_name,
            "Excel Workbook (*.xlsx)",
        )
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
            self._show_error(tr("plate_lane.error.export_failed", self.language).format(error=exc))
            return
        QMessageBox.information(
            self,
            tr("plate_lane.export_done_title", self.language),
            tr("plate_lane.export_done_message", self.language).format(path=path),
        )

    def _show_error(self, message: str) -> None:
        QMessageBox.warning(self, tr("plate_lane.error_title", self.language), message)
