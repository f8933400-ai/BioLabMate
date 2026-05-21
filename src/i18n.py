"""Small translation helper for BioLabMate's desktop UI."""

from __future__ import annotations

from PySide6.QtCore import QSettings


DEFAULT_LANGUAGE = "zh"
SUPPORTED_LANGUAGES = ("zh", "en")
LANGUAGE_LABELS = {
    "zh": "中文",
    "en": "English",
}


TRANSLATIONS: dict[str, dict[str, str]] = {
    "zh": {
        "language.selector": "语言",
        "nav.dilution": "配液与稀释",
        "nav.cfu": "微生物 CFU",
        "nav.standard_curve": "标准曲线",
        "nav.pcr": "PCR Master Mix",
        "nav.plate_lane": "Plate / Lane Map",
        "nav.colony_counter": "Colony Counter",
        "nav.history": "实验历史",
        "nav.about": "About",
        "dilution.title": "配液与稀释计算器",
        "dilution.experiment_info": "实验信息",
        "dilution.experiment_name": "实验名称",
        "dilution.date": "日期",
        "dilution.operator": "操作者",
        "dilution.notes": "备注",
        "dilution.c1v1_group": "C1V1 = C2V2",
        "dilution.stock_concentration": "库存浓度 C1",
        "dilution.target_concentration": "目标浓度 C2",
        "dilution.final_volume": "终体积 V2",
        "dilution.calculate_dilution": "计算稀释",
        "dilution.conversion_group": "质量 / 摩尔浓度 / 分子量",
        "dilution.mass": "质量",
        "dilution.mass_g": "质量 g",
        "dilution.molarity": "摩尔浓度",
        "dilution.molarity_m": "摩尔浓度 mol/L",
        "dilution.molecular_weight": "分子量",
        "dilution.molecular_weight_g_mol": "分子量 g/mol",
        "dilution.volume": "体积",
        "dilution.volume_l": "体积 L",
        "dilution.mode": "模式",
        "dilution.mode.mass": "求质量 g",
        "dilution.mode.molarity": "求摩尔浓度 mol/L",
        "dilution.mode.molecular_weight": "求分子量 g/mol",
        "dilution.convert": "换算",
        "dilution.serial_group": "连续梯度稀释",
        "dilution.start_concentration": "起始浓度",
        "dilution.dilution_factor": "稀释倍数",
        "dilution.serial_dilution_factor": "每步稀释倍数",
        "dilution.steps": "步数",
        "dilution.tube_final_volume": "每管终体积",
        "dilution.generate_gradient": "生成梯度",
        "dilution.results": "结果",
        "dilution.save_history": "保存到历史",
        "dilution.export_excel": "导出 Excel",
        "dilution.error_title": "输入需要检查",
        "dilution.error.invalid_number": "{field} 需要填写有效数字。",
        "dilution.error.positive": "{field} 必须大于 0。",
        "dilution.error.non_negative": "{field} 不能为负数。",
        "dilution.error.positive_integer": "{field} 必须是正整数。",
        "dilution.error.target_exceeds_stock": "目标浓度不能高于库存浓度。",
        "dilution.error.invalid_calculated_volumes": "计算得到的体积无效，请检查浓度和终体积。",
        "dilution.error.factor_gt_one": "连续梯度稀释的稀释倍数必须大于 1。",
        "dilution.error.invalid_transfer": "计算得到的转移体积或稀释液体积无效。",
        "dilution.error.calculate_before_save": "请先完成一次计算，再保存实验记录。",
        "dilution.error.calculate_before_export": "请先完成一次计算，再导出 Excel。",
        "dilution.error.export_failed": "导出失败：{error}",
        "dilution.saved_title": "已保存",
        "dilution.saved_message": "实验记录已保存到历史。",
        "dilution.export_dialog_title": "导出 Excel",
        "dilution.export_done_title": "导出完成",
        "dilution.export_done_message": "Excel 已导出到：\n{path}",
        "dilution.result.summary": "库存液 {stock:.4g}，稀释液 {diluent:.4g}",
        "dilution.result.process": (
            "C1V1 = C2V2\n"
            "V1 = ({c2:g} x {v2:g}) / {c1:g} = {v1:g}\n"
            "加入 {v1:g} 库存液，并补加 {diluent:g} 稀释液，使终体积达到 {v2:g}。"
        ),
        "dilution.result.mass": "质量 = M x MW x V = {value:.6g} g",
        "dilution.result.molarity": "摩尔浓度 = mass / (MW x V) = {value:.6g} mol/L",
        "dilution.result.molecular_weight": "分子量 = mass / (M x V) = {value:.6g} g/mol",
        "dilution.result.serial_heading": "连续梯度稀释方案：",
        "dilution.result.serial_step": (
            "Step {step}: cumulative 1:{cumulative_dilution:g}, concentration {concentration:.6g}, "
            "transfer {transfer_volume:.6g}, diluent {diluent_volume:.6g}"
        ),
        "dilution.result.serial_summary": "{steps} 步，最终浓度 {concentration:.4g}",
        "about.body": (
            "BioLabMate 是一个面向本科生物实验课程的本地桌面工具箱，"
            "用于练习常见湿实验计算、数据整理、实验记录保存和 Excel 报告导出。\n\n"
            "项目边界声明：\n"
            "• 本项目仅用于学习和作品集展示。\n"
            "• demo 数据均为模拟数据。\n"
            "• 本项目不替代正式实验室 SOP、GMP 系统、LIMS 系统或授权实验复核。\n"
            "• 所有计算结果都需要人工检查。\n\n"
            "目标平台：Windows 与 macOS，本地运行，不依赖云服务。"
        ),
        "colony.title": "Colony Counter",
        "colony.experiment_info": "实验信息",
        "colony.experiment_name": "实验名称",
        "colony.date": "日期",
        "colony.sample_id": "样本编号",
        "colony.operator": "操作者",
        "colony.medium": "培养基",
        "colony.incubation_time": "培养时间",
        "colony.notes": "备注",
        "colony.count_controls": "计数控制",
        "colony.quick_tab": "快速计数",
        "colony.advanced_tab": "高级设置",
        "colony.import_and_count": "导入图片并计数",
        "colony.quick_status.waiting": "等待导入：选择图片后会自动计数并计算 CFU/mL",
        "colony.quick_status.done": "已完成：",
        "colony.quick_status.detected": "已完成自动计数：{auto_count}，图像质量 {quality}",
        "colony.count_source": "CFU 使用计数",
        "colony.dilution_factor": "稀释倍数",
        "colony.plated_volume": "涂布体积 mL",
        "colony.recount": "重新计数",
        "colony.refresh_cfu": "刷新 CFU",
        "colony.save_history": "保存历史",
        "colony.export_excel": "导出 Excel",
        "colony.use_watershed": "启用 watershed 分割",
        "colony.removed_ids": "删除 colony_id",
        "colony.manual_added": "人工新增数量",
        "colony.advanced_recount": "用高级参数重新计数",
        "colony.apply_manual": "应用人工校正",
        "colony.preview": "图像预览",
        "colony.original": "原图",
        "colony.mask_preview": "mask 预览",
        "colony.overlay_preview": "overlay 标注图",
        "colony.results": "检测结果",
        "colony.choose_image_title": "选择菌落图片",
        "colony.error_title": "输入需要检查",
        "colony.error.choose_image_first": "请先选择 JPG/PNG 图片。",
        "colony.error.invalid_settings": "图像处理参数需要填写有效数字。",
        "colony.error.detect_before_count": "请先检测菌落。",
        "colony.error.detect_before_save": "请先检测菌落，再保存实验记录。",
        "colony.error.detect_before_export": "请先检测菌落，再导出 Excel。",
        "colony.saved_title": "已保存",
        "colony.saved_message": "Colony Counter 记录已保存到历史。",
        "colony.export_dialog_title": "导出 Excel",
        "colony.export_done_title": "导出完成",
        "colony.export_done_message": "Excel 已导出到：\n{path}",
        "colony.export_failed": "导出失败：{error}",
    },
    "en": {
        "language.selector": "Language",
        "nav.dilution": "Dilution",
        "nav.cfu": "Microbial CFU",
        "nav.standard_curve": "Standard Curve",
        "nav.pcr": "PCR Master Mix",
        "nav.plate_lane": "Plate / Lane Map",
        "nav.colony_counter": "Colony Counter",
        "nav.history": "History",
        "nav.about": "About",
        "dilution.title": "Dilution Calculator",
        "dilution.experiment_info": "Experiment Info",
        "dilution.experiment_name": "Experiment Name",
        "dilution.date": "Date",
        "dilution.operator": "Operator",
        "dilution.notes": "Notes",
        "dilution.c1v1_group": "C1V1 = C2V2",
        "dilution.stock_concentration": "Stock concentration C1",
        "dilution.target_concentration": "Target concentration C2",
        "dilution.final_volume": "Final volume V2",
        "dilution.calculate_dilution": "Calculate Dilution",
        "dilution.conversion_group": "Mass / Molarity / Molecular Weight",
        "dilution.mass": "Mass",
        "dilution.mass_g": "Mass g",
        "dilution.molarity": "Molarity",
        "dilution.molarity_m": "Molarity mol/L",
        "dilution.molecular_weight": "Molecular weight",
        "dilution.molecular_weight_g_mol": "Molecular weight g/mol",
        "dilution.volume": "Volume",
        "dilution.volume_l": "Volume L",
        "dilution.mode": "Mode",
        "dilution.mode.mass": "Calculate mass g",
        "dilution.mode.molarity": "Calculate molarity mol/L",
        "dilution.mode.molecular_weight": "Calculate molecular weight g/mol",
        "dilution.convert": "Convert",
        "dilution.serial_group": "Serial Dilution",
        "dilution.start_concentration": "Start concentration",
        "dilution.dilution_factor": "Dilution factor",
        "dilution.serial_dilution_factor": "Per-step dilution factor",
        "dilution.steps": "Steps",
        "dilution.tube_final_volume": "Final volume per tube",
        "dilution.generate_gradient": "Generate Gradient",
        "dilution.results": "Results",
        "dilution.save_history": "Save to History",
        "dilution.export_excel": "Export Excel",
        "dilution.error_title": "Input needs review",
        "dilution.error.invalid_number": "{field} must be a valid number.",
        "dilution.error.positive": "{field} must be greater than 0.",
        "dilution.error.non_negative": "{field} cannot be negative.",
        "dilution.error.positive_integer": "{field} must be a positive integer.",
        "dilution.error.target_exceeds_stock": "Target concentration cannot exceed stock concentration.",
        "dilution.error.invalid_calculated_volumes": "Calculated volumes are invalid. Check concentrations and final volume.",
        "dilution.error.factor_gt_one": "Dilution factor must be greater than 1 for serial dilution.",
        "dilution.error.invalid_transfer": "Calculated transfer or diluent volume is invalid.",
        "dilution.error.calculate_before_save": "Please complete a calculation before saving the record.",
        "dilution.error.calculate_before_export": "Please complete a calculation before exporting Excel.",
        "dilution.error.export_failed": "Export failed: {error}",
        "dilution.saved_title": "Saved",
        "dilution.saved_message": "Experiment record has been saved to history.",
        "dilution.export_dialog_title": "Export Excel",
        "dilution.export_done_title": "Export Complete",
        "dilution.export_done_message": "Excel exported to:\n{path}",
        "dilution.result.summary": "Stock {stock:.4g}, diluent {diluent:.4g}",
        "dilution.result.process": (
            "C1V1 = C2V2\n"
            "V1 = ({c2:g} x {v2:g}) / {c1:g} = {v1:g}\n"
            "Add {v1:g} stock solution and {diluent:g} diluent to reach {v2:g} total volume."
        ),
        "dilution.result.mass": "Mass = M x MW x V = {value:.6g} g",
        "dilution.result.molarity": "Molarity = mass / (MW x V) = {value:.6g} mol/L",
        "dilution.result.molecular_weight": "Molecular weight = mass / (M x V) = {value:.6g} g/mol",
        "dilution.result.serial_heading": "Serial dilution plan:",
        "dilution.result.serial_step": (
            "Step {step}: cumulative 1:{cumulative_dilution:g}, concentration {concentration:.6g}, "
            "transfer {transfer_volume:.6g}, diluent {diluent_volume:.6g}"
        ),
        "dilution.result.serial_summary": "{steps} steps, final concentration {concentration:.4g}",
        "about.body": (
            "BioLabMate is a local desktop toolkit for undergraduate biology lab courses. "
            "It helps students practice common wet-lab calculations, organize data, save experiment records, "
            "and export Excel reports.\n\n"
            "Project boundary statement:\n"
            "• This project is for learning and portfolio demonstration only.\n"
            "• All demo data are simulated.\n"
            "• This project does not replace official laboratory SOPs, GMP systems, LIMS systems, "
            "or authorized review.\n"
            "• All calculation results must be checked by a person.\n\n"
            "Target platforms: Windows and macOS. BioLabMate runs locally and does not depend on cloud services."
        ),
        "colony.title": "Colony Counter",
        "colony.experiment_info": "Experiment Info",
        "colony.experiment_name": "Experiment Name",
        "colony.date": "Date",
        "colony.sample_id": "Sample ID",
        "colony.operator": "Operator",
        "colony.medium": "Medium",
        "colony.incubation_time": "Incubation Time",
        "colony.notes": "Notes",
        "colony.count_controls": "Counting Controls",
        "colony.quick_tab": "Quick Count",
        "colony.advanced_tab": "Advanced Settings",
        "colony.import_and_count": "Import Image and Count",
        "colony.quick_status.waiting": "Ready: import an image to count colonies and calculate CFU/mL",
        "colony.quick_status.done": "Done: ",
        "colony.quick_status.detected": "Auto count complete: {auto_count}; image quality {quality}",
        "colony.count_source": "CFU count source",
        "colony.dilution_factor": "Dilution factor",
        "colony.plated_volume": "Plated volume mL",
        "colony.recount": "Recount",
        "colony.refresh_cfu": "Refresh CFU",
        "colony.save_history": "Save History",
        "colony.export_excel": "Export Excel",
        "colony.use_watershed": "Enable watershed segmentation",
        "colony.removed_ids": "Remove colony_id",
        "colony.manual_added": "Manual added count",
        "colony.advanced_recount": "Recount with Advanced Settings",
        "colony.apply_manual": "Apply Manual Correction",
        "colony.preview": "Image Preview",
        "colony.original": "Original",
        "colony.mask_preview": "Mask preview",
        "colony.overlay_preview": "Overlay annotation",
        "colony.results": "Detection Results",
        "colony.choose_image_title": "Choose colony image",
        "colony.error_title": "Input needs review",
        "colony.error.choose_image_first": "Please choose a JPG/PNG image first.",
        "colony.error.invalid_settings": "Image-processing parameters must be valid numbers.",
        "colony.error.detect_before_count": "Please detect colonies first.",
        "colony.error.detect_before_save": "Please detect colonies before saving the record.",
        "colony.error.detect_before_export": "Please detect colonies before exporting Excel.",
        "colony.saved_title": "Saved",
        "colony.saved_message": "Colony Counter record has been saved to history.",
        "colony.export_dialog_title": "Export Excel",
        "colony.export_done_title": "Export Complete",
        "colony.export_done_message": "Excel exported to:\n{path}",
        "colony.export_failed": "Export failed: {error}",
    },
}


def supported_languages() -> tuple[str, ...]:
    """Return supported language codes."""

    return SUPPORTED_LANGUAGES


def normalize_language(language: str | None) -> str:
    """Return a supported language code, falling back to Chinese."""

    if language in SUPPORTED_LANGUAGES:
        return str(language)
    return DEFAULT_LANGUAGE


def language_options() -> list[tuple[str, str]]:
    """Return language selector options as `(code, label)` pairs."""

    return [(code, LANGUAGE_LABELS[code]) for code in SUPPORTED_LANGUAGES]


def tr(key: str, language: str | None = DEFAULT_LANGUAGE) -> str:
    """Translate `key` for `language`, with safe fallback behavior."""

    normalized = normalize_language(language)
    return TRANSLATIONS.get(normalized, {}).get(key) or TRANSLATIONS[DEFAULT_LANGUAGE].get(key) or key


def _settings() -> QSettings:
    return QSettings("BioLabMate", "BioLabMate")


def load_language() -> str:
    """Load the saved UI language from local user settings."""

    return normalize_language(str(_settings().value("language", DEFAULT_LANGUAGE)))


def save_language(language: str) -> None:
    """Save the selected UI language to local user settings."""

    _settings().setValue("language", normalize_language(language))
