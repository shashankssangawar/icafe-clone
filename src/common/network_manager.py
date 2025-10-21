import socket
import ssl
import json
import threading
import queue
import logging
from typing import Dict, Any, Optional, Callable
from dataclasses import dataclass
from datetime import datetime

@dataclass
class NetworkMessage:
    """Data class for network messages."""
    message_type: str
    payload: Dict[str, Any]
    timestamp: datetime = datetime.now()
    message_id: Optional[str] = None

class NetworkManager:
    """Handles network communication between client and server."""
    
    def __init__(self, host: str = 'localhost', port: int = 5000,
                 use_ssl: bool = False, ssl_cert: Optional[str] = None,
                 ssl_key: Optional[str] = None):
        self.host = host
        self.port = port
        self.use_ssl = use_ssl
        self.ssl_cert = ssl_cert
        self.ssl_key = ssl_key
        
        self.socket = None
        self.is_server = False
        self.is_running = False
        self.connected_clients: Dict[str, socket.socket] = {}
        self.message_queue = queue.Queue()
        self.message_handlers: Dict[str, Callable] = {}
        
        self.logger = logging.getLogger(__name__)

    def start_server(self) -> None:
        """Start network server."""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.socket.bind((self.host, self.port))
            self.socket.listen(5)
            
            if self.use_ssl:
                context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
                context.load_cert_chain(certfile=self.ssl_cert, keyfile=self.ssl_key)
                self.socket = context.wrap_socket(self.socket, server_side=True)
            
            self.is_server = True
            self.is_running = True
            
            # Start accepting clients
            accept_thread = threading.Thread(target=self._accept_clients)
            accept_thread.daemon = True
            accept_thread.start()
            
            self.logger.info(f"Server started on {self.host}:{self.port}")
            
        except Exception as e:
            self.logger.error(f"Failed to start server: {e}")
            raise

    def connect_to_server(self) -> None:
        """Connect to network server."""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            
            if self.use_ssl:
                context = ssl.create_default_context()
                context.check_hostname = False
                context.verify_mode = ssl.CERT_NONE
                self.socket = context.wrap_socket(self.socket)
            
            self.socket.connect((self.host, self.port))
            self.is_running = True
            
            # Start receiving messages
            receive_thread = threading.Thread(target=self._receive_messages)
            receive_thread.daemon = True
            receive_thread.start()
            
            self.logger.info(f"Connected to server at {self.host}:{self.port}")
            
        except Exception as e:
            self.logger.error(f"Failed to connect to server: {e}")
            raise

    def stop(self) -> None:
        """Stop network communication."""
        self.is_running = False
        if self.socket:
            self.socket.close()
        
        if self.is_server:
            for client in self.connected_clients.values():
                client.close()
            self.connected_clients.clear()
        
        self.logger.info("Network manager stopped")

    def send_message(self, message_type: str, payload: Dict[str, Any],
                    client_id: Optional[str] = None) -> None:
        """Send message to server or client."""
        message = NetworkMessage(message_type, payload)
        data = {
            'type': message.message_type,
            'payload': message.payload,
            'timestamp': message.timestamp.isoformat()
        }
        
        try:
            encoded_data = json.dumps(data).encode('utf-8')
            if self.is_server and client_id:
                if client_id in self.connected_clients:
                    self.connected_clients[client_id].send(encoded_data)
            else:
                self.socket.send(encoded_data)
                
        except Exception as e:
            self.logger.error(f"Failed to send message: {e}")
            raise

    def register_handler(self, message_type: str,
                        handler: Callable[[NetworkMessage], None]) -> None:
        """Register message handler."""
        self.message_handlers[message_type] = handler

    def _accept_clients(self) -> None:
        """Accept incoming client connections."""
        while self.is_running:
            try:
                client_socket, address = self.socket.accept()
                client_id = f"{address[0]}:{address[1]}"
                self.connected_clients[client_id] = client_socket
                
                # Start client handler thread
                client_thread = threading.Thread(
                    target=self._handle_client,
                    args=(client_socket, client_id)
                )
                client_thread.daemon = True
                client_thread.start()
                
                self.logger.info(f"Client connected: {client_id}")
                
            except Exception as e:
                if self.is_running:
                    self.logger.error(f"Error accepting client: {e}")

    def _handle_client(self, client_socket: socket.socket, client_id: str) -> None:
        """Handle messages from connected client."""
        while self.is_running:
            try:
                data = client_socket.recv(4096)
                if not data:
                    break
                
                message_data = json.loads(data.decode('utf-8'))
                message = NetworkMessage(
                    message_type=message_data['type'],
                    payload=message_data['payload'],
                    timestamp=datetime.fromisoformat(message_data['timestamp'])
                )
                
                self._handle_message(message)
                
            except Exception as e:
                if self.is_running:
                    self.logger.error(f"Error handling client {client_id}: {e}")
                break
        
        # Clean up client connection
        if client_id in self.connected_clients:
            del self.connected_clients[client_id]
        client_socket.close()
        self.logger.info(f"Client disconnected: {client_id}")

    def _receive_messages(self) -> None:
        """Receive messages from server."""
        while self.is_running:
            try:
                data = self.socket.recv(4096)
                if not data:
                    break
                
                message_data = json.loads(data.decode('utf-8'))
                message = NetworkMessage(
                    message_type=message_data['type'],
                    payload=message_data['payload'],
                    timestamp=datetime.fromisoformat(message_data['timestamp'])
                )
                
                self._handle_message(message)
                
            except Exception as e:
                if self.is_running:
                    self.logger.error(f"Error receiving message: {e}")
                break

    def _handle_message(self, message: NetworkMessage) -> None:
        """Handle received message."""
        try:
            if message.message_type in self.message_handlers:
                handler = self.message_handlers[message.message_type]
                handler(message)
            else:
                self.message_queue.put(message)
                
        except Exception as e:
            self.logger.error(f"Error handling message: {e}")

# Example usage:
if __name__ == "__main__":
    # Server example
    server = NetworkManager(port=5000)
    
    def handle_login(message: NetworkMessage):
        print(f"Login request from user: {message.payload['username']}")
    
    server.register_handler("login", handle_login)
    server.start_server()
    
    # Client example
    client = NetworkManager(port=5000)
    client.connect_to_server()
    
    # Send login message
    client.send_message("login", {"username": "test_user", "password": "****"})
