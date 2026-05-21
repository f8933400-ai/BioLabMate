"""PCR master mix calculator page."""

from __future__ import annotations

from PySide6.QtCore import QDate
from PySide6.QtWidgets import (
    QDateEdit,
    QFileDialog,
    QFormLayout,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from src.calculations.pcr import PCRCalculationError, calculate_pcr_master_mix, pcr_result_rows
from src.database import DatabaseManager, ExperimentRecord, to_json
from src.export_excel import export_experiment_to_excel
from src.utils import friendly_float, resource_path, timestamp_for_filename


class PCRWidget(QWidget):
    experiment_type = "PCR Master Mix"

    def __init__(self, database: DatabaseManager) -> None:
        super().__init__()
        self.database = database
        self.input_data: list[dict[str, object]] = []
        self.result_data: list[dict[str, object]] = []
        self.result_summary = ""

        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 22, 26, 22)
        layout.setSpacing(12)

        title = QLabel("PCR Master Mix 计算器")
        title.setStyleSheet("font-size: 20px; font-weight: 700;")
        layout.addWidget(title)

        layout.addWidget(self._build_metadata_group())

        calculators = QHBoxLayout()
        calculators.addWidget(self._build_reaction_group())
        calculators.addWidget(self._build_component_group())
        layout.addLayout(calculators)

        result_group = QGroupBox("结果")
        result_layout = QVBoxLayout(result_group)
        self.result_box = QTextEdit()
        self.result_box.setReadOnly(True)
        result_layout.addWidget(self.result_box)

        buttons = QHBoxLayout()
        calculate_button = QPushButton("计算 Master Mix")
        calculate_button.clicked.connect(self.calculate)
        demo_button = QPushButton("导入 demo CSV")
        demo_button.clicked.connect(self.load_demo_csv)
        save_button = QPushButton("保存到历史")
        save_button.clicked.connect(self.save_record)
        export_button = QPushButton("导出 Excel")
        export_button.clicked.connect(self.export_excel)
        buttons.addWidget(calculate_button)
        buttons.addWidget(demo_button)
        buttons.addWidget(save_button)
        buttons.addWidget(export_button)
        buttons.addStretch(1)
        result_layout.addLayout(buttons)

        layout.addWidget(result_group, stretch=1)

    def _build_metadata_group(self) -> QGroupBox:
        group = QGroupBox("实验信息")
        grid = QGridLayout(group)
        self.experiment_name = QLineEdit("PCR Master Mix Practice")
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

    def _build_reaction_group(self) -> QGroupBox:
        group = QGroupBox("反应设置")
        form = QFormLayout(group)
        self.sample_count = QLineEdit("8")
        self.replicates = QLineEdit("2")
        self.reaction_volume = QLineEdit("25")
        self.overage_percent = QLineEdit("10")
        form.addRow("样本数", self.sample_count)
        form.addRow("重复数", self.replicates)
        form.addRow("每管反应体积 uL", self.reaction_volume)
        form.addRow("Overage %", self.overage_percent)
        return group

    def _build_component_group(self) -> QGroupBox:
        group = QGroupBox("每管组分体积 uL")
        form = QFormLayout(group)
        self.buffer = QLineEdit("5")
        self.dntp = QLineEdit("0.5")
        self.forward_primer = QLineEdit("0.5")
        self.reverse_primer = QLineEdit("0.5")
        self.polymerase = QLineEdit("0.25")
        self.template = QLineEdit("1")
        form.addRow("Buffer", self.buffer)
        form.addRow("dNTP", self.dntp)
        form.addRow("Forward primer", self.forward_primer)
        form.addRow("Reverse primer", self.reverse_primer)
        form.addRow("Polymerase", self.polymerase)
        form.addRow("Template", self.template)
        return group

    def _experiment_info(self) -> dict[str, object]:
        return {
            "experiment_name": self.experiment_name.text().strip() or "Untitled Experiment",
            "date": self.date.date().toString("yyyy-MM-dd"),
            "operator": self.operator.text().strip() or "Student",
            "experiment_type": self.experiment_type,
        }

    def _read_inputs(self) -> dict[str, object]:
        component_volumes = {
            "buffer": friendly_float(self.buffer.text(), "Buffer"),
            "dntp": friendly_float(self.dntp.text(), "dNTP"),
            "forward_primer": friendly_float(self.forward_primer.text(), "Forward primer"),
            "reverse_primer": friendly_float(self.reverse_primer.text(), "Reverse primer"),
            "polymerase": friendly_float(self.polymerase.text(), "Polymerase"),
            "template": friendly_float(self.template.text(), "Template"),
        }
        return {
            "sample_count": friendly_float(self.sample_count.text(), "样本数"),
            "replicates": friendly_float(self.replicates.text(), "重复数"),
            "reaction_volume_ul": friendly_float(self.reaction_volume.text(), "每管反应体积"),
            "overage_percent": friendly_float(self.overage_percent.text(), "Overage"),
            "component_volumes_ul": component_volumes,
        }

    def calculate(self) -> None:
        try:
            inputs = self._read_inputs()
            result = calculate_pcr_master_mix(
                sample_count=inputs["sample_count"],
                replicates=inputs["replicates"],
                reaction_volume_ul=inputs["reaction_volume_ul"],
                overage_percent=inputs["overage_percent"],
                component_volumes_ul=inputs["component_volumes_ul"],
            )
        except (ValueError, PCRCalculationError) as exc:
            self._show_error(str(exc))
            return

        self.input_data = [
            {
                "sample_count": result.sample_count,
                "replicates": result.replicates,
                "reaction_count": result.reaction_count,
                "reaction_volume_ul": result.reaction_volume_ul,
                "overage_percent": result.overage_percent,
                **{f"{key}_ul": value for key, value in result.per_reaction_volumes.items() if key != "water"},
            }
        ]
        self.result_data = pcr_result_rows(result)
        self.result_summary = (
            f"{result.reaction_count} reactions, overage {result.overage_percent:g}%, "
            f"total {result.total_volume_ul:.4g} uL"
        )

        lines = [
            "PCR Master Mix 计算结果：",
            f"样本数：{result.sample_count}",
            f"重复数：{result.replicates}",
            f"基础反应数：{result.reaction_count}",
            f"Overage：{result.overage_percent:g}%",
            f"按 overage 计算的反应数：{result.effective_reaction_count:.4g}",
            "",
            "每管体系与总体系：",
        ]
        for row in self.result_data:
            lines.append(
                f"{row['component']}: per reaction {row['per_reaction_ul']:.6g} uL, "
                f"total {row['total_ul']:.6g} uL"
            )
        self.result_box.setPlainText("\n".join(lines))

    def load_demo_csv(self) -> None:
        try:
            import pandas as pd

            frame = pd.read_csv(resource_path("demo_data/pcr_demo.csv"))
            values = dict(zip(frame["parameter"], frame["value"], strict=True))
        except Exception as exc:  # noqa: BLE001
            self._show_error(f"无法读取 demo CSV：{exc}")
            return

        mapping = {
            "sample_count": self.sample_count,
            "replicates": self.replicates,
            "reaction_volume_ul": self.reaction_volume,
            "overage_percent": self.overage_percent,
            "buffer_ul": self.buffer,
            "dntp_ul": self.dntp,
            "forward_primer_ul": self.forward_primer,
            "reverse_primer_ul": self.reverse_primer,
            "polymerase_ul": self.polymerase,
            "template_ul": self.template,
        }
        for key, widget in mapping.items():
            if key in values:
                widget.setText(str(values[key]))

    def save_record(self) -> None:
        if not self.result_data:
            self._show_error("请先完成 PCR master mix 计算，再保存实验记录。")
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
            self._show_error("请先完成 PCR master mix 计算，再导出 Excel。")
            return
        default_name = timestamp_for_filename(self.experiment_name.text()) + "_pcr_master_mix.xlsx"
        path, _ = QFileDialog.getSaveFileName(self, "导出 Excel", default_name, "Excel Workbook (*.xlsx)")
        if not path:
            return
        try:
            export_experiment_to_excel(path, self._experiment_info(), self.input_data, self.result_data, self.notes.toPlainText())
        except Exception as exc:  # noqa: BLE001
            self._show_error(f"导出失败：{exc}")
            return
        QMessageBox.information(self, "导出完成", f"Excel 已导出到：\n{path}")

    def _show_error(self, message: str) -> None:
        QMessageBox.warning(self, "输入需要检查", message)
