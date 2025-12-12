# Quick Start Script for FinDocExtract

echo "🚀 FinDocExtract Setup"
echo "====================="
echo ""

# Check Python version
python_version=$(python3 --version 2>&1 | grep -oP '\d+\.\d+')
echo "✓ Python version: $python_version"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo ""
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo ""
echo "📥 Installing dependencies..."
pip install -q -r requirements.txt
echo "✓ Dependencies installed"

# Check if .env exists
if [ ! -f ".env" ]; then
    echo ""
    echo "⚙️  Creating .env file..."
    cp .env.example .env
    echo "✓ .env file created from template"
    echo ""
    echo "⚠️  IMPORTANT: Please edit .env and add your AGENTIC_API_KEY"
    echo ""
else
    echo "✓ .env file exists"
fi

# Initialize database
echo ""
echo "🗄️  Initializing database..."
python3 << EOF
import asyncio
from app.core.database import init_db

async def setup():
    await init_db()
    print("✓ Database initialized")

asyncio.run(setup())
EOF

echo ""
echo "✅ Setup complete!"
echo ""
echo "To start the server:"
echo "  source venv/bin/activate"
echo "  python -m uvicorn app.main:app --reload --port 8000"
echo ""
echo "Then visit:"
echo "  Frontend: http://localhost:8000/static/index.html"
echo "  API Docs: http://localhost:8000/docs"
echo ""
