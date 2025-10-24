from flask_socketio import emit, join_room, leave_room
import openai
import base64
import io
import json
from typing import Dict, Any
import threading
import time

class VoiceHandler:
    def __init__(self, openai_api_key: str):
        self.client = openai.OpenAI(api_key=openai_api_key)
        self.audio_buffers = {}  # Store audio buffers per session
        self.transcription_results = {}  # Store transcription results
    
    def register_socket_handlers(self, socketio):
        """Register WebSocket event handlers"""
        
        @socketio.on('connect')
        def handle_connect():
            print(f"Client connected: {request.sid}")
            emit('connected', {'status': 'success'})
        
        @socketio.on('disconnect')
        def handle_disconnect():
            print(f"Client disconnected: {request.sid}")
            # Clean up audio buffer for this session
            if request.sid in self.audio_buffers:
                del self.audio_buffers[request.sid]
            if request.sid in self.transcription_results:
                del self.transcription_results[request.sid]
        
        @socketio.on('start_recording')
        def handle_start_recording(data):
            """Handle start of voice recording"""
            session_id = request.sid
            self.audio_buffers[session_id] = []
            self.transcription_results[session_id] = {
                'is_recording': True,
                'transcription': '',
                'confidence': 0.0,
                'timestamp': time.time()
            }
            
            emit('recording_started', {
                'session_id': session_id,
                'status': 'success'
            })
        
        @socketio.on('stop_recording')
        def handle_stop_recording(data):
            """Handle stop of voice recording and process audio"""
            session_id = request.sid
            
            if session_id not in self.audio_buffers:
                emit('error', {'message': 'No recording session found'})
                return
            
            # Process the accumulated audio
            self._process_audio(session_id)
        
        @socketio.on('audio_chunk')
        def handle_audio_chunk(data):
            """Handle incoming audio chunks"""
            session_id = request.sid
            
            if session_id not in self.audio_buffers:
                emit('error', {'message': 'No active recording session'})
                return
            
            # Store audio chunk
            audio_data = data.get('audio_data')
            if audio_data:
                self.audio_buffers[session_id].append(audio_data)
                
                # Send acknowledgment
                emit('audio_received', {
                    'chunk_id': len(self.audio_buffers[session_id]),
                    'status': 'success'
                })
        
        @socketio.on('get_transcription')
        def handle_get_transcription(data):
            """Get current transcription result"""
            session_id = request.sid
            
            if session_id in self.transcription_results:
                result = self.transcription_results[session_id]
                emit('transcription_result', result)
            else:
                emit('error', {'message': 'No transcription available'})
    
    def _process_audio(self, session_id: str):
        """Process accumulated audio and transcribe"""
        try:
            if session_id not in self.audio_buffers or not self.audio_buffers[session_id]:
                emit('error', {'message': 'No audio data to process'})
                return
            
            # Combine all audio chunks
            combined_audio = b''.join(self.audio_buffers[session_id])
            
            # Convert to base64 for OpenAI API
            audio_base64 = base64.b64encode(combined_audio).decode('utf-8')
            
            # Transcribe using OpenAI Whisper
            transcription_result = self._transcribe_audio(audio_base64)
            
            # Update transcription results
            self.transcription_results[session_id].update({
                'is_recording': False,
                'transcription': transcription_result['text'],
                'confidence': transcription_result.get('confidence', 0.0),
                'timestamp': time.time()
            })
            
            # Emit transcription result
            emit('transcription_complete', {
                'transcription': transcription_result['text'],
                'confidence': transcription_result.get('confidence', 0.0),
                'session_id': session_id
            })
            
            # Clear audio buffer
            self.audio_buffers[session_id] = []
            
        except Exception as e:
            print(f"Error processing audio: {e}")
            emit('error', {'message': f'Error processing audio: {str(e)}'})
    
    def _transcribe_audio(self, audio_base64: str) -> Dict[str, Any]:
        """Transcribe audio using OpenAI Whisper API"""
        try:
            # Create a temporary file-like object
            audio_file = io.BytesIO(base64.b64decode(audio_base64))
            audio_file.name = "audio.wav"
            
            # Call OpenAI Whisper API
            response = self.client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                response_format="verbose_json"
            )
            
            return {
                'text': response.text,
                'confidence': getattr(response, 'confidence', 0.0),
                'language': getattr(response, 'language', 'en')
            }
            
        except Exception as e:
            print(f"Error in transcription: {e}")
            return {
                'text': '',
                'confidence': 0.0,
                'error': str(e)
            }
    
    def get_transcription_result(self, session_id: str) -> Dict[str, Any]:
        """Get transcription result for a session"""
        return self.transcription_results.get(session_id, {})
    
    def clear_session(self, session_id: str):
        """Clear session data"""
        if session_id in self.audio_buffers:
            del self.audio_buffers[session_id]
        if session_id in self.transcription_results:
            del self.transcription_results[session_id]

# Global voice handler instance
voice_handler = None

def register_socket_handlers(socketio):
    """Register all socket handlers"""
    global voice_handler
    
    # Import here to avoid circular imports
    from flask import request
    from flask_socketio import emit
    
    # Initialize voice handler
    from config import Config
    voice_handler = VoiceHandler(Config.OPENAI_API_KEY)
    
    # Register handlers
    voice_handler.register_socket_handlers(socketio)
    
    return voice_handler

