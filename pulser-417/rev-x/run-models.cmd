@echo off
setlocal
set "VENV=%LOCALAPPDATA%\PP417\venv"
if not exist "%VENV%\Scripts\python.exe" (
    py -3 -m venv "%VENV%"
    if errorlevel 1 exit /b 1
)
set "PY=%VENV%\Scripts\python.exe"
"%PY%" -c "import numpy, PIL" >nul 2>&1
if errorlevel 1 (
    for %%A in (%*) do if /I "%%~A"=="--offline" (
        echo Missing Python dependencies. Run once without --offline.
        exit /b 1
    )
    "%PY%" -m pip install --disable-pip-version-check numpy pillow
    if errorlevel 1 exit /b 1
)
"%PY%" -u "%~dp0spice\run_models.py" %*
exit /b %errorlevel%
