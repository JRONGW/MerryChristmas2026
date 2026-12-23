@echo off
cd /d "%~dp0"
echo Open http://localhost:8000 in your browser. Keep this window open.
where py >nul 2>&1
if errorlevel 1 (
  python -m http.server 8000
) else (
  py -m http.server 8000
)
pause
