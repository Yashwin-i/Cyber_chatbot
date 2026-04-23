@echo off
title CyberSec AI Chatbot
color 0A

echo.
echo  ================================
echo   CyberSec AI Assistant Launcher
echo  ================================
echo.

:: Step 1 - Go to the correct folder (CHANGE THIS if your folder is elsewhere)
cd /d "%USERPROFILE%\Desktop\cyber-chatbot"

:: Step 2 - Activate virtual environment
echo [1/3] Activating virtual environment...
call venv\Scripts\activate

:: Step 3 - Check Ollama is running
echo [2/3] Checking Ollama...
curl -s http://localhost:11434 > nul 2>&1
if %errorlevel% neq 0 (
    echo  Ollama not running. Starting it now...
    start "" ollama serve
    timeout /t 4 /nobreak > nul
) else (
    echo  Ollama is already running!
)

:: Step 4 - Launch the chatbot
echo [3/3] Launching CyberSec AI...
echo.
echo  Opening in your browser at http://localhost:8501
echo  To stop: press Ctrl+C in this window
echo.
streamlit run app.py

pause
