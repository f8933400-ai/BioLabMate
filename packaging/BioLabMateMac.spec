# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller macOS .app spec for BioLabMate.

This spec is used by packaging/build_macos_dmg.py. The existing
packaging/BioLabMate.spec remains the cross-platform one-dir spec used by CI.
"""

import os
from pathlib import Path


project_root = Path(SPECPATH).resolve().parent
matplotlib_cache_dir = project_root / "build" / "matplotlib-cache"
matplotlib_cache_dir.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(matplotlib_cache_dir))

icon_path = os.environ.get("BIOLABMATE_ICON")
datas = [(str(project_root / "demo_data"), "demo_data")]
hiddenimports = ["matplotlib.backends.backend_agg"]

a = Analysis(
    [str(project_root / "app.py")],
    pathex=[str(project_root)],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="BioLabMate",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="BioLabMate",
)

app = BUNDLE(
    coll,
    name="BioLabMate.app",
    icon=icon_path,
    bundle_identifier="org.biolabmate.desktop",
    info_plist={
        "CFBundleName": "BioLabMate",
        "CFBundleDisplayName": "BioLabMate",
        "CFBundleShortVersionString": "0.8.0-dev",
        "CFBundleVersion": "0.8.0-dev",
        "NSHighResolutionCapable": True,
        "NSRequiresAquaSystemAppearance": False,
    },
)
