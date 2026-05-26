# BioLabMate

BioLabMate 是一个面向本科生物实验课程的本地桌面应用，用于辅助常见湿实验计算、数据整理、实验记录保存和 Excel 报告导出。项目仅用于学习、作品集展示和本科实验数据练习，不替代正式实验室 SOP、GMP 系统、LIMS 系统或授权实验复核。

当前开发版本：v0.8.0-dev Colony Counter real-photo workflow preparation + Primer / DNA Helper。上一阶段本地候选版本：v0.7.0-dev bilingual release candidate。稳定基线版本：v0.1.0 MVP。

## 功能列表

- 配液与稀释计算器
  - C1V1 = C2V2 稀释计算
  - 质量、摩尔浓度、分子量基础换算
  - 连续梯度稀释计算
  - 负体积、0 体积和无效浓度校验
- 微生物 CFU 计算器
  - CFU/mL 自动计算
  - 多平板平均值、SD、CV
  - 低菌落数和高菌落数 warning
  - demo CSV 导入和结果导出
- 标准曲线分析器
  - 标准品浓度与吸光度线性回归
  - 输出斜率、截距、R²
  - 根据未知样品吸光度反推浓度
  - 生成和导出标准曲线图
- PCR Master Mix 计算器（v0.2.0-dev）
  - 样本数、重复数、反应体积和 overage 计算
  - 每管组分与 water 体积计算
  - 总体系量计算
- Primer / DNA Helper（v0.8.0-dev）
  - forward primer / reverse primer 基础检查
  - 自动清理空格和换行，并校验 A/T/G/C/N
  - sequence length、GC%、AT%、reverse complement 和简易 Tm
  - primer pair warning：GC% 范围、Tm 差异、长度范围和 N 碱基提示
  - primer stock / working concentration 稀释计算
  - 纯本地计算，不调用在线 BLAST，不做自动 primer design
- Plate / Lane Map（v0.3.0-dev / v0.4.0-dev）
  - 96 孔板 A-H 行、1-12 列排版
  - 样本重复孔与 Blank / Positive Control / Negative Control 排版
  - 超过 96 孔容量时友好报错
  - Gel Lane Map MVP：Marker / Ladder、Positive Control、Negative Control、样本 lane 自动分配
  - 支持 expected_size_bp 和 notes 字段
  - 超过 lane 容量时友好报错
- Colony Counter（v0.6.0-dev）
  - JPG/PNG 菌落图片辅助计数
  - 默认快速计数入口：导入图片后自动识别并更新计数/CFU 摘要
  - 高级图像处理参数和人工校正放在二级设置页
  - grayscale、blur、Otsu/adaptive/manual threshold、polarity、connected components/regionprops
  - min_area、max_area、min_circularity 过滤和可选 watershed
  - glare/artifact 面积比例与图像质量 warning
  - 人工删除 colony_id、人工新增数量和 corrected_count
  - 基于 auto_count 或 corrected_count 计算 CFU/mL
  - v0.8.0-dev：支持导出 overlay PNG，保存自动识别候选菌落的编号标注图
  - v0.8.0-dev：高级设置中支持 `Full image`、`Auto plate mask` 和 `Manual rectangle` ROI，减少背景、标签和边缘阴影干扰
- 中英文界面切换（v0.7.0-dev 起，v0.8.0-dev 扩展）
  - 默认中文界面
  - 主窗口顶部可切换 `中文` / `English`
  - 已覆盖 MainWindow、About、Dilution、CFU、Standard Curve、PCR Master Mix、Primer / DNA Helper、Plate / Lane Map、Colony Counter 快速流程和 History
  - 切换语言不会清空当前输入、已生成结果、History 筛选或选中记录
  - 科学字段和 Excel sheet 名保持稳定，便于复核和重新导出
  - 切换语言不会清空用户当前输入
- 实验记录与 Excel 导出
  - SQLite 本地历史记录
  - 按实验类型筛选历史记录
  - 历史详情按实验信息、输入数据、计算结果、备注和附件路径分区展示
  - 支持从选中的历史记录重新导出 Excel
  - Excel 导出包含 `Experiment_Info`、`Input_Data`、`Calculation_Result`、`Notes`

## v0.6.0-dev 开发说明

`v0.6.0-dev` 分支新增 Colony Counter 菌落图像计数助手。v0.1.0 tag 不移动，仍代表已经完成 macOS 本地源码运行、打包版运行和人工 UI 测试的 MVP 基线。

Colony Counter 第一版只使用传统图像处理和人工校正，不训练模型，也不引入本地 AI 小模型。它支持伪影提示，但不会尝试恢复被反光、水珠或遮挡影响的菌落；最终计数必须人工复核。Windows 验证仍为 pending。

当前项目没有配置 GitHub remote，且暂时不上传 GitHub，因此 GitHub Actions Windows CI 和 Windows artifact 下载暂时无法执行。Windows 真实人工验证也仍为 pending。

## v0.7.0-dev 发布候选说明

