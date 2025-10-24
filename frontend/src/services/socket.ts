import { io, Socket } from 'socket.io-client';

class SocketService {
  private socket: Socket | null = null;
  private isConnected = false;

  connect(): Promise<void> {
    return new Promise((resolve, reject) => {
      const wsUrl = process.env.REACT_APP_WS_URL || 'ws://localhost:5000';
      
      this.socket = io(wsUrl, {
        transports: ['websocket', 'polling'],
        timeout: 20000,
      });

      this.socket.on('connect', () => {
        console.log('Connected to server');
        this.isConnected = true;
        resolve();
      });

      this.socket.on('disconnect', () => {
        console.log('Disconnected from server');
        this.isConnected = false;
      });

      this.socket.on('connect_error', (error) => {
        console.error('Connection error:', error);
        reject(error);
      });

      this.socket.on('error', (error) => {
        console.error('Socket error:', error);
      });
    });
  }

  disconnect(): void {
    if (this.socket) {
      this.socket.disconnect();
      this.socket = null;
      this.isConnected = false;
    }
  }

  startRecording(): void {
    if (this.socket && this.isConnected) {
      this.socket.emit('start_recording');
    }
  }

  stopRecording(): void {
    if (this.socket && this.isConnected) {
      this.socket.emit('stop_recording');
    }
  }

  sendAudioChunk(audioData: string): void {
    if (this.socket && this.isConnected) {
      this.socket.emit('audio_chunk', { audio_data: audioData });
    }
  }

  getTranscription(): void {
    if (this.socket && this.isConnected) {
      this.socket.emit('get_transcription');
    }
  }

  onRecordingStarted(callback: (data: any) => void): void {
    if (this.socket) {
      this.socket.on('recording_started', callback);
    }
  }

  onRecordingStopped(callback: (data: any) => void): void {
    if (this.socket) {
      this.socket.on('recording_stopped', callback);
    }
  }

  onTranscriptionComplete(callback: (data: any) => void): void {
    if (this.socket) {
      this.socket.on('transcription_complete', callback);
    }
  }

  onTranscriptionResult(callback: (data: any) => void): void {
    if (this.socket) {
      this.socket.on('transcription_result', callback);
    }
  }

  onAudioReceived(callback: (data: any) => void): void {
    if (this.socket) {
      this.socket.on('audio_received', callback);
    }
  }

  onError(callback: (error: any) => void): void {
    if (this.socket) {
      this.socket.on('error', callback);
    }
  }

  removeAllListeners(): void {
    if (this.socket) {
      this.socket.removeAllListeners();
    }
  }

  getConnectionStatus(): boolean {
    return this.isConnected;
  }
}

export const socketService = new SocketService();

