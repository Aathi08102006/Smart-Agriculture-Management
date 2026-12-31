@echo off
cd /d "%~dp0"

docker info >nul 2>&1
if errorlevel 1 exit /b 1

docker compose -f compose.deploy.yml pull
if errorlevel 1 exit /b 1

docker compose -f compose.deploy.yml up -d --no-build