`v0.7.0-dev` 是双语 UI 发布候选准备分支，目标是在不改变核心计算逻辑、数据库结构和 Excel 导出结构的前提下增加中文/English 语言选项。中文仍是默认界面；英文用于作品集展示、海外申请和面试讲解。

当前双语覆盖包括 MainWindow 导航、About、Dilution、CFU、Standard Curve、PCR Master Mix、Plate / Lane Map、Colony Counter 快速计数流程和 History。语言切换会在原页面上更新可见标签，不会重建页面或清空当前输入。History 页面会保留实验类型筛选、选中记录、详情内容和重新导出能力。科学字段如 `CFU/mL`、`SD`、`CV`、`sample_id`、`dilution_factor`、`plated_volume_ml`、`slope`、`intercept`、`R²`、`absorbance`、`concentration`、`C1V1 = C2V2`、`PCR`、`master mix`、`buffer`、`dNTP`、`primer`、`polymerase`、`template`、`water`、`overage`、`uL`、`well`、`lane`、`role`、`replicate`、`Blank`、`Positive Control`、`Negative Control`、`Marker / Ladder`、`expected_size_bp`、`OD600`、`colony_id`、`auto_count`、`corrected_count` 保持稳定，历史记录和 Excel sheet 名不随界面语言改写。详细计划见 `docs/roadmap_v0.7.0.md`，发布候选说明见 `docs/release_notes_v0.7.0-dev.md`。

## v0.8.0-dev 开发说明

`v0.8.0-dev` 聚焦 Colony Counter 的真实图片体验优化。第一批小功能是在不改变核心计数算法的前提下，为快速计数流程增加 `导出 overlay PNG` / `Export Overlay PNG` 按钮，学生可以保存带编号的候选菌落标注图用于报告和人工复核。高级设置中新增 ROI 控制：`Full image`、`Auto plate mask` 和 `Manual rectangle`，其中 Manual rectangle 使用 `x`、`y`、`width`、`height` 数字输入实现第一版裁剪辅助。

同一开发阶段还新增 Primer / DNA Helper，作为 PCR Master Mix 的自然补充，用于本科分子生物学练习中的基础 primer 检查、reverse complement、GC%、AT%、简易 Tm 和 primer 稀释计算。该模块不调用在线 BLAST，不做自动 primer design，不替代正式实验室 SOP 或专业软件复核，并已接入中英文界面、History 保存和 Excel 导出。

v0.8 仍不训练或集成本地 AI 模型；高级阈值、polarity、watershed、area/circularity 等参数继续保留在 `高级设置` / `Advanced Settings` 中。真实图片、反光、水珠、低对比度、拥挤和粘连菌落仍需要人工复核。详细计划见 `docs/roadmap_v0.8.0.md`，拍照与验收建议见 `docs/colony_counter_image_guidelines.md`。

## 安装方法

发布目标版本为 Python 3.11 或 Python 3.12。当前开发机器没有 `python3.11` 或 `python3.12` 命令，因此本轮本机验证使用 Python 3.14.4；正式发布前仍需在 Python 3.11/3.12 的 Windows 与 macOS 环境重新验证。

```bash
cd biolabmate
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt -c constraints.txt
```

如果你的 macOS 或 Linux 环境没有 `python` 命令，请把上面的 `python` 换成 `python3`。

Windows PowerShell 激活虚拟环境：

```powershell
.\.venv\Scripts\Activate.ps1
```

开发、测试或打包时安装开发依赖：

```bash
python -m pip install -r requirements-dev.txt -c constraints.txt
```

## 本地运行

```bash
python app.py
```

应用本地运行，不依赖云服务，也不需要用户部署服务器。SQLite 数据库默认保存在用户本地应用数据目录；测试时可用 `BIOLABMATE_DATA_DIR` 指定其他目录。

## 如何打开 UI 测试

`pytest` 只验证计算逻辑和部分导出逻辑，不代表桌面窗口已经完成了人工验收。发布前请至少实际打开一次 PySide6 桌面窗口。

1. 源码运行：

```bash
python app.py
```

2. macOS 双击启动：

双击 `run_macos.command`。如果 macOS 提示没有执行权限，先在项目目录运行：

```bash
chmod +x run_macos.command
```

3. 打包后运行：

```bash
dist/BioLabMate/BioLabMate
```

如果生成的是 `.app`，也可以双击 `dist/BioLabMate.app`。人工测试步骤见 `docs/manual_ui_test.md`。

当前 `dist/BioLabMate/BioLabMate` 已在 macOS 上从 v0.8.0-dev 当前源码重新构建并通过启动烟测。注意：如果之后继续修改源码，演示前需要重新运行 PyInstaller 打包，确保 `dist/BioLabMate/BioLabMate` 与源码一致。

v0.8.0-dev 本地交付包：

```text
release_artifacts/BioLabMate-v0.8.0-dev-macos.zip
release_artifacts/BioLabMate-v0.8.0-dev-macos.zip.sha256
```

SHA-256：

```text
1d121c14c07222a5aa7eac3d8307ea0631c9924c1b3faa68ea7c3d24e2493f4a
```

v0.7.0-dev 本地交付包：

