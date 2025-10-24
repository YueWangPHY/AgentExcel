from flask import Flask
from flask_cors import CORS
from flask_socketio import SocketIO
import os
from config import Config

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Initialize CORS
    CORS(app, origins=app.config['CORS_ORIGINS'])
    
    # Initialize SocketIO
    socketio = SocketIO(app, cors_allowed_origins=app.config['CORS_ORIGINS'])
    
    # Create knowledge base directory if it doesn't exist
    os.makedirs(app.config['KNOWLEDGE_BASE_PATH'], exist_ok=True)
    
    # Register blueprints
    from routes.api import api_bp
    app.register_blueprint(api_bp, url_prefix='/api')
    
    # Register socket handlers
    from sockets.voice_handler import register_socket_handlers
    register_socket_handlers(socketio)
    
    return app, socketio

if __name__ == '__main__':
    app, socketio = create_app()
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)

