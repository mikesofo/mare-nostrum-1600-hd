@echo off
cd /d "%~dp0"
py -3 -c "" >nul 2>&1
if not errorlevel 1 (
  py -3 "app\start.py"
  goto :eof
)
python -c "import sys; sys.exit(sys.version_info[0] < 3)" >nul 2>&1
if not errorlevel 1 (
  python "app\start.py"
  goto :eof
)
rem No Python: open the game file directly.
start "" "%~dp0index.html"
