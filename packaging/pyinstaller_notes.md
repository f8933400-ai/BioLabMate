# PyInstaller Notes

## Example Commands

Install packaging dependencies first:

```bash
python -m pip install -r requirements-dev.txt -c constraints.txt
```

Windows:

```powershell
pyinstaller --noconfirm --windowed --name BioLabMate --add-data "demo_data;demo_data" app.py
```

For the complete Windows validation checklist, see `docs/windows_validation.md`.

macOS:

```bash
pyinstaller --noconfirm --windowed --name BioLabMate --add-data "demo_data:demo_data" app.py
```

One-dir spec from project root:

```bash
pyinstaller --noconfirm packaging/BioLabMate.spec
```

## Resource Paths

The app uses `src.utils.resource_path()` so bundled resources work both during normal development and from a PyInstaller bundle.

## Data and Hidden Imports

- `demo_data` must be included with `--add-data`.
- `packaging/BioLabMate.spec` includes `matplotlib.backends.backend_agg` as a hidden import for PNG chart generation.
- PyInstaller hooks should collect PySide6, pandas, openpyxl, and matplotlib dependencies, but final builds still need manual launch tests on Windows and macOS.
- In sandboxed macOS environments, set writable cache directories if PyInstaller or matplotlib cannot write to the user home directory:

```bash
PYINSTALLER_CONFIG_DIR=/private/tmp/biolabmate_pyinstaller \
MPLCONFIGDIR=/private/tmp/biolabmate_mpl \
pyinstaller packaging/BioLabMate.spec
```

## Local Data

By default, the SQLite database is stored in a user-local app data directory:

- Windows: `%LOCALAPPDATA%\BioLabMate`
- macOS: `~/Library/Application Support/BioLabMate`
- Linux or other Unix-like systems: `~/.local/share/BioLabMate`

Set `BIOLABMATE_DATA_DIR` to override this location during testing.

## Current MVP Limitations

- BioLabMate does not implement authentication, audit trails, electronic signatures, or LIMS workflow control.
- The app is intended for simulated undergraduate practice data only.
