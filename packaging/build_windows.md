# Windows Packaging

BioLabMate is designed to be packaged with PyInstaller on Windows.

For the full Windows real-machine validation workflow, see `docs/windows_validation.md`.

## Recommended Steps

1. Install Python 3.11 or newer.
2. Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

3. Install development and packaging dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt -c constraints.txt
```

4. Run tests:

```powershell
python -m pytest
```

5. Build the executable:

```powershell
pyinstaller --noconfirm --windowed --name BioLabMate --add-data "demo_data;demo_data" app.py
```

The generated executable will be under `dist\BioLabMate\`.

Alternative one-dir build:

```powershell
pyinstaller --noconfirm packaging\BioLabMate.spec
```

## Notes

- Use the semicolon form in `--add-data` on Windows.
- If using the spec build, run it from the project root: `pyinstaller --noconfirm packaging\BioLabMate.spec`.
- The expected packaged launcher is `dist\BioLabMate\BioLabMate.exe`.
- Keep `demo_data` bundled; the app uses it for simulated CSV imports.
- `matplotlib.backends.backend_agg` is included as a hidden import in the spec for chart generation.
- SQLite history is saved in the user's local app data directory by default.
- If PyInstaller fails from a path with Chinese characters or spaces, retry from a simple path such as `C:\Projects\biolabmate`.
- Do not package real experimental or personal data with the app.
