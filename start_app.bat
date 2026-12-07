@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
    echo First run: setting up, this takes a few minutes...
    py -3.12 -m venv .venv || python -m venv .venv
    .venv\Scripts\python.exe -m pip install -r requirements.txt || goto :failed
)
.venv\Scripts\python.exe -m streamlit run app.py --server.address localhost --browser.gatherUsageStats false
goto :eof

:failed
echo Setup failed. Check your internet connection, delete the .venv folder and try again.
pause
