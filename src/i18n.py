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
