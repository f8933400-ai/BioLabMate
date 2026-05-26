<div align="center">

# BioLabMate

**A local-first desktop toolkit for undergraduate biology lab calculations, records, review, and Excel reports.**

**本科生物实验计算、记录、复核与 Excel 报告桌面工具箱。**

![Version](https://img.shields.io/badge/version-v0.8.0--dev-2f6fed)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![PySide6](https://img.shields.io/badge/UI-PySide6-41CD52)
![Tests](https://img.shields.io/badge/tests-133%20passed-brightgreen)
![License](https://img.shields.io/badge/license-MIT-blue)

</div>

## What It Is / 项目定位

BioLabMate is a bilingual local desktop app for undergraduate wet-lab practice. It helps students calculate routine experiment values, organize simulated data, save local experiment history, review previous records, and export structured Excel reports.

BioLabMate 是一个中英文双语、本地运行的本科湿实验辅助工具。它帮助学生完成常见实验计算、整理模拟数据、保存本地实验历史、复核历史记录并导出结构化 Excel 报告。

It runs locally on Windows and macOS, uses SQLite for local history, and does not require cloud services, accounts, or a user-deployed server.

应用可在 Windows 和 macOS 本地运行，使用 SQLite 保存历史记录，不依赖云服务、账号系统或用户部署服务器。

## Visual Preview / 界面预览

The screenshots below are tracked UI previews from the bilingual desktop candidate. They can be refreshed before a formal public release.

以下截图为双语桌面候选版本的界面预览，正式公开发布前可继续刷新。

| Dilution | Standard Curve |
|---|---|
| <img src="docs/screenshots/v0.7.0-dev/zh_01_dilution.png" alt="Dilution calculator screenshot" width="420"> | <img src="docs/screenshots/v0.7.0-dev/en_03_standard_curve.png" alt="Standard curve screenshot" width="420"> |

| Plate / Lane Map | Colony Counter |
|---|---|
| <img src="docs/screenshots/v0.7.0-dev/en_05_plate_lane.png" alt="Plate and lane map screenshot" width="420"> | <img src="docs/screenshots/v0.7.0-dev/en_06_colony_counter.png" alt="Colony counter screenshot" width="420"> |

## Feature Map / 功能地图

| Area | Module | What It Does |
|---|---|---|
| Wet-lab calculations | Dilution | C1V1 = C2V2, mass/molar conversion, serial dilution, input validation |
| Microbiology | Microbial CFU | CFU/mL, replicate mean, SD, CV, low/high count warnings, demo CSV workflow |
| Data analysis | Standard Curve | Linear regression, slope, intercept, R², unknown sample prediction, chart export |
| Molecular biology | PCR Master Mix | Per-reaction and total PCR mix planning with overage and water validation |
| Molecular biology | Primer / DNA Helper | GC%, AT%, reverse complement, simple Tm, primer pair warnings, primer dilution |
| Layout planning | Plate / Lane Map | 96-well plate layout and gel lane map planning with controls and capacity checks |
| Image-assisted review | Colony Counter | Traditional image processing, ROI, overlay PNG export, manual correction, CFU/mL |
| Records | History | Local SQLite records, filtering, detail review, and Excel re-export |

## v0.8.0-dev Highlights / 当前亮点

- New Primer / DNA Helper for local primer checks, reverse complement, GC%, AT%, simple Tm, and primer dilution.
- Colony Counter overlay PNG export for saving numbered candidate-colony annotations.
- Colony Counter ROI controls: `Full image`, `Auto plate mask`, and `Manual rectangle`.
- Bilingual UI: Chinese by default, English available from the main window.
- History view keeps input data, result data, notes, attachments, filters, and Excel re-export.
- GitHub Actions Windows workflow is prepared for future CI packaging, but has not been run because the project is not uploaded yet.

- 新增 Primer / DNA Helper，用于本地 primer 检查、reverse complement、GC%、AT%、简易 Tm 和 primer 稀释。
- Colony Counter 支持导出带编号候选菌落的 overlay PNG。
- Colony Counter 支持 ROI：`Full image`、`Auto plate mask` 和 `Manual rectangle`。
- 桌面 UI 支持中文 / English 切换，默认中文。
- History 页面保存输入数据、计算结果、备注、附件路径、筛选状态，并支持重新导出 Excel。
- Windows GitHub Actions workflow 已准备，但项目尚未上传 GitHub，因此 Windows CI 尚未运行。

## Tech Stack / 技术栈

- Python 3.11+ recommended for release validation
- PySide6 desktop GUI
- SQLite local history database
- pandas and openpyxl for tabular data and Excel export
- matplotlib for charts
- OpenCV, scikit-image, and scipy for traditional image processing
- pytest for automated tests
- PyInstaller for desktop packaging

## Quick Start / 快速开始

Recommended release validation environment: Python 3.11 or Python 3.12.

推荐发布验证环境：Python 3.11 或 Python 3.12。

```bash
git clone <your-repository-url>
cd biolabmate
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt -c constraints.txt
python app.py
```

Windows PowerShell:

```powershell
git clone <your-repository-url>
cd biolabmate
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt -c constraints.txt
python app.py
```

Development, testing, and packaging dependencies:

```bash
python -m pip install -r requirements-dev.txt -c constraints.txt
```

macOS helper script:

```bash
chmod +x run_macos.command
./run_macos.command
```

Windows helper script:

```bat
run_windows.bat
```

## Test / 测试

```bash
python -m pytest
python -m compileall -q src tests app.py
git diff --check
python -m pip check
```

The current local candidate has 133 automated tests covering calculation logic, invalid-input handling, database history, Excel export, Colony Counter synthetic image behavior, ROI and overlay export, Primer / DNA Helper calculations, and bilingual UI smoke behavior.

当前本地候选版本有 133 个自动化测试，覆盖核心计算、错误输入处理、数据库历史、Excel 导出、Colony Counter 合成图像行为、ROI 与 overlay 导出、Primer / DNA Helper 计算和双语 UI 烟测。

Automated tests do not replace visible desktop UI acceptance.

自动测试不能替代真实可见桌面 UI 人工验收。

## Package / 打包

Install development dependencies first:

```bash
python -m pip install -r requirements-dev.txt -c constraints.txt
```

Build from the project root:

```bash
pyinstaller --noconfirm packaging/BioLabMate.spec
```

Expected output:

- macOS/Linux one-dir executable: `dist/BioLabMate/BioLabMate`
- Windows one-dir executable: `dist\BioLabMate\BioLabMate.exe`

Build a macOS drag-to-Applications DMG:

```bash
python packaging/build_macos_dmg.py
```

Expected DMG output:

- `release_artifacts/BioLabMate-v0.8.0-dev-macos.dmg`
- `release_artifacts/BioLabMate-v0.8.0-dev-macos.dmg.sha256`

Packaging notes:

- Windows: `packaging/build_windows.md`
- macOS: `packaging/build_macos.md`
- PyInstaller: `packaging/pyinstaller_notes.md`
- Windows validation: `docs/windows_validation.md`

Windows real-machine validation is still pending. The workflow `.github/workflows/windows-build.yml` only tests and packages the app; it does not publish a release.

Windows 真机验证仍为 pending。`.github/workflows/windows-build.yml` 只负责测试和打包，不发布 release。

## Demo Data / Demo 数据

All demo assets are simulated and used only for testing, teaching, and UI demonstration:

- `demo_data/cfu_demo.csv`
- `demo_data/standard_curve_demo.csv`
- `demo_data/pcr_demo.csv`
- `demo_data/colony_counter_demo.png`

所有 demo 数据均为模拟数据，仅用于测试、教学和界面演示，不代表真实实验结果。

## Repository Hygiene / 仓库卫生

Generated or local-only files should not be committed:

- `.venv/`
- `build/`
- `dist/`
- `release_artifacts/`
- local SQLite databases
- Excel export files
- real experiment images
- real laboratory data

The `.gitignore` is configured to keep these out of version control.

## Project Boundaries / 项目边界声明

BioLabMate is for learning and project demonstration only.

BioLabMate 仅用于学习和项目展示。

It does not replace:

- laboratory SOPs
- GMP systems
- LIMS systems
- formal QC
- professional primer design software
- online BLAST or sequence specificity review
- authorized human review

Demo data are simulated. All results require human checking.

本项目不替代实验室 SOP、GMP、LIMS、正式 QC、专业引物设计软件、在线 BLAST 或授权人工复核。Demo 数据均为模拟数据，所有结果都需要人工检查。

## Author / 作者

Author: **仲原令依**

AI-assisted development: **Codex**

## License / 许可证

MIT License. See [LICENSE](LICENSE).

本项目使用 MIT License 开源，详见 [LICENSE](LICENSE)。
