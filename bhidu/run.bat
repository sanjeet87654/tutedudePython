@echo off
REM ============================================================
REM  Bhidu voice assistant launcher (Windows)
REM  Pehli baar chalane par yeh venv banakar dependencies install
REM  karega, phir Bhidu start karega.
REM ============================================================

cd /d "%~dp0"

IF NOT EXIST ".venv\Scripts\python.exe" (
    echo [Bhidu] Pehli baar setup ho raha hai...
    python -m venv .venv
    call .venv\Scripts\activate.bat
    python -m pip install --upgrade pip
    pip install -r requirements.txt
) ELSE (
    call .venv\Scripts\activate.bat
)

echo [Bhidu] Start ho raha hai...
python main.py %*
pause
