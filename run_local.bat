@echo off
REM Run tests locally on Chrome
echo ========================================
echo  Selenium 101 - Local Test Run
echo ========================================
set EXECUTION_MODE=local
pytest tests -v -s --tb=short
pause
