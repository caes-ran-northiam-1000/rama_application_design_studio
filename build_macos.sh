#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON="${STUDIO_PYTHON:-$ROOT_DIR/.venv/bin/python}"

if [[ "$(uname -s)" != "Darwin" ]]; then
  echo "Build the macOS app on macOS so PyInstaller can create a native .app bundle." >&2
  exit 1
fi
if [[ ! -x "$PYTHON" ]]; then
  echo "Python environment not found at $PYTHON. Create .venv and install requirements-build.txt first." >&2
  exit 1
fi
if ! command -v iconutil >/dev/null 2>&1; then
  echo "macOS iconutil is required to create the .icns file." >&2
  exit 1
fi

cd "$ROOT_DIR"
"$PYTHON" -m pip install -r requirements-build.txt

ICONSET_DIR="$ROOT_DIR/build/app_icon.iconset"
ICON_FILE="$ROOT_DIR/assets/brand/app_icon.icns"
rm -rf "$ICONSET_DIR"
"$PYTHON" "$ROOT_DIR/tools/create_app_icon.py" "$ICONSET_DIR"
iconutil --convert icns --output "$ICON_FILE" "$ICONSET_DIR"

APP_NAME="$($PYTHON -c 'from application_design_brief_studio.config import APP_NAME; print(APP_NAME)')"
"$PYTHON" -m PyInstaller \
  --noconfirm \
  --clean \
  --windowed \
  --name "$APP_NAME" \
  --icon "$ICON_FILE" \
  --osx-bundle-identifier "com.rama.applicationdesignbriefstudio" \
  --target-architecture arm64 \
  --add-data "$ROOT_DIR/assets/brand/app_icon.svg:assets/brand" \
  --distpath "$ROOT_DIR/dist" \
  --workpath "$ROOT_DIR/build/pyinstaller" \
  "$ROOT_DIR/main.py"

echo "Built: $ROOT_DIR/dist/$APP_NAME.app"
