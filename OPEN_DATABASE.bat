@echo off
setlocal
cd /d "%~dp0"
set "DBFILE=%~dp0db.sqlite3"
for %%I in ("%ProgramFiles%\DB Browser for SQLite\DB Browser for SQLite.exe" "%ProgramFiles%\DB Browser for SQLite\sqlitebrowser.exe" "%ProgramFiles(x86)%\DB Browser for SQLite\DB Browser for SQLite.exe") do (
  if exist "%%~I" (
    start "" "%%~I" "%DBFILE%"
    exit /b 0
  )
)
where sqlitebrowser.exe >nul 2>nul
if not errorlevel 1 (
  start "" sqlitebrowser.exe "%DBFILE%"
  exit /b 0
)
echo DB Browser for SQLite was not found on this computer.
echo Motorcorp's database is already included at:
echo %DBFILE%
echo.
echo Install DB Browser for SQLite to inspect tables and run the SQL script.
echo MongoDB Compass cannot open SQLite database files.
pause
