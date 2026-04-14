@echo off
chcp 65001 >nul

echo [1/4] Checking for Python 3.12...
py -3.12 --version >nul 2>&1
if errorlevel 1 goto NO_PYTHON

if not exist ".env" goto NO_ENV

if not exist "venv\Scripts\python.exe" goto CREATE_VENV

echo [2/4] Verifying virtual environment version...
venv\Scripts\python -c "import sys; exit(0 if sys.version_info[:2] == (3, 12) else 1)" >nul 2>&1
if errorlevel 1 (
    echo [!] venv is wrong version. Recreating...
    rmdir /s /q venv
    goto CREATE_VENV
)
echo [OK] Virtual environment is correct.
goto INSTALL

:CREATE_VENV
echo [2/4] Creating virtual environment (Python 3.12)...
py -3.12 -m venv venv
if errorlevel 1 (
    echo [ERROR] Failed to create virtual environment.
    pause
    exit /b 1
)

:INSTALL
echo [3/4] Installing dependencies...
venv\Scripts\python -m pip install -r requirements.txt

echo [4/4] Starting bot...
venv\Scripts\python bot_production.py
pause
exit /b

:NO_PYTHON
echo [ERROR] Python 3.12 not found! Please install it.
pause
exit /b 1

:NO_ENV
echo [!] Creating .env from template...
copy .env.example .env
echo [!] Please EDIT the .env file and restart.
pause
exit /b 1
