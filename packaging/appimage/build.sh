#!/usr/bin/env bash
# Builds dist/Mare_Nostrum_1600_HD-<version>-x86_64.AppImage from index.html + oil/.
# usage: packaging/appimage/build.sh [path to appimagetool]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
PK="$ROOT/packaging/appimage"
TOOL="${1:-${APPIMAGETOOL:-appimagetool}}"
VER="$(grep -m1 -o 'VERSION: "[^"]*"' "$ROOT/index.html" | cut -d'"' -f2)"
APPDIR="$ROOT/build/AppDir"
rm -rf "$APPDIR"; mkdir -p "$APPDIR/usr/bin" "$APPDIR/usr/share/mare-nostrum-1600-hd" "$ROOT/dist"
cp "$PK/AppRun" "$APPDIR/AppRun"
cp "$PK/mn1600-server.py" "$APPDIR/usr/bin/"
cp "$PK/mare-nostrum-1600.desktop" "$PK/mare-nostrum-1600.png" "$APPDIR/"
cp "$ROOT/index.html" "$ROOT/LICENSE" "$ROOT/docs/OFL-EBGaramond.txt" "$APPDIR/usr/share/mare-nostrum-1600-hd/"
cp -r "$ROOT/oil" "$APPDIR/usr/share/mare-nostrum-1600-hd/"
cp "$PK/mare-nostrum-1600.png" "$APPDIR/.DirIcon"
ARCH=x86_64 "$TOOL" --no-appstream "$APPDIR" "$ROOT/dist/Mare_Nostrum_1600_HD-$VER-x86_64.AppImage"
echo "built dist/Mare_Nostrum_1600_HD-$VER-x86_64.AppImage"
