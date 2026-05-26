# BioLabMate

**BioLabMate** is a local desktop toolkit for undergraduate biology lab calculations, experiment notes, history review, and Excel report export.

**BioLabMate** 是一个面向本科生物实验课程的本地桌面工具箱，用于常见实验计算、数据整理、实验记录、历史复核和 Excel 报告导出。

Current branch status: `v0.8.0-dev` open-source candidate. The stable MVP baseline tag remains `v0.1.0`.

当前状态：`v0.8.0-dev` 开源展示候选版本。稳定 MVP 基线 tag 仍为 `v0.1.0`。

## Overview / 项目简介

BioLabMate is built for learning, portfolio demonstration, and undergraduate lab data practice. It runs locally on Windows and macOS, stores history in SQLite, and does not require cloud services or a user-deployed server.

BioLabMate 面向学习、作品集展示和本科实验数据练习。应用可在 Windows 和 macOS 本地运行，使用 SQLite 保存历史记录，不依赖云服务，也不需要用户部署服务器。

This project is not a regulated laboratory system. It does not replace laboratory SOPs, GMP systems, LIMS systems, formal QC, professional primer design software, online BLAST, or authorized human review. Demo data are simulated, and results must be checked by a human.

本项目不是正式实验室系统，不替代实验室 SOP、GMP、LIMS、正式 QC、专业引物设计软件、在线 BLAST 或授权人工复核。所有 demo 数据均为模拟数据，计算结果需要人工检查。

## Highlights / 功能亮点

- Bilingual desktop UI: Chinese by default, English available for portfolio and interview demos.
- Local-first design: PySide6 GUI, SQLite history, Excel export, no cloud dependency.
- Calculation modules for common undergraduate wet-lab workflows.
- History detail view with input data, calculation results, notes, filtering, and Excel re-export.
- PyInstaller-friendly structure for Windows `.exe` and macOS one-dir / `.app` packaging.
- Automated tests for calculation logic, export payloads, database behavior, and UI language switching.

- 中英文双语桌面界面：默认中文，可切换 English，适合作品集和面试展示。
- 本地优先：PySide6 桌面 GUI、SQLite 历史记录、Excel 导出，不依赖云服务。
- 覆盖本科湿实验中常见的计算和排版任务。
- 历史记录详情支持查看输入数据、计算结果、备注、筛选和重新导出 Excel。
- 项目结构适合通过 PyInstaller 打包为 Windows `.exe` 和 macOS one-dir / `.app`。
- 测试覆盖核心计算、导出数据、数据库行为和 UI 语言切换。

## Modules / 功能模块

| Module | 中文说明 | English Summary |
|---|---|---|
| Dilution | C1V1 = C2V2、质量/摩尔浓度/分子量换算、连续梯度稀释 | C1V1 dilution, mass/molar conversion, serial dilution |
| Microbial CFU | CFU/mL、多平板平均值、SD、CV、低/高菌落数 warning | CFU/mL, replicate statistics, low/high count warnings |
| Standard Curve | 线性回归、斜率、截距、R²、未知样品反推和图表 | Linear regression, slope, intercept, R², unknown prediction, chart export |
| PCR Master Mix | 样本数、重复数、overage、每管体系和总体系 | Per-reaction and total PCR master mix planning |
| Primer / DNA Helper | GC%、AT%、reverse complement、简易 Tm、primer dilution | GC%, AT%, reverse complement, simple Tm, primer dilution |
| Plate / Lane Map | 96 孔板排版、Gel Lane Map、Blank/Positive/Negative/Marker | 96-well plate planning and gel lane map planning |
| Colony Counter | 传统图像处理 + 人工校正，ROI，overlay PNG，CFU/mL | Traditional image processing with manual review, ROI, overlay PNG, CFU/mL |
| History | 本地历史记录、筛选、详情、重新导出 Excel | Local history, filtering, detail review, Excel re-export |

## Screenshots / 截图

Screenshots are available under `docs/screenshots/`. The current tracked screenshot set is from the v0.7 bilingual UI candidate and can be refreshed for v0.8 before public release.

截图位于 `docs/screenshots/`。当前已跟踪截图来自 v0.7 双语 UI 候选版本，正式公开前可重新生成 v0.8 截图。

