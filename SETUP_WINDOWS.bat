@echo off
setlocal
cd /d "%~dp0"
python --version
if errorlevel 1 goto failed
if not exist ".venv\Scripts\python.exe" python -m venv .venv
if errorlevel 1 goto failed
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto failed
.venv\Scripts\python.exe manage.py migrate
if errorlevel 1 goto failed
choice /C YN /N /M "Load labelled demonstration products? [Y/N]: "
if errorlevel 2 goto admin
.venv\Scripts\python.exe manage.py seed_demo
if errorlevel 1 goto failed
:admin
.venv\Scripts\python.exe manage.py shell -c "from django.contrib.auth import get_user_model; import sys; sys.exit(0 if get_user_model().objects.filter(is_superuser=True).exists() else 1)"
if not errorlevel 1 goto ready
.venv\Scripts\python.exe manage.py createsuperuser
if errorlevel 1 goto failed
:ready
echo Setup complete. Run START_WINDOWS.bat next.
pause
exit /b 0
:failed
echo Setup stopped. Read the error above before continuing.
pause
exit /b 1
