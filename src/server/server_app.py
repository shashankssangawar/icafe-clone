import socketserver
import json
import threading
from datetime import datetime
import sys
import os
from dotenv import load_dotenv
from flask import Flask, request, jsonify

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load environment variables
load_dotenv()

from common.database import Database
from server.session_manager import SessionManager
from server.system_monitor import SystemMonitor
from server.auth_manager import AuthManager
from .remote_handler import remote_bp

class ICafeRequestHandler(socketserver.BaseRequestHandler):
    def handle(self):
        data = self.request.recv(1024).strip()
        try:
            request = json.loads(data.decode())
            response = self.server.app.process_request(request)
            self.request.sendall(json.dumps(response).encode())
        except Exception as e:
            error_response = {
                'status': 'error',
                'message': str(e)
            }
            self.request.sendall(json.dumps(error_response).encode())

class ICafeServer:
    def __init__(self, host='localhost', port=5000):
        self.host = host
        self.port = port
        self.db = Database()
        self.session_manager = SessionManager()
        self.system_monitor = SystemMonitor()
        self.auth_manager = AuthManager(secret_key=os.getenv('JWT_SECRET_KEY'))
        
        # Initialize components
        self.init_database()
        self.init_monitoring()
    
    def init_database(self):
        """Initialize database connections and tables"""
        self.db.initialize()
    
    def init_monitoring(self):
        """Initialize system monitoring."""
        self.monitor_thread = threading.Thread(
            target=self.system_monitor.start,
            daemon=True
        )
        self.monitor_thread.start()
    
    def start(self):
        """Start the server"""
        with socketserver.ThreadingTCPServer((self.host, self.port), ICafeRequestHandler) as server:
            server.app = self  # Store reference to the app instance
            print(f"Server started on {self.host}:{self.port}")
            server.serve_forever()
    
    def process_request(self, request):
        """Process incoming client requests"""
        command = request.get('command')
        data = request.get('data', {})
        
        handlers = {
            'login': self.handle_login,
            'logout': self.handle_logout,
            'create_session': self.handle_create_session,
            'end_session': self.handle_end_session,
            'get_system_status': self.handle_system_status,
            'get_active_sessions': self.handle_active_sessions,
        }
        
        handler = handlers.get(command)
        if handler:
            return handler(data)
        else:
            return {'status': 'error', 'message': 'Unknown command'}
    
    def handle_login(self, data):
        """Handle user login requests"""
        username = data.get('username')
        password = data.get('password')
        return self.auth_manager.authenticate(username, password)
    
    def handle_logout(self, data):
        """Handle user logout requests"""
        session_id = data.get('session_id')
        return self.session_manager.end_session(session_id)
    
    def handle_create_session(self, data):
        """Handle new session creation"""
        user_id = data.get('user_id')
        computer_id = data.get('computer_id')
        return self.session_manager.create_session(user_id, computer_id)
    
    def handle_end_session(self, data):
        """Handle session termination"""
        session_id = data.get('session_id')
        return self.session_manager.end_session(session_id)
    
    def handle_system_status(self, data):
        """Handle system status requests"""
        return self.system_monitor.get_status()
    
    def handle_active_sessions(self, data):
        """Handle active sessions query"""
        return self.session_manager.get_active_sessions()

def create_app():
    app = Flask(__name__)
    
    # Register blueprints
    app.register_blueprint(remote_bp)
    
    auth_manager = AuthManager()
    session_manager = SessionManager()
    system_monitor = SystemMonitor()

    @app.route('/api/remote/login', methods=['POST'])
    def remote_login():
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        computer_id = data.get('computer_id')
        
        if not all([username, password, computer_id]):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Authenticate user
        user = auth_manager.authenticate(username, password)
        if not user:
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # Create new session
        session_id = session_manager.create_session(user['id'], computer_id)
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'user': user
        })

    @app.route('/api/remote/stats', methods=['POST'])
    def remote_stats():
        data = request.get_json()
        computer_id = data.get('computer_id')
        stats = data.get('stats', {})
        
        if not computer_id:
            return jsonify({'error': 'Missing computer ID'}), 400
        
        system_monitor.update_computer_stats(computer_id, stats)
        return jsonify({'success': True})

    @app.route('/api/remote/logout', methods=['POST'])
    def remote_logout():
        data = request.get_json()
        session_id = data.get('session_id')
        
        if not session_id:
            return jsonify({'error': 'Missing session ID'}), 400
        
        session_manager.end_session(session_id)
        return jsonify({'success': True})

    return app

def main():
    """Main entry point for the server application"""
    server = ICafeServer()
    try:
        server.start()
    except KeyboardInterrupt:
        print("\nShutting down server...")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    app = create_app()
    port = int(os.getenv('SERVER_PORT', 5001))
    app.run(host='0.0.0.0', port=port)
    main()