Suggested public README screenshots:

- Main window in Chinese / 中文主界面
- Main window in English / 英文主界面
- Colony Counter overlay and ROI / 菌落计数 overlay 与 ROI
- Primer / DNA Helper / 引物与 DNA 辅助工具
- History detail and Excel re-export / 历史详情与重新导出

## Tech Stack / 技术栈

- Python 3.11+ recommended for release validation
- PySide6 for desktop UI
- SQLite for local history
- pandas and openpyxl for data handling and Excel export
- matplotlib for charts
- OpenCV, scikit-image, and scipy for traditional image processing
- pytest for automated tests
- PyInstaller for desktop packaging

## Installation / 安装

Recommended release validation environment: Python 3.11 or Python 3.12.

推荐发布验证环境：Python 3.11 或 Python 3.12。

```bash
git clone <your-repository-url>
cd biolabmate
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt -c constraints.txt
```

On Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt -c constraints.txt
```

For development, testing, and packaging:

```bash
python -m pip install -r requirements-dev.txt -c constraints.txt
```

## Run / 本地运行

```bash
python app.py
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

## Tests / 测试

```bash
python -m pytest
python -m compileall -q src tests app.py
git diff --check
python -m pip check
```

The automated tests validate calculation logic, error handling, database history, Excel export, Colony Counter synthetic-image behavior, ROI and overlay export, Primer / DNA Helper calculations, and bilingual UI smoke behavior. They do not replace visible desktop UI acceptance.

自动测试覆盖计算逻辑、错误处理、数据库历史、Excel 导出、Colony Counter 合成图像行为、ROI 与 overlay 导出、Primer / DNA Helper 计算和双语 UI 烟测。自动测试不能替代真实可见桌面 UI 人工验收。

## Packaging / 打包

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

Detailed notes:

- Windows: `packaging/build_windows.md`
- macOS: `packaging/build_macos.md`
- PyInstaller notes: `packaging/pyinstaller_notes.md`
- Windows validation workflow: `docs/windows_validation.md`

Windows real-machine validation is still pending. The GitHub Actions Windows workflow is prepared but has not been run in this local-only workflow because the project has not been uploaded to GitHub.

Windows 真机验证仍为 pending。GitHub Actions Windows workflow 已准备，但当前项目暂未上传 GitHub，因此还没有运行 Windows CI 或生成 Windows artifact。

## Demo Data / Demo 数据

All files under `demo_data/` are simulated demo assets for testing and teaching workflows:

- `cfu_demo.csv`
- `standard_curve_demo.csv`
- `pcr_demo.csv`
- `colony_counter_demo.png`

`demo_data/` 中所有文件均为模拟数据，仅用于测试、演示和本科实验数据练习，不代表真实实验结果。

## Repository Hygiene / 仓库卫生

Generated or local-only files should not be committed:

- `.venv/`
- `build/`
- `dist/`
- `release_artifacts/`
- local SQLite databases
- Excel export files
- real experiment images or real laboratory data

The `.gitignore` is configured to keep these out of version control.

## Project Boundaries / 项目边界声明

BioLabMate is for learning and portfolio demonstration only.

BioLabMate 仅用于学习和作品集展示。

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

## Portfolio Description / 简历项目描述

中文：

> 开发 BioLabMate，本科生物实验计算与记录桌面应用，基于 Python、PySide6、SQLite、pandas、openpyxl、matplotlib、OpenCV 和 scikit-image，实现 C1V1 稀释、CFU/mL、多平板统计、标准曲线回归、PCR master mix、Primer / DNA 基础检查、96 孔板排版、凝胶电泳 lane map、菌落图像辅助计数、实验历史保存与 Excel 报告导出，并使用 pytest 覆盖核心计算逻辑和关键 UI 行为。

English:

> Built BioLabMate, a local desktop toolkit for undergraduate biology lab calculations and record keeping, using Python, PySide6, SQLite, pandas, openpyxl, matplotlib, OpenCV, and scikit-image. Implemented dilution calculations, CFU/mL statistics, standard curve regression, PCR master mix planning, Primer / DNA helper calculations, 96-well plate and gel lane maps, assisted colony counting, local experiment history, and Excel report export, with pytest coverage for core calculations and key UI behavior.
