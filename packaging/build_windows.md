# Windows Packaging

BioLabMate is designed to be packaged with PyInstaller on Windows.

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
- Keep `demo_data` bundled; the app uses it for simulated CSV imports.
- `matplotlib.backends.backend_agg` is included as a hidden import in the spec for chart generation.
- SQLite history is saved in the user's local app data directory by default.
- Do not package real experimental or personal data with the app.
