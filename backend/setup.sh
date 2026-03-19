#!/bin/bash
# Setup script for AgroX Backend
# Run this script to set up the Flask backend with all dependencies

echo "🚀 AgroX Backend Setup"
echo "====================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 is not installed. Please install Python3 first."
    exit 1
fi

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "✅ Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Initialize database
echo "🗄️  Initializing database..."
python3 -c "
from app import create_app
app = create_app()
with app.app_context():
    print('Database initialized successfully!')
"

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cp .env.example .env
    echo "⚠️  Please update .env with your email configuration"
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Update .env file with your email configuration"
echo "2. Run: python3 app.py"
echo "3. Flask server will start on http://localhost:5000"
echo ""
echo "API Documentation:"
echo "- Register Waitlist: POST /api/waitlist/register"
echo "- Check Status:      GET /api/waitlist/check/<email>"
echo "- Waitlist Stats:    GET /api/waitlist/stats"
echo "- Register User:     POST /api/auth/register (after launch)"
echo "- Login:             POST /api/auth/login"
