#!/bin/bash

echo "============================================"
echo "Stock Predictor Setup Script"
echo "============================================"
echo ""

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}✗ Python 3 is not installed. Please install Python 3.8 or higher.${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Python 3 found${NC}"

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${RED}✗ Failed to create virtual environment${NC}"
    exit 1
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Dependencies installed successfully${NC}"
else
    echo -e "${RED}✗ Failed to install dependencies${NC}"
    exit 1
fi

# Create data directory
echo ""
echo "Creating data directory..."
mkdir -p data

# Create sample CSV
echo ""
echo "Creating sample stock data..."
cat > data/sample_stock_data.csv << EOF
Date,Open,High,Low,Close,Volume
2024-01-01,150.00,155.00,148.00,153.00,1000000
2024-01-02,153.00,157.00,152.00,156.00,1100000
2024-01-03,156.00,160.00,154.00,158.00,1200000
2024-01-04,158.00,162.00,157.00,161.00,1150000
2024-01-05,161.00,165.00,159.00,163.00,1300000
2024-01-08,163.00,168.00,162.00,166.00,1250000
2024-01-09,166.00,170.00,165.00,168.00,1400000
2024-01-10,168.00,172.00,167.00,170.00,1350000
2024-01-11,170.00,174.00,169.00,172.00,1450000
2024-01-12,172.00,176.00,171.00,174.00,1500000
EOF

echo -e "${GREEN}✓ Sample data created at data/sample_stock_data.csv${NC}"

# Check if Docker is installed
echo ""
if command -v docker &> /dev/null; then
    echo -e "${GREEN}✓ Docker found${NC}"
    
    if command -v docker-compose &> /dev/null; then
        echo -e "${GREEN}✓ Docker Compose found${NC}"
    else
        echo -e "${RED}✗ Docker Compose not found${NC}"
    fi
else
    echo -e "${RED}✗ Docker not found (optional for deployment)${NC}"
fi

# Setup complete
echo ""
echo "============================================"
echo -e "${GREEN}✓ Setup Complete!${NC}"
echo "============================================"
echo ""
echo "To get started:"
echo ""
echo "1. Activate the virtual environment:"
echo "   source venv/bin/activate"
echo ""
echo "2. Run the Flask app:"
echo "   python app.py"
echo ""
echo "3. Or run the standalone predictor:"
echo "   python predict.py --file data/sample_stock_data.csv --predict-days 5"
echo ""
echo "4. Or use Docker:"
echo "   docker-compose up --build"
echo ""
echo "5. Access the web interface at:"
echo "   http://localhost:5000"
echo ""
echo "============================================"