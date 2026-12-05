@echo off
cd /d "%~dp0"
cls
echo.
echo    Stopping North Pole Connect...
docker compose down
echo.
echo    [OK] Stopped. Nothing has been deleted -
echo         everything is safe in the "data" folder.
echo.
pause
