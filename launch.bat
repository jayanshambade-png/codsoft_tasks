@echo off
setlocal EnableDelayedExpansion
cd /d "%~dp0"
if not exist "venv\Scripts\activate.bat" (
    echo Python environment missing. Run setup.bat first.
    pause
    exit /b 1
)
call "venv\Scripts\activate.bat"
set HF_HUB_OFFLINE=1
set TRANSFORMERS_OFFLINE=1
set HF_HUB_DISABLE_TELEMETRY=1
set STREAMLIT_BROWSER_GATHER_USAGE_STATS=false
:menu
cd /d "%~dp0"
cls
echo.
echo   CODSOFT PROJECTS
echo.
echo   1  PageTurner Books
echo   2  Minimax Tic-Tac-Toe
echo   3  VisionCaption Studio
echo   4  CineMatch
echo   5  VisionID
echo   Q  Quit
echo.
set "choice="
set "task="
set /p choice=Enter task number (1-5): 
if /i "!choice!"=="Q" exit /b 0
if "!choice!"=="1" set "task=task1_chatbot"
if "!choice!"=="2" set "task=task2_tictactoe"
if "!choice!"=="3" set "task=task3_captioning"
if "!choice!"=="4" set "task=task4_recommender"
if "!choice!"=="5" set "task=task5_face_recognition"
if not defined task goto menu
if not exist "%~dp0!task!\app.py" (
    echo This project is scheduled for a later release. See README.md.
    pause
    goto menu
)
cd /d "%~dp0!task!"
python -m streamlit run app.py
pause
goto menu