```text
release_artifacts/BioLabMate-v0.7.0-dev-macos.zip
release_artifacts/BioLabMate-v0.7.0-dev-macos.zip.sha256
```

可视化验收清单见 `docs/manual_ui_acceptance_v0.7.0-dev.md`，自动截图见 `docs/screenshots/v0.7.0-dev/`。

## 测试方法

```bash
python -m pytest
```

测试覆盖 C1V1 稀释、无效体积/浓度、serial dilution 非法步数、CFU/mL、非整数菌落数、多平板统计、标准曲线线性回归、R²、未知样品浓度反推、范围外 warning、PCR master mix 计算、PCR 负 water 体积校验、Primer / DNA GC%、AT%、reverse complement、简易 Tm、primer pair warning、primer 稀释、96 孔板排版、Gel Lane Map 排版、Colony Counter 合成图像识别、人工校正、伪影质量提示、ROI 模式、overlay PNG 导出、SQLite 历史记录、历史筛选后重新导出、Excel 导出，以及双语界面切换、MainWindow 中文/英文启动、9 个页面切换、Dilution/CFU/Standard Curve/PCR/Primer-DNA/Plate-Lane Map/History 页面输入保留、筛选保留、结果重渲染、英文错误提示和共享数字校验英文 fallback。

发布前建议同时运行：

```bash
python -m compileall src app.py
python -c "import app; from src.ui.main_window import MainWindow; print('import ok')"
```

## Windows 打包

打包前请安装开发依赖：

```powershell
python -m pip install -r requirements-dev.txt -c constraints.txt
```

```powershell
pyinstaller --noconfirm --windowed --name BioLabMate --add-data "demo_data;demo_data" app.py
```

更多说明见 `packaging/build_windows.md`。

## Windows 验证状态

Windows 打包与人工 UI 验收仍需在真实 Windows 机器上完成。请按 [docs/windows_validation.md](docs/windows_validation.md) 执行源码启动、`run_windows.bat`、PyInstaller 打包、`dist\BioLabMate\BioLabMate.exe` 启动和人工功能检查。

如果暂时没有 Windows 电脑，可以在项目上传 GitHub 并配置 remote 后运行 `Windows Build` GitHub Actions workflow。该 CI 会在 `windows-latest` 上安装依赖、运行 `pytest`、执行 PyInstaller 打包，并上传 Windows artifact。当前项目暂不上传 GitHub，因此 Windows CI 和 artifact 下载暂时无法执行。CI 不能替代真实 Windows 桌面人工点击测试，因此 Windows manual UI validation 仍为 pending。

## macOS 打包

打包前请安装开发依赖：

```bash
python -m pip install -r requirements-dev.txt -c constraints.txt
```

```bash
pyinstaller --noconfirm --windowed --name BioLabMate --add-data "demo_data:demo_data" app.py
```

更多说明见 `packaging/build_macos.md`。

也可以从项目根目录使用 one-dir spec：

```bash
pyinstaller --noconfirm packaging/BioLabMate.spec
```

## Demo 数据说明

`demo_data/cfu_demo.csv`、`demo_data/standard_curve_demo.csv`、`demo_data/pcr_demo.csv` 和 `demo_data/colony_counter_demo.png` 均为模拟数据，仅用于界面演示、测试和本科实验数据练习。请勿把 demo 数据当作真实实验结果。

## 项目边界声明

- 本项目仅用于学习和作品集展示。
- demo 数据均为模拟数据。
- 本项目不替代正式实验室 SOP、GMP、LIMS 或授权复核。
- 计算结果需要人工检查。

## License / 许可证

This project is released under the MIT License. See [LICENSE](LICENSE).

本项目使用 MIT 许可证开源。详见 [LICENSE](LICENSE)。

## 当前 MVP 限制

- 未实现认证、权限管理、审计追踪、电子签名或 LIMS 工作流。
- 仅保存本地 SQLite 历史记录；没有云同步。
- 图表与 Excel 导出用于课程练习和作品集展示，不用于正式放行记录。
- 打包命令需在真实 Windows/macOS 机器上分别验证。
- Windows 打包与人工 UI 验收仍需在真实 Windows 机器上完成。

## 简历项目描述

中文：

> 开发 BioLabMate，本科生物实验计算与记录桌面应用，基于 Python、PySide6、SQLite、pandas、openpyxl、matplotlib、OpenCV 和 scikit-image，实现 C1V1 稀释、CFU/mL、多平板统计、标准曲线回归、PCR master mix、Primer / DNA 基础检查、96 孔板排版、凝胶电泳 lane map 和菌落图像辅助计数、实验历史保存与 Excel 报告导出，并使用 pytest 覆盖核心计算逻辑。

English:

> Built BioLabMate, a local desktop toolkit for undergraduate biology lab calculation and record keeping. Implemented dilution calculation, CFU/mL analysis, multi-plate statistics, standard curve regression, PCR master mix planning, Primer / DNA sequence helper calculations, 96-well plate mapping, gel electrophoresis lane mapping, assisted colony image counting, SQLite experiment history, and Excel report export using Python, PySide6, pandas, openpyxl, matplotlib, OpenCV, scikit-image, and pytest.
