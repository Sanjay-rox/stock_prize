@echo off
echo ============================================
echo Stock Predictor Setup Script (Windows)
echo ============================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed. Please install Python 3.8 or higher.
    pause
    exit /b 1
)

echo [OK] Python found

:: Create virtual environment
echo.
echo Creating virtual environment...
python -m venv venv

if errorlevel 1 (
    echo [ERROR] Failed to create virtual environment
    pause
    exit /b 1
)

echo [OK] Virtual environment created

:: Activate virtual environment
echo.
echo Activating virtual environment...
call venv\Scripts\activate.bat

:: Upgrade pip
echo.
echo Upgrading pip...
python -m pip install --upgrade pip

:: Install requirements
echo.
echo Installing dependencies...
pip install -r requirements.txt

if errorlevel 1 (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)

echo [OK] Dependencies installed successfully

:: Create data directory
echo.
echo Creating data directory...
if not exist data mkdir data

:: Create sample CSV
echo.
echo Creating sample stock data...
(
echo Date,Open,High,Low,Close,Volume
echo 2024-01-01,150.00,155.00,148.00,153.00,1000000
echo 2024-01-02,153.00,157.00,152.00,156.00,1100000
echo 2024-01-03,156.00,160.00,154.00,158.00,1200000
echo 2024-01-04,158.00,162.00,157.00,161.00,1150000
echo 2024-01-05,161.00,165.00,159.00,163.00,1300000
echo 2024-01-08,163.00,168.00,162.00,166.00,1250000
echo 2024-01-09,166.00,170.00,165.00,168.00,1400000
echo 2024-01-10,168.00,172.00,167.00,170.00,1350000
echo 2024-01-11,170.00,174.00,169.00,172.00,1450000
echo 2024-01-12,172.00,176.00,171.00,174.00,1500000
) > data\sample_stock_data.csv

echo [OK] Sample data created at data\sample_stock_data.csv

:: Check if Docker is installed
echo.
docker --version >nul 2>&1
if errorlevel 1 (
    echo [WARNING] Docker not found (optional for deployment^)
) else (
    echo [OK] Docker found
)

:: Setup complete
echo.
echo ============================================
echo [OK] Setup Complete!
echo ============================================
echo.
echo To get started:
echo.
echo 1. Activate the virtual environment:
echo    venv\Scripts\activate
echo.
echo 2. Run the Flask app:
echo    python app.py
echo.
echo 3. Or run the standalone predictor:
echo    python predict.py --file data\sample_stock_data.csv --predict-days 5
echo.
echo 4. Or use Docker:
echo    docker-compose up --build
echo.
echo 5. Access the web interface at:
echo    http://localhost:5000
echo.
echo ============================================
echo.
pause