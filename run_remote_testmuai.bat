@echo off
REM Run tests in parallel on TestMu AI remote platform (2+ browser/OS combos)
REM Make sure to set TESTMUAI_USERNAME and TESTMUAI_ACCESS_KEY in .env or environment variables
echo ========================================
echo  Selenium 101 - TestMu AI Parallel Run
echo ========================================
set EXECUTION_MODE=remote
pytest tests -v -s -n 2 --tb=short --html=report_testmuai.html
pause
