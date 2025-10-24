# Excel AI Agent

An intelligent agent that understands natural language and performs data analysis on Excel files.

## Features

- **Natural Language Processing**: Understands user queries in plain English
- **Voice Input**: Real-time voice input with WebSocket support
- **Excel Analysis**: Automatically selects and analyzes relevant Excel files
- **Code Generation**: Generates Python pandas code for data analysis
- **Data Traceability**: Tracks data lineage from source files to results
- **Web Interface**: Modern React frontend with TypeScript

## Architecture

- **Backend**: Flask + Flask-SocketIO
- **Frontend**: React with TypeScript
- **AI Services**: OpenAI GPT-4 and Whisper
- **Data Processing**: pandas, openpyxl

## Setup

### Backend Setup

1. Install Python dependencies:
```bash
cd backend
pip install -r requirements.txt
```

2. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your OpenAI API key
```

3. Run the backend:
```bash
python app.py
```

### Frontend Setup

1. Install Node.js dependencies:
```bash
cd frontend
npm install
```

2. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your API URLs
```

3. Run the frontend:
```bash
npm start
```

## Usage

1. Upload Excel files to the knowledge base
2. Ask questions in natural language or use voice input
3. The system will automatically:
   - Select relevant files
   - Generate analysis code
   - Execute the analysis
   - Show results with data traceability

## API Endpoints

- `GET /api/files` - List available Excel files
- `POST /api/upload` - Upload Excel files
- `POST /api/query` - Process natural language queries
- `POST /api/execute` - Execute analysis code
- `GET /api/results/<task_id>` - Get analysis results
- `GET /api/trace/<task_id>` - Get data lineage trace

## WebSocket Events

- `start_recording` - Begin voice recording
- `stop_recording` - Stop voice recording and transcribe
- `audio_chunk` - Stream audio data
- `transcription_complete` - Receive transcription results

