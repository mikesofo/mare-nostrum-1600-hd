#!/usr/bin/env bash
# Builds dist/Mare_Nostrum_1600-<version>-Windows-Mac.zip (game + oil + double-click launchers).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
PK="$ROOT/packaging/portable"
VER="$(grep -m1 -o 'VERSION: "[^"]*"' "$ROOT/index.html" | cut -d'"' -f2)"
STAGE="$ROOT/build/portable/Mare Nostrum 1600"
OUT="$ROOT/dist/Mare_Nostrum_1600-$VER-Windows-Mac.zip"
rm -rf "$ROOT/build/portable" "$OUT"; mkdir -p "$STAGE/app" "$ROOT/dist"
cp "$ROOT/index.html" "$ROOT/LICENSE" "$ROOT/docs/OFL-EBGaramond.txt" "$STAGE/"
cp -r "$ROOT/oil" "$STAGE/"
cp "$PK/Play (Windows).bat" "$PK/Play (Mac).command" "$PK/README.txt" "$STAGE/"
cp "$PK/start.py" "$ROOT/packaging/appimage/mn1600-server.py" "$STAGE/app/"
chmod +x "$STAGE/Play (Mac).command"
(cd "$ROOT/build/portable" && zip -q -r "$OUT" "Mare Nostrum 1600")
echo "built ${OUT#"$ROOT/"}"
