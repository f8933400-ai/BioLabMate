# macOS Packaging

BioLabMate is designed to be packaged with PyInstaller on macOS.

## Recommended Steps

1. Install Python 3.11 or newer.
2. Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

3. Install development and packaging dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt -c constraints.txt
```

4. Run tests:

```bash
python -m pytest
```

5. Build the app bundle:

```bash
pyinstaller --noconfirm --windowed --name BioLabMate --add-data "demo_data:demo_data" app.py
```

The generated app bundle will be under `dist/BioLabMate.app`.

Alternative one-dir build:

```bash
pyinstaller --noconfirm packaging/BioLabMate.spec
```

## Notes

- Use the colon form in `--add-data` on macOS.
- Keep `demo_data` bundled; the app uses it for simulated CSV imports.
- `matplotlib.backends.backend_agg` is included as a hidden import in the spec for chart generation.
- If macOS Gatekeeper blocks the app during local testing, right-click the app and choose Open.
- SQLite history is saved in `~/Library/Application Support/BioLabMate` by default.
