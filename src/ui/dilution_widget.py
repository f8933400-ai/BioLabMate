"""Dilution calculator page."""

from __future__ import annotations

from PySide6.QtCore import QDate
from PySide6.QtWidgets import (
    QComboBox,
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

from src.calculations.dilution import (
    CalculationError,
    calculate_c1v1,
    calculate_mass_from_molarity,
    calculate_molarity_from_mass,
    calculate_molecular_weight,
    calculate_serial_dilution,
)
from src.database import DatabaseManager, ExperimentRecord, to_json
from src.export_excel import export_experiment_to_excel
from src.utils import friendly_float, timestamp_for_filename


class DilutionWidget(QWidget):
    experiment_type = "Dilution"

    def __init__(self, database: DatabaseManager) -> None:
        super().__init__()
        self.database = database
        self.input_data: list[dict[str, object]] = []
        self.result_data: list[dict[str, object]] = []
        self.result_summary = ""

        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 22, 26, 22)
        layout.setSpacing(12)

        title = QLabel("配液与稀释计算器")
        title.setStyleSheet("font-size: 20px; font-weight: 700;")
        layout.addWidget(title)

        metadata = QGroupBox("实验信息")
        metadata_layout = QGridLayout(metadata)
        self.experiment_name = QLineEdit("Dilution Practice")
        self.operator = QLineEdit("Student")
        self.date = QDateEdit(QDate.currentDate())
        self.date.setCalendarPopup(True)
        self.notes = QTextEdit()
        self.notes.setFixedHeight(58)
        metadata_layout.addWidget(QLabel("实验名称"), 0, 0)
        metadata_layout.addWidget(self.experiment_name, 0, 1)
        metadata_layout.addWidget(QLabel("日期"), 0, 2)
        metadata_layout.addWidget(self.date, 0, 3)
        metadata_layout.addWidget(QLabel("操作者"), 1, 0)
        metadata_layout.addWidget(self.operator, 1, 1)
        metadata_layout.addWidget(QLabel("备注"), 1, 2)
        metadata_layout.addWidget(self.notes, 1, 3)
        layout.addWidget(metadata)

        calculators = QHBoxLayout()
        calculators.addWidget(self._build_c1v1_group())
        calculators.addWidget(self._build_conversion_group())
        calculators.addWidget(self._build_serial_group())
        layout.addLayout(calculators)

        result_group = QGroupBox("结果")
        result_layout = QVBoxLayout(result_group)
        self.result_box = QTextEdit()
        self.result_box.setReadOnly(True)
        result_layout.addWidget(self.result_box)
        button_layout = QHBoxLayout()
        save_button = QPushButton("保存到历史")
        save_button.clicked.connect(self.save_record)
        export_button = QPushButton("导出 Excel")
        export_button.clicked.connect(self.export_excel)
        button_layout.addWidget(save_button)
        button_layout.addWidget(export_button)
        button_layout.addStretch(1)
        result_layout.addLayout(button_layout)
        layout.addWidget(result_group, stretch=1)

    def _build_c1v1_group(self) -> QGroupBox:
        group = QGroupBox("C1V1 = C2V2")
        form = QFormLayout(group)
        self.stock_conc = QLineEdit("100")
        self.target_conc = QLineEdit("10")
        self.final_volume = QLineEdit("50")
        form.addRow("库存浓度 C1", self.stock_conc)
        form.addRow("目标浓度 C2", self.target_conc)
        form.addRow("终体积 V2", self.final_volume)
        button = QPushButton("计算稀释")
        button.clicked.connect(self.calculate_dilution)
        form.addRow(button)
        return group

    def _build_conversion_group(self) -> QGroupBox:
        group = QGroupBox("质量 / 摩尔浓度 / 分子量")
        form = QFormLayout(group)
        self.mass_g = QLineEdit("0.5844")
        self.molarity_m = QLineEdit("0.1")
        self.molecular_weight = QLineEdit("58.44")
        self.volume_l = QLineEdit("0.1")
        self.conversion_mode = QComboBox()
        self.conversion_mode.addItems(["求质量 g", "求摩尔浓度 mol/L", "求分子量 g/mol"])
        form.addRow("质量 g", self.mass_g)
        form.addRow("摩尔浓度 mol/L", self.molarity_m)
        form.addRow("分子量 g/mol", self.molecular_weight)
        form.addRow("体积 L", self.volume_l)
        form.addRow("模式", self.conversion_mode)
        button = QPushButton("换算")
        button.clicked.connect(self.calculate_conversion)
        form.addRow(button)
        return group

    def _build_serial_group(self) -> QGroupBox:
        group = QGroupBox("连续梯度稀释")
        form = QFormLayout(group)
        self.serial_start = QLineEdit("100")
        self.serial_factor = QLineEdit("10")
        self.serial_steps = QLineEdit("5")
        self.serial_volume = QLineEdit("1")
        form.addRow("起始浓度", self.serial_start)
        form.addRow("每步稀释倍数", self.serial_factor)
        form.addRow("步数", self.serial_steps)
        form.addRow("每管终体积", self.serial_volume)
        button = QPushButton("生成梯度")
        button.clicked.connect(self.calculate_serial)
        form.addRow(button)
        return group

    def _experiment_info(self) -> dict[str, object]:
        return {
            "experiment_name": self.experiment_name.text().strip() or "Untitled Experiment",
            "date": self.date.date().toString("yyyy-MM-dd"),
            "operator": self.operator.text().strip() or "Student",
            "experiment_type": self.experiment_type,
        }

    def calculate_dilution(self) -> None:
        try:
            c1 = friendly_float(self.stock_conc.text(), "库存浓度")
            c2 = friendly_float(self.target_conc.text(), "目标浓度")
            v2 = friendly_float(self.final_volume.text(), "终体积")
            result = calculate_c1v1(c1, c2, v2)
        except (ValueError, CalculationError) as exc:
            self._show_error(str(exc))
            return

        self.input_data = [{"section": "C1V1", "stock_concentration": c1, "target_concentration": c2, "final_volume": v2}]
        self.result_data = [
            {
                "section": "C1V1",
                "stock_volume": result.stock_volume,
                "diluent_volume": result.diluent_volume,
                "final_volume": result.final_volume,
            }
        ]
        self.result_summary = f"Stock {result.stock_volume:.4g}, diluent {result.diluent_volume:.4g}"
        self.result_box.setPlainText(result.process)

    def calculate_conversion(self) -> None:
        try:
            mode = self.conversion_mode.currentText()
            mass = friendly_float(self.mass_g.text(), "质量")
            molarity = friendly_float(self.molarity_m.text(), "摩尔浓度")
            molecular_weight = friendly_float(self.molecular_weight.text(), "分子量")
            volume = friendly_float(self.volume_l.text(), "体积")

            if mode == "求质量 g":
                value = calculate_mass_from_molarity(molarity, molecular_weight, volume)
                result_text = f"质量 = M x MW x V = {value:.6g} g"
                result_key = "mass_g"
            elif mode == "求摩尔浓度 mol/L":
                value = calculate_molarity_from_mass(mass, molecular_weight, volume)
                result_text = f"摩尔浓度 = mass / (MW x V) = {value:.6g} mol/L"
                result_key = "molarity_m"
            else:
                value = calculate_molecular_weight(mass, molarity, volume)
                result_text = f"分子量 = mass / (M x V) = {value:.6g} g/mol"
                result_key = "molecular_weight_g_mol"
        except (ValueError, CalculationError) as exc:
            self._show_error(str(exc))
            return

        self.input_data = [
            {
                "section": "Mass-Molarity Conversion",
                "mass_g": mass,
                "molarity_m": molarity,
                "molecular_weight_g_mol": molecular_weight,
                "volume_l": volume,
                "mode": mode,
            }
        ]
        self.result_data = [{"section": "Mass-Molarity Conversion", result_key: value}]
        self.result_summary = result_text
        self.result_box.setPlainText(result_text)

    def calculate_serial(self) -> None:
        try:
            start = friendly_float(self.serial_start.text(), "起始浓度")
            factor = friendly_float(self.serial_factor.text(), "稀释倍数")
            steps = friendly_float(self.serial_steps.text(), "步数")
            volume = friendly_float(self.serial_volume.text(), "每管终体积")
            rows = calculate_serial_dilution(start, factor, steps, volume)
        except (ValueError, CalculationError) as exc:
            self._show_error(str(exc))
            return

        self.input_data = [
            {
                "section": "Serial Dilution",
                "start_concentration": start,
                "dilution_factor": factor,
                "steps": int(steps),
                "final_volume": volume,
            }
        ]
        self.result_data = rows
        lines = ["连续梯度稀释方案："]
        for row in rows:
            lines.append(
                "Step {step}: cumulative 1:{cumulative_dilution:g}, concentration {concentration:.6g}, "
                "transfer {transfer_volume:.6g}, diluent {diluent_volume:.6g}".format(**row)
            )
        self.result_summary = f"{int(steps)} steps, final concentration {rows[-1]['concentration']:.4g}"
        self.result_box.setPlainText("\n".join(lines))

    def save_record(self) -> None:
        if not self.result_data:
            self._show_error("请先完成一次计算，再保存实验记录。")
            return
        info = self._experiment_info()
        record = ExperimentRecord(
            experiment_name=str(info["experiment_name"]),
            date=str(info["date"]),
            operator=str(info["operator"]),
            experiment_type=self.experiment_type,
            result_summary=self.result_summary,
            notes=self.notes.toPlainText(),
            input_data_json=to_json(self.input_data),
            result_data_json=to_json(self.result_data),
        )
        self.database.add_experiment(record)
        QMessageBox.information(self, "已保存", "实验记录已保存到历史。")

    def export_excel(self) -> None:
        if not self.result_data:
            self._show_error("请先完成一次计算，再导出 Excel。")
            return
        default_name = timestamp_for_filename(self.experiment_name.text()) + "_dilution.xlsx"
        path, _ = QFileDialog.getSaveFileName(self, "导出 Excel", default_name, "Excel Workbook (*.xlsx)")
        if not path:
            return
        try:
            export_experiment_to_excel(path, self._experiment_info(), self.input_data, self.result_data, self.notes.toPlainText())
        except Exception as exc:  # noqa: BLE001 - GUI should show friendly errors.
            self._show_error(f"导出失败：{exc}")
            return
        QMessageBox.information(self, "导出完成", f"Excel 已导出到：\n{path}")

    def _show_error(self, message: str) -> None:
        QMessageBox.warning(self, "输入需要检查", message)
