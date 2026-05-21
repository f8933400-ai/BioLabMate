"""Colony Counter desktop page."""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path

import numpy as np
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
    ColonyCounterError,
    DetectionResult,
    DetectionSettings,
    apply_manual_correction,
    calculate_cfu_ml,
    detect_colonies,
    load_image,
    mask_to_rgb,
)
from src.database import DatabaseManager, ExperimentRecord, to_json
from src.export_excel import export_colony_counter_to_excel
from src.utils import timestamp_for_filename


class ColonyCounterWidget(QWidget):
    experiment_type = "Colony Counter"

    def __init__(self, database: DatabaseManager) -> None:
        super().__init__()
        self.database = database
        self.image_path: Path | None = None
        self.image_array: np.ndarray | None = None
        self.detection_result: DetectionResult | None = None
        self.manual_result: dict[str, object] = {}
        self.cfu_result: dict[str, object] = {}

        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 22, 26, 22)
        layout.setSpacing(12)

        title = QLabel("Colony Counter")
        title.setStyleSheet("font-size: 20px; font-weight: 700;")
        layout.addWidget(title)

        layout.addWidget(self._build_metadata_group())

        top = QVBoxLayout()
        top.addWidget(self._build_input_group())
        top.addWidget(self._build_preview_group())
        layout.addLayout(top, stretch=2)

        layout.addWidget(self._build_result_group(), stretch=1)

    def _build_metadata_group(self) -> QGroupBox:
        group = QGroupBox("实验信息")
        grid = QGridLayout(group)
        self.experiment_name = QLineEdit("Colony Count Practice")
        self.sample_id = QLineEdit("Sample-1")
        self.operator = QLineEdit("Student")
        self.date = QDateEdit(QDate.currentDate())
        self.date.setCalendarPopup(True)
        self.medium = QLineEdit("LB agar")
        self.incubation_time = QLineEdit("24 h")
        self.notes = QTextEdit()
        self.notes.setFixedHeight(58)
        grid.addWidget(QLabel("实验名称"), 0, 0)
        grid.addWidget(self.experiment_name, 0, 1)
        grid.addWidget(QLabel("日期"), 0, 2)
        grid.addWidget(self.date, 0, 3)
        grid.addWidget(QLabel("样本编号"), 1, 0)
        grid.addWidget(self.sample_id, 1, 1)
        grid.addWidget(QLabel("操作者"), 1, 2)
        grid.addWidget(self.operator, 1, 3)
        grid.addWidget(QLabel("培养基"), 2, 0)
        grid.addWidget(self.medium, 2, 1)
        grid.addWidget(QLabel("培养时间"), 2, 2)
        grid.addWidget(self.incubation_time, 2, 3)
        grid.addWidget(QLabel("备注"), 3, 0)
        grid.addWidget(self.notes, 3, 1, 1, 3)
        return group

    def _build_input_group(self) -> QGroupBox:
        group = QGroupBox("计数控制")
        layout = QVBoxLayout(group)
        self.input_tabs = QTabWidget()
        self.input_tabs.addTab(self._build_quick_count_tab(), "快速计数")
        self.input_tabs.addTab(self._build_advanced_settings_tab(), "高级设置")
        layout.addWidget(self.input_tabs)
        return group

    def _build_quick_count_tab(self) -> QWidget:
        tab = QWidget()
        form = QFormLayout(tab)
        choose_button = QPushButton("导入图片并计数")
        choose_button.clicked.connect(self.choose_image)
        form.addRow(choose_button)

        self.quick_status = QLabel("等待导入：选择图片后会自动计数并计算 CFU/mL")
        self.quick_status.setWordWrap(True)
        self.quick_status.setMinimumHeight(52)
        self.quick_status.setStyleSheet(
            "font-weight: 600; color: #0f766e; background: #eef8f5; border-radius: 5px; padding: 6px;"
        )
        form.addRow(self.quick_status)

        self.selected_count_source = QComboBox()
        self.selected_count_source.addItems(["corrected_count", "auto_count"])
        self.dilution_factor = QLineEdit("1000")
        self.plated_volume_ml = QLineEdit("0.1")
        form.addRow("CFU 使用计数", self.selected_count_source)
        form.addRow("稀释倍数", self.dilution_factor)
        form.addRow("涂布体积 mL", self.plated_volume_ml)

        buttons = QHBoxLayout()
        detect_button = QPushButton("重新计数")
        detect_button.clicked.connect(self.detect)
        cfu_button = QPushButton("刷新 CFU")
        cfu_button.clicked.connect(self.calculate_counts)
        save_button = QPushButton("保存历史")
        save_button.clicked.connect(self.save_record)
        export_button = QPushButton("导出 Excel")
        export_button.clicked.connect(self.export_excel)
        buttons.addWidget(detect_button)
        buttons.addWidget(cfu_button)
        buttons.addWidget(save_button)
        buttons.addWidget(export_button)
        form.addRow(buttons)
        return tab

    def _build_advanced_settings_tab(self) -> QWidget:
        tab = QWidget()
        form = QFormLayout(tab)

        self.threshold_method = QComboBox()
        self.threshold_method.addItems(["otsu", "adaptive", "manual"])
        self.polarity = QComboBox()
        self.polarity.addItems(["dark_on_light", "light_on_dark"])
        self.blur_method = QComboBox()
        self.blur_method.addItems(["median", "gaussian", "none"])
        self.manual_threshold = QLineEdit("128")
        self.min_area = QLineEdit("20")
        self.max_area = QLineEdit("5000")
        self.min_circularity = QLineEdit("0.35")
        self.use_watershed = QCheckBox("启用 watershed 分割")
        form.addRow("Threshold", self.threshold_method)
        form.addRow("Polarity", self.polarity)
        form.addRow("Blur", self.blur_method)
        form.addRow("Manual threshold", self.manual_threshold)
        form.addRow("min_area", self.min_area)
        form.addRow("max_area", self.max_area)
        form.addRow("min_circularity", self.min_circularity)
        form.addRow(self.use_watershed)

        self.removed_ids = QLineEdit("")
        self.manual_added_count = QLineEdit("0")
        form.addRow("删除 colony_id", self.removed_ids)
        form.addRow("人工新增数量", self.manual_added_count)

        buttons = QHBoxLayout()
        detect_button = QPushButton("用高级参数重新计数")
        detect_button.clicked.connect(self.detect)
        cfu_button = QPushButton("应用人工校正")
        cfu_button.clicked.connect(self.calculate_counts)
        buttons.addWidget(detect_button)
        buttons.addWidget(cfu_button)
        form.addRow(buttons)
        return tab

    def _build_preview_group(self) -> QGroupBox:
        group = QGroupBox("图像预览")
        layout = QGridLayout(group)
        self.original_preview = self._preview_label("原图")
        self.mask_preview = self._preview_label("Mask")
        self.overlay_preview = self._preview_label("Overlay")
        layout.addWidget(QLabel("原图"), 0, 0)
        layout.addWidget(QLabel("mask 预览"), 0, 1)
        layout.addWidget(QLabel("overlay 标注图"), 0, 2)
        layout.addWidget(self.original_preview, 1, 0)
        layout.addWidget(self.mask_preview, 1, 1)
        layout.addWidget(self.overlay_preview, 1, 2)
        return group

    def _preview_label(self, text: str) -> QLabel:
        label = QLabel(text)
        label.setAlignment(Qt.AlignCenter)
        label.setMinimumSize(210, 180)
        label.setStyleSheet("background: #ffffff; border: 1px solid #cfd9d6; border-radius: 5px;")
        return label

    def _build_result_group(self) -> QGroupBox:
        group = QGroupBox("检测结果")
        layout = QVBoxLayout(group)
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
        return group

    def set_image_array(self, image: np.ndarray, image_name: str = "synthetic.png") -> None:
        self.image_path = Path(image_name)
        self.image_array = image
        self._render_image(self.original_preview, image)
        self.mask_preview.setText("Mask")
        self.overlay_preview.setText("Overlay")

    def choose_image(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "选择菌落图片", "", "Images (*.png *.jpg *.jpeg)")
        if not path:
            return
        try:
            image = load_image(path)
        except ColonyCounterError as exc:
            self._show_error(str(exc))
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
            )
        except ValueError as exc:
            raise ColonyCounterError("图像处理参数需要填写有效数字。") from exc

    def detect(self) -> None:
        if self.image_array is None:
            self._show_error("请先选择 JPG/PNG 图片。")
            return
        try:
            self.detection_result = detect_colonies(self.image_array, self._settings())
        except ColonyCounterError as exc:
            self._show_error(str(exc))
            return
        self.manual_result = {}
        self.cfu_result = {}
        self._render_detection()
        self.calculate_counts(show_errors=False)

    def calculate_counts(self, show_errors: bool = True) -> None:
        if self.detection_result is None:
            if show_errors:
                self._show_error("请先检测菌落。")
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
                self.quick_status.setText("等待导入图片")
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
            lines.append("image warnings: " + "; ".join(self.detection_result.warnings))
        self.result_box.setPlainText("\n".join(lines))
        if hasattr(self, "quick_status"):
            if self.cfu_result:
                self.quick_status.setText(
                    "已完成："
                    f"auto_count={self.cfu_result['auto_count']} | "
                    f"corrected_count={self.cfu_result['corrected_count']} | "
                    f"CFU/mL={float(self.cfu_result['cfu_ml']):.3g} | "
                    f"image_quality_flag={self.detection_result.image_quality_flag}"
                )
            else:
                self.quick_status.setText(
                    f"已完成自动计数：{self.detection_result.auto_count}，"
                    f"图像质量 {self.detection_result.image_quality_flag}"
                )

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
            self._show_error("请先检测菌落，再保存实验记录。")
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
        QMessageBox.information(self, "已保存", "Colony Counter 记录已保存到历史。")

    def export_excel(self) -> None:
        if self.detection_result is None:
            self._show_error("请先检测菌落，再导出 Excel。")
            return
        if not self.cfu_result:
            self.calculate_counts()
        if not self.cfu_result:
            return
        default_name = timestamp_for_filename(self.experiment_name.text()) + "_colony_counter.xlsx"
        path, _ = QFileDialog.getSaveFileName(self, "导出 Excel", default_name, "Excel Workbook (*.xlsx)")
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
            self._show_error(f"导出失败：{exc}")
            return
        QMessageBox.information(self, "导出完成", f"Excel 已导出到：\n{path}")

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
        QMessageBox.warning(self, "输入需要检查", message)
