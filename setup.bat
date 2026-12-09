@echo off
setlocal
cd /d "%~dp0"
if not exist "venv\Scripts\python.exe" python -m venv venv
if errorlevel 1 goto failed
call "venv\Scripts\activate.bat"
python -m pip install --no-cache-dir -r requirements.txt
if errorlevel 1 goto failed
if exist "task3_captioning\setup_model.py" (
    python task3_captioning/setup_model.py
    if errorlevel 1 goto failed
)
if exist "task5_face_recognition\download_models.py" (
    python task5_face_recognition/download_models.py
    if errorlevel 1 goto failed
)
echo Setup complete. Run launch.bat and select a published project.
pause
exit /b 0
:failed
echo Setup stopped. Review the error above before trying again.
pause
exit /b 1
