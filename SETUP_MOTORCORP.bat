@echo off
setlocal
cd /d "%~dp0"
echo Motorcorp uses the included db.sqlite3 file beside manage.py.
echo The main launcher performs migrations, seeds demo data and starts the local server.
echo.
call "%~dp0START_HERE.bat"
