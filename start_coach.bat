@echo off
REM ============================================================
REM  M17 - Communication Coach, on its own.
REM
REM  This module's services only (PORTS.txt: API 8117, web 5217).
REM  It reads M11 and M13 when they are up; every upstream is optional.
REM  The backend's venv is Python 3.11.
REM
REM  Usage:  start_coach.bat          launch M17
REM          start_coach.bat -Check   verify prerequisites only
REM ============================================================

cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\launch.ps1" -Only m17 -Title "M17 - Communication Coach" %*
