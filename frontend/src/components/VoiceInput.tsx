import React, { useState, useEffect, useRef } from 'react';
import { socketService } from '../services/socket';

interface VoiceInputProps {
  onTranscription: (text: string) => void;
  onError: (error: string) => void;
}

const VoiceInput: React.FC<VoiceInputProps> = ({ onTranscription, onError }) => {
  const [isRecording, setIsRecording] = useState(false);
  const [isConnected, setIsConnected] = useState(false);
  const [transcription, setTranscription] = useState('');
  const [confidence, setConfidence] = useState(0);
  
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const audioChunksRef = useRef<Blob[]>([]);
  const streamRef = useRef<MediaStream | null>(null);

  useEffect(() => {
    // Connect to WebSocket
    socketService.connect()
      .then(() => {
        setIsConnected(true);
        console.log('Connected to voice service');
      })
      .catch((error) => {
        console.error('Failed to connect to voice service:', error);
        onError('Failed to connect to voice service');
      });

    // Set up event listeners
    socketService.onTranscriptionComplete((data) => {
      setTranscription(data.transcription);
      setConfidence(data.confidence);
      onTranscription(data.transcription);
    });

    socketService.onError((error) => {
      console.error('Socket error:', error);
      onError(error.message || 'Voice service error');
    });

    socketService.onRecordingStarted((data) => {
      console.log('Recording started:', data);
    });

    socketService.onAudioReceived((data) => {
      console.log('Audio chunk received:', data);
    });

    return () => {
      socketService.removeAllListeners();
      socketService.disconnect();
    };
  }, [onTranscription, onError]);

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ 
        audio: {
          sampleRate: 16000,
          channelCount: 1,
          echoCancellation: true,
          noiseSuppression: true
        } 
      });
      
      streamRef.current = stream;
      mediaRecorderRef.current = new MediaRecorder(stream, {
        mimeType: 'audio/webm;codecs=opus'
      });

      audioChunksRef.current = [];

      mediaRecorderRef.current.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data);
          
          // Convert blob to base64 and send to server
          const reader = new FileReader();
          reader.onloadend = () => {
            const base64Audio = reader.result as string;
            const audioData = base64Audio.split(',')[1]; // Remove data:audio/webm;base64, prefix
            socketService.sendAudioChunk(audioData);
          };
          reader.readAsDataURL(event.data);
        }
      };

      mediaRecorderRef.current.onstop = () => {
        console.log('Recording stopped');
        setIsRecording(false);
        socketService.stopRecording();
      };

      mediaRecorderRef.current.start(1000); // Send data every second
      setIsRecording(true);
      socketService.startRecording();
      
    } catch (error) {
      console.error('Error starting recording:', error);
      onError('Failed to start recording. Please check microphone permissions.');
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      
      // Stop all tracks
      if (streamRef.current) {
        streamRef.current.getTracks().forEach(track => track.stop());
        streamRef.current = null;
      }
    }
  };

  const clearTranscription = () => {
    setTranscription('');
    setConfidence(0);
  };

  return (
    <div className="voice-input">
      <div className="voice-controls">
        <button
          onClick={isRecording ? stopRecording : startRecording}
          disabled={!isConnected}
          className={`record-button ${isRecording ? 'recording' : ''}`}
        >
          {isRecording ? '🛑 Stop Recording' : '🎤 Start Recording'}
        </button>
        
        <div className="connection-status">
          <span className={`status-indicator ${isConnected ? 'connected' : 'disconnected'}`}>
            {isConnected ? '🟢 Connected' : '🔴 Disconnected'}
          </span>
        </div>
      </div>

      {transcription && (
        <div className="transcription-result">
          <h4>Transcription:</h4>
          <p className="transcription-text">{transcription}</p>
          <div className="transcription-meta">
            <span>Confidence: {(confidence * 100).toFixed(1)}%</span>
            <button onClick={clearTranscription} className="clear-button">
              Clear
            </button>
          </div>
        </div>
      )}

      <style jsx>{`
        .voice-input {
          padding: 20px;
          border: 1px solid #ddd;
          border-radius: 8px;
          margin: 10px 0;
        }

        .voice-controls {
          display: flex;
          align-items: center;
          gap: 15px;
          margin-bottom: 15px;
        }

        .record-button {
          padding: 12px 24px;
          border: none;
          border-radius: 6px;
          background: #007bff;
          color: white;
          font-size: 16px;
          cursor: pointer;
          transition: all 0.3s ease;
        }

        .record-button:hover:not(:disabled) {
          background: #0056b3;
        }

        .record-button:disabled {
          background: #6c757d;
          cursor: not-allowed;
        }

        .record-button.recording {
          background: #dc3545;
          animation: pulse 1.5s infinite;
        }

        @keyframes pulse {
          0% { opacity: 1; }
          50% { opacity: 0.7; }
          100% { opacity: 1; }
        }

        .connection-status {
          display: flex;
          align-items: center;
        }

        .status-indicator {
          font-size: 14px;
          font-weight: 500;
        }

        .status-indicator.connected {
          color: #28a745;
        }

        .status-indicator.disconnected {
          color: #dc3545;
        }

        .transcription-result {
          background: #f8f9fa;
          padding: 15px;
          border-radius: 6px;
          border-left: 4px solid #007bff;
        }

        .transcription-result h4 {
          margin: 0 0 10px 0;
          color: #495057;
        }

        .transcription-text {
          font-size: 16px;
          line-height: 1.5;
          margin: 0 0 10px 0;
          color: #212529;
        }

        .transcription-meta {
          display: flex;
          justify-content: space-between;
          align-items: center;
          font-size: 14px;
          color: #6c757d;
        }

        .clear-button {
          padding: 4px 12px;
          border: 1px solid #6c757d;
          background: white;
          color: #6c757d;
          border-radius: 4px;
          cursor: pointer;
          font-size: 12px;
        }

        .clear-button:hover {
          background: #6c757d;
          color: white;
        }
      `}</style>
    </div>
  );
};

export default VoiceInput;

