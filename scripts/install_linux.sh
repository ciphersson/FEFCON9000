#!/usr/bin/env bash
# FEFCON9000 v0.1.0-alpha - Cross-Platform Linux User-Space Installer (Zero Root Required)
# Author: Frank Forrester (http://frankforrester.com)
# GitHub: https://github.com/ciphersson | FEF9: https://github.com/ciphersson/FEF9
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BIN_SRC="$ROOT/dist/linux/fefcon9000-linux"
PREFIX="${PREFIX:-$HOME/.local}"
BIN_DIR="$PREFIX/bin"
SHARE_DIR="$PREFIX/share/fefcon9000"
APP_DIR="$PREFIX/share/applications"
ICON_DIR="$PREFIX/share/icons/hicolor/256x256/apps"
MIME_DIR="$PREFIX/share/mime/packages"

if [[ ! -f "$BIN_SRC" ]]; then
    echo "Binary not found at $BIN_SRC. Run scripts/build_linux.sh first."
    exit 1
fi

mkdir -p "$BIN_DIR" "$SHARE_DIR" "$APP_DIR" "$ICON_DIR" "$MIME_DIR"
install -m 755 "$BIN_SRC" "$BIN_DIR/fefcon9000"
cp -f "$ROOT/README.md" "$ROOT/LICENSE" "$SHARE_DIR/" 2>/dev/null || true
cp -f "$ROOT/docs/FEFCON9000_Technical_Report.pdf" "$SHARE_DIR/" 2>/dev/null || true
cp -f "$ROOT/assets/fefcon9000.ico" "$SHARE_DIR/" 2>/dev/null || true

cat > "$APP_DIR/fefcon9000.desktop" <<EOF
[Desktop Entry]
Name=FEFCON9000
Comment=Experimental Unified Container & AI/LLM Compression Tool (100% Pure FEF9)
Exec=$BIN_DIR/fefcon9000 gui
Terminal=false
Type=Application
Categories=Utility;Archiving;Compression;
EOF

cat > "$MIME_DIR/fefcon9000.xml" <<'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<mime-info xmlns="http://www.freedesktop.org/standards/shared-mime-info">
  <mime-type type="application/x-fefcon9000">
    <comment>FEFCON9000 Archive</comment>
    <glob pattern="*.feff"/>
    <glob pattern="*.fefAI"/>
    <glob pattern="*.fefM"/>
    <glob pattern="*.fefV"/>
    <glob pattern="*.fefI"/>
    <glob pattern="*.fefD"/>
    <glob pattern="*.fefX"/>
  </mime-type>
</mime-info>
EOF

command -v update-mime-database >/dev/null 2>&1 && update-mime-database "$PREFIX/share/mime" || true
command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database "$APP_DIR" || true

echo "FEFCON9000 v0.1.0-alpha installed to $BIN_DIR/fefcon9000"
echo "Make sure $BIN_DIR is in your PATH. Run: fefcon9000 help"
