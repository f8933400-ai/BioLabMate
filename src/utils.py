"""Shared utilities for BioLabMate."""

from __future__ import annotations

from pathlib import Path
import os
import sys

from src.i18n import tr


APP_NAME = "BioLabMate"

DISCLAIMER = (
    "BioLabMate is for learning, portfolio demonstration, and undergraduate lab data practice only. "
    "Demo data are simulated. It does not replace official laboratory SOPs, GMP systems, LIMS systems, "
    "or authorized review. Results must be checked by a person before use."
)


def project_root() -> Path:
    """Return the project root, compatible with a PyInstaller bundle."""

    if hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)  # type: ignore[attr-defined]
    return Path(__file__).resolve().parents[1]


def resource_path(relative_path: str | os.PathLike[str]) -> Path:
    """Resolve a bundled resource path."""

    return project_root() / Path(relative_path)


def get_user_data_dir(app_name: str = APP_NAME) -> Path:
    """Return a platform-appropriate local data directory."""

    override = os.environ.get("BIOLABMATE_DATA_DIR")
    if override:
        return Path(override).expanduser()

    if sys.platform.startswith("win"):
        base = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA") or str(Path.home())
        return Path(base) / app_name
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / app_name
    return Path.home() / ".local" / "share" / app_name


def ensure_directory(path: str | os.PathLike[str]) -> Path:
    directory = Path(path)
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def friendly_float(text: str, field_name: str, language: str | None = None) -> float:
    try:
        return float(str(text).strip())
    except ValueError as exc:
        message = tr("utils.error.invalid_number", language).format(field=field_name)
        raise ValueError(message) from exc


def timestamp_for_filename(value: str) -> str:
    safe = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in value.strip())
    return safe or "experiment"
