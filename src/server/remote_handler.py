from flask import Blueprint, request, jsonify
from .auth_manager import AuthManager
from .session_manager import SessionManager
from .system_monitor import SystemMonitor
import time

remote_bp = Blueprint('remote', __name__)
auth_manager = AuthManager()
session_manager = SessionManager()
system_monitor = SystemMonitor()

@remote_bp.route('/api/login', methods=['POST'])
def handle_login():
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
        'session_id': session_id,
        'user': user,
        'message': 'Login successful'
    })

@remote_bp.route('/api/stats', methods=['POST'])
def handle_stats():
    data = request.get_json()
    computer_id = data.get('computer_id')
    
    if not computer_id:
        return jsonify({'error': 'Missing computer ID'}), 400
    
    # Update system stats
    system_monitor.update_stats(
        computer_id=computer_id,
        cpu_percent=data.get('cpu_percent', 0),
        memory_percent=data.get('memory_percent', 0),
        disk_percent=data.get('disk_percent', 0),
        timestamp=data.get('timestamp', int(time.time()))
    )
    
    return jsonify({'status': 'success'})

@remote_bp.route('/api/logout', methods=['POST'])
def handle_logout():
    data = request.get_json()
    session_id = data.get('session_id')
    
    if not session_id:
        return jsonify({'error': 'Missing session ID'}), 400
    
    # End session
    session_manager.end_session(session_id)
    
    return jsonify({'status': 'success'})

@remote_bp.route('/api/heartbeat', methods=['POST'])
def handle_heartbeat():
    data = request.get_json()
    computer_id = data.get('computer_id')
    session_id = data.get('session_id')
    
    if not all([computer_id, session_id]):
        return jsonify({'error': 'Missing required fields'}), 400
    
    # Update session status
    session_manager.update_session(session_id)
    
    return jsonify({'status': 'success'})
