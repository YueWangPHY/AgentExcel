#!/bin/bash

# Excel AI Agent Backend Startup Script

echo "🚀 Starting Excel AI Agent Backend..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed. Please install pip3."
    exit 1
fi

# Navigate to backend directory
cd backend

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing Python dependencies..."
pip install -r requirements.txt

# Check if .env file exists
if [ ! -f "../.env" ]; then
    echo "⚠️  .env file not found. Creating template..."
    cat > ../.env << EOF
OPENAI_API_KEY=your_openai_api_key_here
FLASK_SECRET_KEY=your_secret_key_here
KNOWLEDGE_BASE_PATH=./knowledge_base
EOF
    echo "📝 Please edit .env file with your OpenAI API key before running the backend."
    exit 1
fi

# Check if OpenAI API key is set
if grep -q "your_openai_api_key_here" ../.env; then
    echo "⚠️  Please set your OpenAI API key in the .env file."
    exit 1
fi

# Create knowledge base directory if it doesn't exist
mkdir -p ../knowledge_base

echo "✅ Backend setup complete!"
echo "🌐 Starting Flask server on http://localhost:5000"
echo "📊 Excel AI Agent is ready!"

# Start the Flask application
python app.py

