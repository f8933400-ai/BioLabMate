# BioLabMate Windows Validation Workflow

This document is the Windows real-machine validation guide for the current BioLabMate branch. Windows packaging is still pending verification until this checklist is completed on an actual Windows machine.

## Recommended Environment

- Windows 10 or Windows 11
- Python 3.11 or Python 3.12, 64-bit
- PowerShell or Command Prompt
- A local checkout of the BioLabMate project

Avoid validating the release from a synced cloud-only path. If possible, place the project in a simple local folder such as `C:\Projects\biolabmate`.

## Create Virtual Environment

From the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If using Command Prompt:

```bat
python -m venv .venv
.venv\Scripts\activate.bat
```

## Install Dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt -c constraints.txt
```

## Run Automated Tests

```powershell
python -m pytest
```

All tests should pass before manual UI validation or packaging.

## Start From Source

```powershell
python app.py
```

Confirm that the desktop window opens and shows:

- Top title: `BioLabMate`
- Left navigation:
  - 配液与稀释
  - 微生物 CFU
  - 标准曲线
  - PCR Master Mix
  - Primer / DNA Helper
  - Plate / Lane Map
  - Colony Counter
  - 实验历史
  - About

## Start With Windows Script

Double-click:

```text
run_windows.bat
```

If `.venv` does not exist, the script should show a message asking the user to install dependencies first.

## Build With PyInstaller

From the project root:

```powershell
pyinstaller --noconfirm packaging\BioLabMate.spec
```

This should create a one-dir package under:

```text
dist\BioLabMate\
```

## Start Packaged App

Run:

```powershell
dist\BioLabMate\BioLabMate.exe
```

The packaged app should open the same desktop UI as the source version.

## CI Validation Without A Windows Computer

If you do not have a Windows computer, push the repository to GitHub and run the `Windows Build` GitHub Actions workflow. The workflow file is:

```text
.github/workflows/windows-build.yml
```

The workflow uses `windows-latest` and Python 3.11 to run:

```powershell
python -m pip install -r requirements-dev.txt -c constraints.txt
python -m pytest
pyinstaller --noconfirm packaging\BioLabMate.spec
```

It then checks that this executable exists:

```text
dist\BioLabMate\BioLabMate.exe
```

If successful, GitHub Actions uploads the one-dir package as an artifact named:

```text
BioLabMate-windows-v0.8.0-dev-ci
```

CI can verify Windows dependency installation, automated tests, PyInstaller packaging, expected output paths, and bundled files. CI cannot replace real manual UI clicking, chart rendering inspection, Excel export inspection, or Windows Defender/SmartScreen behavior checks on a real Windows desktop. Windows manual UI validation remains pending until completed on a real Windows machine.

Current local status: this project has no GitHub remote and is not being uploaded to GitHub yet, so Windows CI and artifact download cannot be run from the current local-only workflow.

## Manual Test Checklist

Complete these checks from the source app and repeat the key checks from the packaged app.

- [ ] Open the app and click every left navigation module.
- [ ] 配液与稀释: enter C1V1 values and calculate.
- [ ] 微生物 CFU: import the simulated demo CSV, calculate CFU/mL, and export results.
- [ ] 标准曲线: import the simulated demo CSV, run regression, generate the chart, and export results.
- [ ] PCR Master Mix: import the simulated demo CSV, calculate per-reaction and total volumes, and confirm negative water volume shows a friendly error.
- [ ] Primer / DNA Helper: calculate GC%, AT%, reverse complement, simple Tm, primer dilution, save history, and export Excel.
- [ ] Plate / Lane Map: generate a 96-well layout, confirm row-major well assignment, and confirm over-capacity layouts show a friendly error.
- [ ] Gel Lane Map mode: generate a lane layout, confirm Marker / Ladder and controls are assigned, and confirm over-capacity layouts show a friendly error.
- [ ] Colony Counter: open a simulated JPG/PNG image, run detection, review mask and overlay previews, apply manual correction, calculate CFU/mL, and export the Colony Counter workbook.
- [ ] Save one experiment record to history.
- [ ] Open the history page and confirm the saved record appears.
- [ ] Select the saved record and confirm input/result details are visible.
- [ ] Use history re-export to create an Excel workbook.
- [ ] Confirm exported Excel files open successfully.
- [ ] Close and reopen the app; confirm the history database still loads.

## Common Issues

### PowerShell Execution Policy

If PowerShell blocks activation of `.venv\Scripts\Activate.ps1`, use one of these options:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Or skip activation and run commands through the virtual environment Python directly:

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe app.py
```

### Paths With Chinese Characters Or Spaces

BioLabMate uses cross-platform resource paths, but Windows packaging tools can still be sensitive to unusual paths. If PyInstaller fails from a path with Chinese characters or spaces, copy the project to a simple folder such as:

```text
C:\Projects\biolabmate
```

Then recreate `.venv` and rebuild.

### Windows Defender Warning Or False Positive

Unsigned PyInstaller executables can trigger Windows Defender or SmartScreen warnings. For local validation, allow the app only if it was built from your own local source checkout. Do not distribute a production build without normal security review and signing decisions.

### Cleaning `dist` And `build`

If a build behaves strangely, close the app, delete these generated folders, and rebuild:

```powershell
rmdir /s /q build
rmdir /s /q dist
pyinstaller --noconfirm packaging\BioLabMate.spec
```

Do not commit `build` or `dist` to Git.

### Confirm `demo_data` Is Bundled

The packaged app must include simulated demo CSV files. After building, confirm this folder exists:

```text
dist\BioLabMate\_internal\demo_data
```

Then verify CFU, standard curve, PCR demo CSV imports, and the Colony Counter demo image from inside the packaged app.

## Completion Criteria

Windows validation is complete when:

- `python -m pytest` passes on Windows.
- `python app.py` opens the UI on Windows.
- `run_windows.bat` opens the UI.
- `pyinstaller --noconfirm packaging\BioLabMate.spec` succeeds.
- `dist\BioLabMate\BioLabMate.exe` opens the UI.
- Manual checks for dilution, CFU demo, standard curve demo, PCR demo, Primer / DNA Helper, Plate / Lane Map generation, Gel Lane Map generation, Colony Counter synthetic-image workflow, history save, and history Excel re-export pass.
