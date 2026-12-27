@echo off
setlocal
set "NYC_PY=%NYC_PYTHON%"
if not defined NYC_PY if exist "%~dp0runtime\venv\Scripts\python.exe" set "NYC_PY=%~dp0runtime\venv\Scripts\python.exe"
if not defined NYC_PY if exist "%~dp0..\.venv\Scripts\python.exe" set "NYC_PY=%~dp0..\.venv\Scripts\python.exe"
if not defined NYC_PY set "NYC_PY=python.exe"
set PYTHONDONTWRITEBYTECODE=1
set PYTHONUTF8=1
"%NYC_PY%" -B -X utf8 "%~dp0studio\project.py" %*
exit /b %ERRORLEVEL%
