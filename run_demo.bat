@echo off
REM ZAST-Guard reviewer demo. Double-click this file. Your browser opens at http://localhost:8501
REM Needs: Ollama running with llama3.2 (see DEMO_GUIDE.md). Close this window to stop the demo.
cd /d "%~dp0"
python -m streamlit run demo\app.py --server.port 8501 --browser.gatherUsageStats false --theme.base light --theme.primaryColor "#1F4458"
pause
