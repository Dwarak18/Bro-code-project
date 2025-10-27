#!/bin/bash

# Quick Start Setup Script for Vulnerability Detection System

set -e

echo "🚀 Local AI Vulnerability Detection System - Quick Start"
echo "=========================================================="
echo ""

# Check Python version
echo "✓ Checking Python version..."
python --version

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "✓ Creating virtual environment..."
    python -m venv venv
fi

# Activate virtual environment
echo "✓ Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "✓ Installing dependencies..."
pip install -q -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "✓ Creating .env file..."
    cp .env.example .env
fi

# Create logs directory
mkdir -p logs

echo ""
echo "📦 Next Steps:"
echo "=============="
echo ""
echo "1. Start Qdrant vector database:"
echo "   docker run -p 6333:6333 -p 6334:6334 qdrant/qdrant"
echo ""
echo "2. Initialize training data (in another terminal):"
echo "   cd data"
echo "   python init_qdrant.py"
echo ""
echo "3. Start the API server:"
echo "   cd api"
echo "   python main.py"
echo ""
echo "4. Visit API documentation:"
echo "   http://localhost:8000/docs"
echo ""
echo "✅ Setup complete!"
