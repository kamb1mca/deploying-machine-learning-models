@echo off
REM Windows File Chat - Quick Launch Script
REM
REM This script provides an easy way to launch the Windows File Chat application

echo.
echo ====================================================================
echo   Windows File Chat - Quick Launch
echo ====================================================================
echo.

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo Virtual environment not found. Creating one...
    python -m venv venv
    if errorlevel 1 (
        echo Error: Failed to create virtual environment
        echo Please ensure Python 3.8+ is installed
        pause
        exit /b 1
    )
    echo Virtual environment created successfully!
    echo.
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Check if requirements are installed
python -c "import sentence_transformers" 2>nul
if errorlevel 1 (
    echo.
    echo Dependencies not found. Installing...
    echo This may take a few minutes on first run...
    echo.
    pip install -r requirements-minimal.txt
    pip install git+https://github.com/huggingface/transformers@v4.56.0-Embedding-Gemma-preview
    echo.
    echo Dependencies installed successfully!
    echo.
)

REM Launch the application
echo Launching Windows File Chat...
echo.
python src\main.py %*

REM Deactivate virtual environment
deactivate

echo.
pause
