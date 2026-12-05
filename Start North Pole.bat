@echo off
REM Double-click this file to start North Pole Connect.
cd /d "%~dp0"
cls
echo.
echo    North Pole Connect
echo    ---------------------------------------------
echo.

where docker >nul 2>&1
if errorlevel 1 (
  echo    [X] Docker is not installed yet.
  echo.
  echo    Docker is the free program that runs this app.
  echo      1. Go to: https://www.docker.com/products/docker-desktop/
  echo      2. Download it, install it, and open it once.
  echo      3. Wait for the whale icon to stop animating.
  echo      4. Then double-click this file again.
  echo.
  pause
  exit /b 1
)

docker info >nul 2>&1
if errorlevel 1 (
  echo    [..] Docker is installed but not running.
  echo.
  echo    Open Docker Desktop, wait for the whale icon to settle,
  echo    then double-click this file again.
  echo.
  pause
  exit /b 1
)

set PORT=8080
if exist .env for /f "tokens=2 delims==" %%a in ('findstr /b PORT= .env') do set PORT=%%a

echo    Starting up. The first time takes a minute or two -
echo    after that it is only a few seconds.
echo.
docker compose up -d --build
if errorlevel 1 (
  echo.
  echo    [X] Something went wrong above.
  pause
  exit /b 1
)

echo.
echo    Waiting for the elves...
timeout /t 12 /nobreak >nul
echo.
echo    [OK] Ready!  Open this on any device in your house:
echo.
echo           http://localhost:%PORT%
echo.
echo    It keeps running in the background, even after you close this.
echo    To stop it, double-click "Stop North Pole".
echo.
start http://localhost:%PORT%
pause
