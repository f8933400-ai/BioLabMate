"""Colony Counter desktop page."""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path

import numpy as np
from PIL import Image
from PySide6.QtCore import QDate, Qt
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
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
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from src.calculations.colony_counter import (
    ARTIFACT_RETAKE_WARNING,
    ARTIFACT_REVIEW_WARNING,
    ColonyCounterError,
    DetectionResult,
    DetectionSettings,
    LOW_CANDIDATE_COUNT_WARNING,
    LOW_RESOLUTION_WARNING,
    ROI_OUT_OF_BOUNDS_ERROR,
    ROI_TOO_SMALL_ERROR,
    apply_manual_correction,
    calculate_cfu_ml,
    detect_colonies,
    load_image,
    mask_to_rgb,
)
from src.database import DatabaseManager, ExperimentRecord, to_json
from src.export_excel import export_colony_counter_to_excel
from src.i18n import normalize_language, tr
from src.utils import timestamp_for_filename


class ColonyCounterWidget(QWidget):
    experiment_type = "Colony Counter"
    ROI_OPTIONS = [
        ("full_image", "colony.roi_mode.full_image"),
        ("auto_plate_mask", "colony.roi_mode.auto_plate_mask"),
        ("manual_rectangle", "colony.roi_mode.manual_rectangle"),
    ]

    def __init__(self, database: DatabaseManager, language: str | None = None) -> None:
        super().__init__()
        self.database = database
        self.language = normalize_language(language)
        self.image_path: Path | None = None
        self.image_array: np.ndarray | None = None
        self.detection_result: DetectionResult | None = None
        self.manual_result: dict[str, object] = {}
        self.cfu_result: dict[str, object] = {}
        self.overlay_export_path: Path | None = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 22, 26, 22)
        layout.setSpacing(12)

        self.title = QLabel()
        self.title.setStyleSheet("font-size: 20px; font-weight: 700;")
        layout.addWidget(self.title)

        layout.addWidget(self._build_metadata_group())

        top = QVBoxLayout()
        top.addWidget(self._build_input_group())
        top.addWidget(self._build_preview_group())
        layout.addLayout(top, stretch=2)

        layout.addWidget(self._build_result_group(), stretch=1)
        self.set_language(self.language)

    def _build_metadata_group(self) -> QGroupBox:
        self.metadata_group = QGroupBox()
        grid = QGridLayout(self.metadata_group)
        self.experiment_name = QLineEdit("Colony Count Practice")
        self.sample_id = QLineEdit("Sample-1")
        self.operator = QLineEdit("Student")
        self.date = QDateEdit(QDate.currentDate())
        self.date.setCalendarPopup(True)
        self.medium = QLineEdit("LB agar")
        self.incubation_time = QLineEdit("24 h")
        self.notes = QTextEdit()
        self.notes.setFixedHeight(58)
        self.experiment_name_label = QLabel()
        self.date_label = QLabel()
        self.sample_id_label = QLabel()
        self.operator_label = QLabel()
        self.medium_label = QLabel()
        self.incubation_time_label = QLabel()
        self.notes_label = QLabel()
        grid.addWidget(self.experiment_name_label, 0, 0)
        grid.addWidget(self.experiment_name, 0, 1)
        grid.addWidget(self.date_label, 0, 2)
        grid.addWidget(self.date, 0, 3)
        grid.addWidget(self.sample_id_label, 1, 0)
        grid.addWidget(self.sample_id, 1, 1)
        grid.addWidget(self.operator_label, 1, 2)
        grid.addWidget(self.operator, 1, 3)
        grid.addWidget(self.medium_label, 2, 0)
        grid.addWidget(self.medium, 2, 1)
        grid.addWidget(self.incubation_time_label, 2, 2)
        grid.addWidget(self.incubation_time, 2, 3)
        grid.addWidget(self.notes_label, 3, 0)
        grid.addWidget(self.notes, 3, 1, 1, 3)
        return self.metadata_group

    def _build_input_group(self) -> QGroupBox:
        self.input_group = QGroupBox()
        layout = QVBoxLayout(self.input_group)
        self.input_tabs = QTabWidget()
        self.input_tabs.addTab(self._build_quick_count_tab(), "")
        self.input_tabs.addTab(self._build_advanced_settings_tab(), "")
        layout.addWidget(self.input_tabs)
        return self.input_group

    def _build_quick_count_tab(self) -> QWidget:
        tab = QWidget()
        form = QFormLayout(tab)
        self.choose_button = QPushButton()
        self.choose_button.clicked.connect(self.choose_image)
        form.addRow(self.choose_button)

        self.quick_status = QLabel()
        self.quick_status.setWordWrap(True)
        self.quick_status.setMinimumHeight(52)
        self.quick_status.setStyleSheet(
            "font-weight: 600; color: #0f766e; background: #eef8f5; border-radius: 5px; padding: 6px;"
        )
        form.addRow(self.quick_status)
        self.quick_review_hint = QLabel()
        self.quick_review_hint.setWordWrap(True)
        self.quick_review_hint.setStyleSheet("color: #475569; padding: 2px;")
        form.addRow(self.quick_review_hint)

        self.selected_count_source = QComboBox()
        self.selected_count_source.addItems(["corrected_count", "auto_count"])
        self.dilution_factor = QLineEdit("1000")
        self.plated_volume_ml = QLineEdit("0.1")
        self.count_source_label = QLabel()
        self.dilution_factor_label = QLabel()
        self.plated_volume_label = QLabel()
        form.addRow(self.count_source_label, self.selected_count_source)
        form.addRow(self.dilution_factor_label, self.dilution_factor)
        form.addRow(self.plated_volume_label, self.plated_volume_ml)

        buttons = QHBoxLayout()
        self.detect_button = QPushButton()
        self.detect_button.clicked.connect(self.detect)
        self.cfu_button = QPushButton()
        self.cfu_button.clicked.connect(self.calculate_counts)
        self.save_button = QPushButton()
        self.save_button.clicked.connect(self.save_record)
        self.export_button = QPushButton()
        self.export_button.clicked.connect(self.export_excel)
        self.export_overlay_button = QPushButton()
        self.export_overlay_button.clicked.connect(self.export_overlay_png)
        buttons.addWidget(self.detect_button)
        buttons.addWidget(self.cfu_button)
        buttons.addWidget(self.save_button)
        buttons.addWidget(self.export_button)
        buttons.addWidget(self.export_overlay_button)
        form.addRow(buttons)
        return tab

    def _build_advanced_settings_tab(self) -> QWidget:
        tab = QWidget()
        form = QFormLayout(tab)

        self.threshold_method = QComboBox()
        self.threshold_method.addItems(["auto", "otsu", "adaptive", "manual"])
        self.polarity = QComboBox()
        self.polarity.addItems(["auto", "dark_on_light", "light_on_dark"])
        self.blur_method = QComboBox()
        self.blur_method.addItems(["median", "gaussian", "none"])
        self.manual_threshold = QLineEdit("128")
        self.min_area = QLineEdit("8")
        self.max_area = QLineEdit("5000")
        self.min_circularity = QLineEdit("0.25")
        self.use_watershed = QCheckBox()
        form.addRow("Threshold", self.threshold_method)
        form.addRow("Polarity", self.polarity)
        form.addRow("Blur", self.blur_method)
        form.addRow("Manual threshold", self.manual_threshold)
        form.addRow("min_area", self.min_area)
        form.addRow("max_area", self.max_area)
        form.addRow("min_circularity", self.min_circularity)
        form.addRow(self.use_watershed)

        self.roi_mode = QComboBox()
        self.roi_mode_label = QLabel()
        self.roi_x = QLineEdit("0")
        self.roi_y = QLineEdit("0")
        self.roi_width = QLineEdit("0")
        self.roi_height = QLineEdit("0")
        self.roi_x_label = QLabel()
        self.roi_y_label = QLabel()
        self.roi_width_label = QLabel()
        self.roi_height_label = QLabel()
        self._set_roi_mode_options("auto_plate_mask")
        form.addRow(self.roi_mode_label, self.roi_mode)
        form.addRow(self.roi_x_label, self.roi_x)
        form.addRow(self.roi_y_label, self.roi_y)
        form.addRow(self.roi_width_label, self.roi_width)
        form.addRow(self.roi_height_label, self.roi_height)

        self.removed_ids = QLineEdit("")
        self.manual_added_count = QLineEdit("0")
        self.removed_ids_label = QLabel()
        self.manual_added_count_label = QLabel()
        form.addRow(self.removed_ids_label, self.removed_ids)
        form.addRow(self.manual_added_count_label, self.manual_added_count)

        buttons = QHBoxLayout()
        self.advanced_detect_button = QPushButton()
        self.advanced_detect_button.clicked.connect(self.detect)
        self.apply_manual_button = QPushButton()
        self.apply_manual_button.clicked.connect(self.calculate_counts)
        buttons.addWidget(self.advanced_detect_button)
        buttons.addWidget(self.apply_manual_button)
        form.addRow(buttons)
        return tab

    def _build_preview_group(self) -> QGroupBox:
        self.preview_group = QGroupBox()
        layout = QGridLayout(self.preview_group)
        self.original_preview = self._preview_label("")
        self.mask_preview = self._preview_label("Mask")
        self.overlay_preview = self._preview_label("Overlay")
        self.original_preview_label = QLabel()
        self.mask_preview_label = QLabel()
        self.overlay_preview_label = QLabel()
        layout.addWidget(self.original_preview_label, 0, 0)
        layout.addWidget(self.mask_preview_label, 0, 1)
        layout.addWidget(self.overlay_preview_label, 0, 2)
        layout.addWidget(self.original_preview, 1, 0)
        layout.addWidget(self.mask_preview, 1, 1)
        layout.addWidget(self.overlay_preview, 1, 2)
        return self.preview_group

    def _preview_label(self, text: str) -> QLabel:
        label = QLabel(text)
        label.setAlignment(Qt.AlignCenter)
        label.setMinimumSize(210, 180)
        label.setStyleSheet("background: #ffffff; border: 1px solid #cfd9d6; border-radius: 5px;")
        return label

    def _build_result_group(self) -> QGroupBox:
        self.result_group = QGroupBox()
        layout = QVBoxLayout(self.result_group)
        self.result_table = QTableWidget(0, 6)
        self.result_table.setHorizontalHeaderLabels(
            ["colony_id", "centroid_x", "centroid_y", "area", "diameter", "circularity"]
        )
        self.result_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.result_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        layout.addWidget(self.result_table)
        self.result_box = QTextEdit()
        self.result_box.setReadOnly(True)
        self.result_box.setFixedHeight(86)
        layout.addWidget(self.result_box)
        return self.result_group

    def set_language(self, language: str) -> None:
        self.language = normalize_language(language)
        self.title.setText(tr("colony.title", self.language))
        self.metadata_group.setTitle(tr("colony.experiment_info", self.language))
        self.experiment_name_label.setText(tr("colony.experiment_name", self.language))
        self.date_label.setText(tr("colony.date", self.language))
        self.sample_id_label.setText(tr("colony.sample_id", self.language))
        self.operator_label.setText(tr("colony.operator", self.language))
        self.medium_label.setText(tr("colony.medium", self.language))
        self.incubation_time_label.setText(tr("colony.incubation_time", self.language))
        self.notes_label.setText(tr("colony.notes", self.language))
        self.input_group.setTitle(tr("colony.count_controls", self.language))
        self.input_tabs.setTabText(0, tr("colony.quick_tab", self.language))
        self.input_tabs.setTabText(1, tr("colony.advanced_tab", self.language))
        self.choose_button.setText(tr("colony.import_and_count", self.language))
        self.quick_review_hint.setText(tr("colony.quick_review_hint", self.language))
        self.count_source_label.setText(tr("colony.count_source", self.language))
        self.dilution_factor_label.setText(tr("colony.dilution_factor", self.language))
        self.plated_volume_label.setText(tr("colony.plated_volume", self.language))
        self.detect_button.setText(tr("colony.recount", self.language))
        self.cfu_button.setText(tr("colony.refresh_cfu", self.language))
        self.save_button.setText(tr("colony.save_history", self.language))
        self.export_button.setText(tr("colony.export_excel", self.language))
        self.export_overlay_button.setText(tr("colony.export_overlay", self.language))
        self.use_watershed.setText(tr("colony.use_watershed", self.language))
        self.roi_mode_label.setText(tr("colony.roi_mode", self.language))
        self.roi_x_label.setText(tr("colony.roi_x", self.language))
        self.roi_y_label.setText(tr("colony.roi_y", self.language))
        self.roi_width_label.setText(tr("colony.roi_width", self.language))
        self.roi_height_label.setText(tr("colony.roi_height", self.language))
        self._set_roi_mode_options(str(self.roi_mode.currentData() or "auto_plate_mask"))
        self.removed_ids_label.setText(tr("colony.removed_ids", self.language))
        self.manual_added_count_label.setText(tr("colony.manual_added", self.language))
        self.advanced_detect_button.setText(tr("colony.advanced_recount", self.language))
        self.apply_manual_button.setText(tr("colony.apply_manual", self.language))
        self.preview_group.setTitle(tr("colony.preview", self.language))
        self.original_preview_label.setText(tr("colony.original", self.language))
        self.mask_preview_label.setText(tr("colony.mask_preview", self.language))
        self.overlay_preview_label.setText(tr("colony.overlay_preview", self.language))
        if self.original_preview.pixmap() is None:
            self.original_preview.setText(tr("colony.original", self.language))
        self.result_group.setTitle(tr("colony.results", self.language))
        self._update_summary()

    def set_image_array(self, image: np.ndarray, image_name: str = "synthetic.png") -> None:
        self.image_path = Path(image_name)
        self.image_array = image
        self.overlay_export_path = None
        self._render_image(self.original_preview, image)
        self.mask_preview.setText("Mask")
        self.overlay_preview.setText("Overlay")

    def choose_image(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, tr("colony.choose_image_title", self.language), "", "Images (*.png *.jpg *.jpeg)"
        )
        if not path:
            return
        try:
            image = load_image(path)
        except ColonyCounterError as exc:
            self._show_error(self._localized_error(str(exc)))
            return
        self.set_image_array(image, path)
        self.detect()

    def _settings(self) -> DetectionSettings:
        try:
            return DetectionSettings(
                threshold_method=self.threshold_method.currentText(),
                polarity=self.polarity.currentText(),
                blur_method=self.blur_method.currentText(),
                manual_threshold=int(self.manual_threshold.text().strip()),
                min_area=float(self.min_area.text().strip()),
                max_area=float(self.max_area.text().strip()),
                min_circularity=float(self.min_circularity.text().strip()),
                use_watershed=self.use_watershed.isChecked(),
                roi_mode=str(self.roi_mode.currentData() or "auto_plate_mask"),
                roi_x=int(self.roi_x.text().strip() or "0"),
                roi_y=int(self.roi_y.text().strip() or "0"),
                roi_width=int(self.roi_width.text().strip() or "0"),
                roi_height=int(self.roi_height.text().strip() or "0"),
            )
        except ValueError as exc:
            raise ColonyCounterError(tr("colony.error.invalid_settings", self.language)) from exc

    def detect(self) -> None:
        if self.image_array is None:
            self._show_error(tr("colony.error.choose_image_first", self.language))
            return
        try:
            self.detection_result = detect_colonies(self.image_array, self._settings())
        except ColonyCounterError as exc:
            self._show_error(self._localized_error(str(exc)))
            return
        self.manual_result = {}
        self.cfu_result = {}
        self.overlay_export_path = None
        self._render_detection()
        self.calculate_counts(show_errors=False)

    def calculate_counts(self, show_errors: bool = True) -> None:
        if self.detection_result is None:
            if show_errors:
                self._show_error(tr("colony.error.detect_before_count", self.language))
            return
        try:
            self.manual_result = apply_manual_correction(
                self.detection_result.auto_count,
                self.removed_ids.text(),
                self.manual_added_count.text().strip() or "0",
            )
            selected_key = self.selected_count_source.currentText()
            selected_count = int(self.manual_result[selected_key])
            cfu = calculate_cfu_ml(selected_count, self.dilution_factor.text(), self.plated_volume_ml.text())
        except ColonyCounterError as exc:
            if show_errors:
                self._show_error(str(exc))
            return

        self.cfu_result = {
            **cfu,
            "selected_count_source": self.selected_count_source.currentText(),
            "auto_count": int(self.manual_result["auto_count"]),
            "corrected_count": int(self.manual_result["corrected_count"]),
            "manual_removed_count": int(self.manual_result["manual_removed_count"]),
            "manual_added_count": int(self.manual_result["manual_added_count"]),
            "removed_colony_ids": self.manual_result["removed_colony_ids"],
            "glare_area_percent": self.detection_result.glare_area_percent,
            "artifact_area_percent": self.detection_result.artifact_area_percent,
            "image_quality_flag": self.detection_result.image_quality_flag,
            "review_statement": "Assisted count only; final count requires human review.",
        }
        self._update_summary()

    def _render_detection(self) -> None:
        assert self.detection_result is not None
        self._render_image(self.mask_preview, mask_to_rgb(self.detection_result.mask))
        self._render_image(self.overlay_preview, self.detection_result.overlay)
        self.result_table.setRowCount(len(self.detection_result.colonies))
        for row_index, colony in enumerate(self.detection_result.colonies):
            values = [
                colony["colony_id"],
                colony["centroid_x"],
                colony["centroid_y"],
                colony["area"],
                colony["equivalent_diameter"],
                colony["circularity"],
            ]
            for column_index, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignCenter)
                self.result_table.setItem(row_index, column_index, item)
        self._update_summary()

    def _update_summary(self) -> None:
        if self.detection_result is None:
            self.result_box.clear()
            if hasattr(self, "quick_status"):
                self.quick_status.setText(tr("colony.quick_status.waiting", self.language))
            return
        lines = [
            f"auto_count: {self.detection_result.auto_count}",
            f"artifact_area_percent: {self.detection_result.artifact_area_percent}%",
            f"image_quality_flag: {self.detection_result.image_quality_flag}",
        ]
        if self.cfu_result:
            warnings = self.cfu_result.get("warnings") or []
            if isinstance(warnings, list):
                warning_text = "; ".join(str(item) for item in warnings) or "None"
            else:
                warning_text = str(warnings)
            lines.extend(
                [
                    f"corrected_count: {self.cfu_result['corrected_count']}",
                    f"selected_count: {self.cfu_result['selected_count']}",
                    f"CFU/mL: {float(self.cfu_result['cfu_ml']):.3g}",
                    f"warnings: {warning_text}",
                ]
            )
        if self.detection_result.warnings:
            lines.append(
                tr("colony.image_warnings", self.language)
                + ": "
                + "; ".join(self._localized_warning(item) for item in self.detection_result.warnings)
            )
        self.result_box.setPlainText("\n".join(lines))
        if hasattr(self, "quick_status"):
            if self.cfu_result:
                self.quick_status.setText(
                    self._quick_status_with_warnings(
                        tr("colony.quick_status.done", self.language)
                        + (
                        f"auto_count={self.cfu_result['auto_count']} | "
                        f"corrected_count={self.cfu_result['corrected_count']} | "
                        f"CFU/mL={float(self.cfu_result['cfu_ml']):.3g} | "
                        f"image_quality_flag={self.detection_result.image_quality_flag}"
                        )
                    )
                )
            else:
                self.quick_status.setText(
                    self._quick_status_with_warnings(
                        tr(
                            "colony.quick_status.detected",
                            self.language,
                        ).format(
                            auto_count=self.detection_result.auto_count,
                            quality=self.detection_result.image_quality_flag,
                        )
                    )
                )

    def _quick_status_with_warnings(self, message: str) -> str:
        if not self.detection_result or not self.detection_result.warnings:
            return message
        warning_text = "; ".join(self._localized_warning(item) for item in self.detection_result.warnings)
        return f"{message}\n{tr('colony.quick_warning_prefix', self.language)} {warning_text}"

    def _localized_warning(self, warning: str) -> str:
        warning_keys = {
            ARTIFACT_RETAKE_WARNING: "colony.warning.artifact_retake",
            ARTIFACT_REVIEW_WARNING: "colony.warning.artifact_review",
            LOW_RESOLUTION_WARNING: "colony.warning.low_resolution",
            LOW_CANDIDATE_COUNT_WARNING: "colony.warning.low_candidate_count",
        }
        key = warning_keys.get(warning)
        return tr(key, self.language) if key else warning

    def _localized_error(self, message: str) -> str:
        error_keys = {
            ROI_OUT_OF_BOUNDS_ERROR: "colony.error.roi_out_of_bounds",
            ROI_TOO_SMALL_ERROR: "colony.error.roi_too_small",
        }
        key = error_keys.get(message)
        return tr(key, self.language) if key else message

    def _set_roi_mode_options(self, current_mode: str) -> None:
        self.roi_mode.blockSignals(True)
        self.roi_mode.clear()
        for value, label_key in self.ROI_OPTIONS:
            self.roi_mode.addItem(tr(label_key, self.language), value)
        index = self.roi_mode.findData(current_mode)
        self.roi_mode.setCurrentIndex(index if index >= 0 else self.roi_mode.findData("auto_plate_mask"))
        self.roi_mode.blockSignals(False)

    def _experiment_info(self) -> dict[str, object]:
        return {
            "experiment_name": self.experiment_name.text().strip() or "Untitled Experiment",
            "date": self.date.date().toString("yyyy-MM-dd"),
            "operator": self.operator.text().strip() or "Student",
            "experiment_type": self.experiment_type,
            "sample_id": self.sample_id.text().strip(),
            "medium": self.medium.text().strip(),
            "incubation_time": self.incubation_time.text().strip(),
        }

    def _detection_settings_payload(self) -> dict[str, object]:
        settings = asdict(self.detection_result.settings) if self.detection_result else asdict(self._settings())
        return {
            **settings,
            "image_path": str(self.image_path or ""),
            "sample_id": self.sample_id.text().strip(),
            "dilution_factor": self.dilution_factor.text().strip(),
            "plated_volume_ml": self.plated_volume_ml.text().strip(),
            "overlay_export_path": str(self.overlay_export_path or ""),
        }

    def _cfu_export_payload(self) -> dict[str, object]:
        payload = dict(self.cfu_result)
        warnings = payload.get("warnings", [])
        if isinstance(warnings, list):
            payload["warnings"] = "; ".join(str(item) for item in warnings)
        removed = payload.get("removed_colony_ids", [])
        if isinstance(removed, list):
            payload["removed_colony_ids"] = ",".join(str(item) for item in removed)
        return payload

    def save_record(self) -> None:
        if self.detection_result is None:
            self._show_error(tr("colony.error.detect_before_save", self.language))
            return
        if not self.cfu_result:
            self.calculate_counts()
        if not self.cfu_result:
            return
        self.database.add_experiment(
            ExperimentRecord(
                experiment_name=str(self._experiment_info()["experiment_name"]),
                date=str(self._experiment_info()["date"]),
                operator=str(self._experiment_info()["operator"]),
                experiment_type=self.experiment_type,
                result_summary=f"auto={self.cfu_result['auto_count']}, corrected={self.cfu_result['corrected_count']}",
                notes=self.notes.toPlainText(),
                input_data_json=to_json([self._detection_settings_payload()]),
                result_data_json=to_json(
                    [
                        {
                            "cfu_result": self._cfu_export_payload(),
                            "colony_table": self.detection_result.colonies,
                        }
                    ]
                ),
                attachment_path=str(self.image_path or ""),
            )
        )
        QMessageBox.information(
            self,
            tr("colony.saved_title", self.language),
            tr("colony.saved_message", self.language),
        )

    def export_excel(self) -> None:
        if self.detection_result is None:
            self._show_error(tr("colony.error.detect_before_export", self.language))
            return
        if not self.cfu_result:
            self.calculate_counts()
        if not self.cfu_result:
            return
        default_name = timestamp_for_filename(self.experiment_name.text()) + "_colony_counter.xlsx"
        path, _ = QFileDialog.getSaveFileName(
            self,
            tr("colony.export_dialog_title", self.language),
            default_name,
            "Excel Workbook (*.xlsx)",
        )
        if not path:
            return
        try:
            export_colony_counter_to_excel(
                path,
                self._experiment_info(),
                self._detection_settings_payload(),
                self.detection_result.colonies,
                self._cfu_export_payload(),
                self.notes.toPlainText(),
            )
        except Exception as exc:  # noqa: BLE001
            self._show_error(tr("colony.export_failed", self.language).format(error=exc))
            return
        QMessageBox.information(
            self,
            tr("colony.export_done_title", self.language),
            tr("colony.export_done_message", self.language).format(path=path),
        )

    def export_overlay_png(self) -> None:
        if self.detection_result is None:
            self._show_error(tr("colony.error.detect_before_overlay", self.language))
            return
        default_name = self._default_overlay_filename()
        path, _ = QFileDialog.getSaveFileName(
            self,
            tr("colony.overlay_dialog_title", self.language),
            default_name,
            "PNG Image (*.png)",
        )
        if not path:
            return
        output_path = Path(path)
        if output_path.suffix.lower() != ".png":
            output_path = output_path.with_suffix(".png")
        try:
            overlay = np.asarray(self.detection_result.overlay, dtype=np.uint8)
            Image.fromarray(overlay).save(output_path)
        except Exception as exc:  # noqa: BLE001
            self._show_error(tr("colony.overlay_failed", self.language).format(error=exc))
            return
        self.overlay_export_path = output_path
        QMessageBox.information(
            self,
            tr("colony.overlay_done_title", self.language),
            tr("colony.overlay_done_message", self.language).format(path=output_path),
        )

    def _default_overlay_filename(self) -> str:
        name_parts = [self.experiment_name.text().strip(), self.sample_id.text().strip()]
        base_name = "_".join(part for part in name_parts if part) or "colony"
        return f"{timestamp_for_filename(base_name)}_colony_overlay.png"

    def _render_image(self, label: QLabel, image: np.ndarray) -> None:
        array = np.asarray(image)
        if array.ndim == 2:
            array = np.stack([array, array, array], axis=-1)
        array = np.ascontiguousarray(array.astype(np.uint8))
        height, width, _channels = array.shape
        qimage = QImage(array.data, width, height, width * 3, QImage.Format_RGB888).copy()
        pixmap = QPixmap.fromImage(qimage).scaled(
            label.width() or 210,
            label.height() or 180,
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation,
        )
        label.setPixmap(pixmap)

    def _show_error(self, message: str) -> None:
        QMessageBox.warning(self, tr("colony.error_title", self.language), message)
