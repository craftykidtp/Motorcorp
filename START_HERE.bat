@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title MOTORCORP - Local Application

echo =====================================================
echo                 MOTORCORP
echo     ENGINEERING - HERITAGE - OWNERSHIP
echo =====================================================
echo.

set "PYTHON_EXE=%~dp0.venv\Scripts\python.exe"

rem First try the Windows environment bundled with the uploaded project.
if exist "%PYTHON_EXE%" (
  "%PYTHON_EXE%" -c "import django; import PIL" >nul 2>nul
  if not errorlevel 1 goto :environment_ready
  echo Bundled Python environment is not compatible with this computer.
  set "PYTHON_EXE="
  if exist "%~dp0.venv" rmdir /s /q "%~dp0.venv"
)

rem If the bundled environment cannot run, create a local one using installed Python.
where py >nul 2>nul
if not errorlevel 1 (
  echo Creating a local Python environment...
  py -m venv .venv
  if errorlevel 1 goto :environment_failed
) else (
  where python >nul 2>nul
  if errorlevel 1 goto :python_missing
  echo Creating a local Python environment...
  python -m venv .venv
  if errorlevel 1 goto :environment_failed
)
set "PYTHON_EXE=%~dp0.venv\Scripts\python.exe"

:environment_ready
"%PYTHON_EXE%" -c "import django; import PIL" >nul 2>nul
if errorlevel 1 (
  echo Installing required packages. An internet connection may be needed...
  "%PYTHON_EXE%" -m pip install -r requirements.txt
  if errorlevel 1 goto :environment_failed
)

echo.
echo [1/5] Applying database migrations...
"%PYTHON_EXE%" manage.py migrate --noinput
if errorlevel 1 goto :application_failed

echo.
echo [2/5] Seeding the motorcycle, component, service and pricing catalogues...
"%PYTHON_EXE%" manage.py seed_motorcorp
if errorlevel 1 goto :application_failed

echo.
echo [3/5] Preparing synthetic demonstration records...
"%PYTHON_EXE%" manage.py seed_motorcorp_demo
if errorlevel 1 goto :application_failed

echo.
echo [4/5] Checking Django configuration...
"%PYTHON_EXE%" manage.py check
if errorlevel 1 goto :application_failed

echo.
echo [5/5] Confirming the administrator account...
"%PYTHON_EXE%" manage.py create_motorcorp_admin
if errorlevel 1 goto :application_failed

echo.
echo =====================================================
echo MOTORCORP IS READY
echo Website: http://127.0.0.1:8000/
echo Admin username: admin
echo Demo customer: rider.demo
echo Workshop staff: workshop.demo
echo =====================================================
echo Keep this window open while using Motorcorp.
echo Press Ctrl+C in this window to stop the server.
start "" "http://127.0.0.1:8000/"
"%PYTHON_EXE%" manage.py runserver 127.0.0.1:8000
pause
exit /b 0

:python_missing
echo Python was not found. Install Python 3.13 or later, then run this file again.
echo The included environment could not use its original Python installation.
pause
exit /b 1

:environment_failed
echo Python environment setup failed. Read the error above.
echo If package installation is required, check the internet connection.
pause
exit /b 1

:application_failed
echo Motorcorp could not complete its setup. Read the error above and send a screenshot for diagnosis.
pause
exit /b 1
