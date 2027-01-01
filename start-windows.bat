@echo off
setlocal
cd /d "%~dp0"
where python >nul 2>nul || (echo Install Python 3.10+ and add it to PATH. & pause & exit /b 1)
if not exist ".venv\Scripts\python.exe" (
  python -m venv .venv || (pause & exit /b 1)
  ".venv\Scripts\python.exe" -m pip install -e . || (pause & exit /b 1)
)
echo Open http://127.0.0.1:8765 after the words "LocaleProof running".
".venv\Scripts\python.exe" -m localeproof serve --port 8765
pause
