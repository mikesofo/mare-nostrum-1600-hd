#!/bin/bash
cd "$(dirname "$0")" || exit 1
PY="$(command -v python3)"
# /usr/bin/python3 is only a placeholder until the Apple command line tools are installed.
if [ "$PY" = "/usr/bin/python3" ] && ! xcode-select -p >/dev/null 2>&1; then PY=""; fi
if [ -n "$PY" ]; then exec "$PY" app/start.py; fi
# No Python: open the game file directly (Chrome or Firefox if installed).
open -a "Google Chrome" index.html 2>/dev/null || open -a "Firefox" index.html 2>/dev/null || open index.html
