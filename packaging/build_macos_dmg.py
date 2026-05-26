"""Build a macOS drag-to-Applications DMG for BioLabMate.

The DMG is intentionally unsigned and unnotarized. It is suitable for local
portfolio demos and manual testing, not for broad production distribution.
"""

from __future__ import annotations

import hashlib
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


APP_NAME = "BioLabMate"
VERSION = "v0.8.0-dev"
VOLUME_NAME = "BioLabMate"
DMG_NAME = f"BioLabMate-{VERSION}-macos.dmg"

ROOT = Path(__file__).resolve().parents[1]
BUILD_DIR = ROOT / "build"
DIST_DIR = ROOT / "dist"
ASSET_DIR = BUILD_DIR / "dmg_assets"
STAGING_DIR = BUILD_DIR / "dmg_staging"
MOUNT_DIR = BUILD_DIR / "dmg_mount"
RELEASE_DIR = ROOT / "release_artifacts"


def run(command: list[str], *, env: dict[str, str] | None = None) -> None:
    print("$", " ".join(command))
    subprocess.run(command, cwd=ROOT, check=True, env=env)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/Supplemental/Helvetica.ttc",
    ]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    return ImageFont.load_default()


def draw_centered(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    text: str,
    font_obj: ImageFont.ImageFont,
    fill: tuple[int, int, int],
) -> None:
    x, y = xy
    bbox = draw.textbbox((0, 0), text, font=font_obj)
    width = bbox[2] - bbox[0]
    draw.text((x - width // 2, y), text, font=font_obj, fill=fill)


def make_icon(icon_path: Path) -> None:
    iconset = ASSET_DIR / f"{APP_NAME}.iconset"
    if iconset.exists():
        shutil.rmtree(iconset)
    iconset.mkdir(parents=True, exist_ok=True)

    base = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    draw = ImageDraw.Draw(base)
    draw.rounded_rectangle((84, 84, 940, 940), radius=210, fill=(26, 84, 158, 255))
    draw.rounded_rectangle((120, 120, 904, 904), radius=180, outline=(124, 220, 255, 255), width=18)
    draw.ellipse((224, 230, 800, 806), fill=(11, 34, 74, 255), outline=(190, 238, 255, 255), width=12)

    # Simple lab-inspired helix mark.
    for i in range(9):
        y = 300 + i * 52
        x1 = 330 + (i % 2) * 95
        x2 = 700 - (i % 2) * 95
        draw.line((x1, y, x2, y + 24), fill=(125, 236, 255, 255), width=14)
    draw.arc((310, 258, 714, 766), 95, 265, fill=(255, 255, 255, 255), width=18)
    draw.arc((310, 258, 714, 766), -85, 85, fill=(255, 218, 97, 255), width=18)

    title_font = font(130, bold=True)
    draw_centered(draw, (512, 792), "BLM", title_font, (255, 255, 255))

    sizes = [16, 32, 64, 128, 256, 512]
    for size in sizes:
        resized = base.resize((size, size), Image.Resampling.LANCZOS)
        resized.save(iconset / f"icon_{size}x{size}.png")
        if size <= 512:
            retina = base.resize((size * 2, size * 2), Image.Resampling.LANCZOS)
            retina.save(iconset / f"icon_{size}x{size}@2x.png")

    run(["iconutil", "-c", "icns", str(iconset), "-o", str(icon_path)])


def make_background(background_path: Path) -> None:
    width, height = 720, 420
    image = Image.new("RGB", (width, height), (246, 249, 252))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((28, 28, width - 28, height - 28), radius=22, fill=(255, 255, 255), outline=(214, 224, 235), width=2)
    draw.rectangle((28, 28, width - 28, 78), fill=(235, 243, 253))
    draw.line((28, 78, width - 28, 78), fill=(214, 224, 235), width=2)

    title = font(26, bold=True)
    body = font(17)
    small = font(13)
    draw_centered(draw, (width // 2, 42), "BioLabMate", title, (24, 50, 87))
    draw_centered(draw, (width // 2, 94), "拖动到 Applications 即可安装", body, (35, 55, 85))
    draw_centered(draw, (width // 2, 121), "Drag BioLabMate to Applications to install", body, (78, 94, 116))

    # App card.
    draw.rounded_rectangle((112, 178, 268, 314), radius=20, fill=(245, 249, 255), outline=(193, 211, 236), width=2)
    draw.rounded_rectangle((154, 202, 226, 274), radius=18, fill=(26, 84, 158), outline=(124, 220, 255), width=3)
    draw.text((169, 224), "BLM", font=font(21, bold=True), fill=(255, 255, 255))
    draw_centered(draw, (190, 286), "BioLabMate.app", small, (24, 50, 87))

    # Arrow.
    draw.line((305, 246, 414, 246), fill=(76, 124, 191), width=8)
    draw.polygon([(414, 246), (388, 226), (388, 266)], fill=(76, 124, 191))

    # Applications card.
    draw.rounded_rectangle((452, 178, 608, 314), radius=20, fill=(245, 249, 255), outline=(193, 211, 236), width=2)
    draw.rounded_rectangle((500, 214, 560, 274), radius=10, fill=(73, 144, 226), outline=(126, 192, 255), width=3)
    draw.polygon([(500, 226), (560, 226), (548, 204), (512, 204)], fill=(120, 181, 245))
    draw_centered(draw, (530, 286), "Applications", small, (24, 50, 87))

    draw_centered(draw, (width // 2, 344), "Local biology lab toolkit · 本地本科实验工具箱", small, (93, 111, 136))
    draw_centered(draw, (width // 2, 366), "For learning and portfolio demos; results require human review.", small, (116, 132, 154))
    image.save(background_path)


def build_app(icon_path: Path) -> Path:
    spec_path = ROOT / "packaging" / "BioLabMateMac.spec"
    app_path = DIST_DIR / f"{APP_NAME}.app"
    if app_path.exists():
        shutil.rmtree(app_path)

    env = os.environ.copy()
    env["BIOLABMATE_ICON"] = str(icon_path)
    run([sys.executable, "-m", "PyInstaller", "--noconfirm", str(spec_path)], env=env)
    if not app_path.exists():
        raise FileNotFoundError(f"Expected app bundle was not created: {app_path}")
    return app_path


def prepare_staging(app_path: Path, background_path: Path) -> None:
    if STAGING_DIR.exists():
        shutil.rmtree(STAGING_DIR)
    STAGING_DIR.mkdir(parents=True)
    shutil.copytree(app_path, STAGING_DIR / app_path.name, symlinks=True)
    os.symlink("/Applications", STAGING_DIR / "Applications")
    background_dir = STAGING_DIR / ".background"
    background_dir.mkdir()
    shutil.copy2(background_path, background_dir / "background.png")


def set_dmg_finder_view() -> None:
    mount_path = str(MOUNT_DIR)
    background_posix = str(MOUNT_DIR / ".background" / "background.png")
    script = f'''
tell application "Finder"
  set dmgFolder to POSIX file "{mount_path}" as alias
  set backgroundImage to POSIX file "{background_posix}" as alias
  open dmgFolder
  delay 1
  set dmgWindow to container window of dmgFolder
  set current view of dmgWindow to icon view
  set toolbar visible of dmgWindow to false
  set statusbar visible of dmgWindow to false
  set bounds of dmgWindow to {{100, 100, 820, 520}}
  set theViewOptions to the icon view options of dmgWindow
  set arrangement of theViewOptions to not arranged
  set icon size of theViewOptions to 96
  set background picture of theViewOptions to backgroundImage
  set position of item "{APP_NAME}.app" of dmgFolder to {{190, 250}}
  set position of item "Applications" of dmgFolder to {{530, 250}}
  update dmgFolder without registering applications
  delay 1
  close dmgWindow
end tell
'''
    run(["osascript", "-e", script])


def make_dmg() -> Path:
    RELEASE_DIR.mkdir(exist_ok=True)
    temp_dmg = BUILD_DIR / f"{APP_NAME}-{VERSION}-temp.dmg"
    final_dmg = RELEASE_DIR / DMG_NAME
    if temp_dmg.exists():
        temp_dmg.unlink()
    if final_dmg.exists():
        final_dmg.unlink()
    if MOUNT_DIR.exists():
        shutil.rmtree(MOUNT_DIR)
    MOUNT_DIR.mkdir(parents=True)

    run([
        "hdiutil",
        "create",
        "-volname",
        VOLUME_NAME,
        "-srcfolder",
        str(STAGING_DIR),
        "-fs",
        "HFS+",
        "-ov",
        "-format",
        "UDRW",
        str(temp_dmg),
    ])
    run(["hdiutil", "attach", str(temp_dmg), "-readwrite", "-noverify", "-noautoopen", "-mountpoint", str(MOUNT_DIR)])
    try:
        try:
            set_dmg_finder_view()
        except subprocess.CalledProcessError as exc:
            print(f"Warning: Finder DMG layout customization failed: {exc}")
        run(["sync"])
    finally:
        run(["hdiutil", "detach", str(MOUNT_DIR)])

    run([
        "hdiutil",
        "convert",
        str(temp_dmg),
        "-format",
        "UDZO",
        "-imagekey",
        "zlib-level=9",
        "-o",
        str(final_dmg),
    ])
    temp_dmg.unlink(missing_ok=True)
    return final_dmg


def write_checksum(path: Path) -> Path:
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    checksum_path = path.with_suffix(path.suffix + ".sha256")
    checksum_path.write_text(f"{digest}  {path.name}\n", encoding="utf-8")
    return checksum_path


def main() -> None:
    if platform.system() != "Darwin":
        raise SystemExit("This DMG build script must be run on macOS.")

    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    icon_path = ASSET_DIR / f"{APP_NAME}.icns"
    background_path = ASSET_DIR / "dmg_background.png"

    make_icon(icon_path)
    make_background(background_path)
    app_path = build_app(icon_path)
    prepare_staging(app_path, background_path)
    dmg_path = make_dmg()
    checksum_path = write_checksum(dmg_path)

    print("\nBuild complete:")
    print(f"  App: {app_path}")
    print(f"  DMG: {dmg_path}")
    print(f"  SHA-256: {checksum_path}")


if __name__ == "__main__":
    main()
