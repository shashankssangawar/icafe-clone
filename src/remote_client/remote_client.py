import sys
import os
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont
import requests
import json
from dotenv import load_dotenv
import psutil
import platform
import socket
import time

class RemoteClientApp(QMainWindow):
    def __init__(self):
        super().__init__()
        load_dotenv()
        self.server_url = os.getenv('SERVER_URL', 'http://localhost:5000')
        self.computer_id = self.get_computer_id()
        self.session_id = None
        self.setup_ui()
        self.start_monitoring()
    
    def setup_ui(self):
        self.setWindowTitle("iCafe Remote Client")
        self.setFixedSize(400, 500)
        
        # Main widget
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QVBoxLayout(main_widget)
        layout.setSpacing(20)
        layout.setContentsMargins(40, 40, 40, 40)
        
        # Title
        title = QLabel("iCafe Login")
        title_font = QFont()
        title_font.setPointSize(24)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # Computer Info
        self.info_label = QLabel(f"Computer ID: {self.computer_id}")
        self.info_label.setStyleSheet("color: #666;")
        self.info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.info_label)
        
        # Username
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")
        self.username_input.setMinimumHeight(40)
        layout.addWidget(self.username_input)
        
        # Password
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setMinimumHeight(40)
        layout.addWidget(self.password_input)
        
        # Login Button
        self.login_button = QPushButton("Login")
        self.login_button.setMinimumHeight(40)
        self.login_button.clicked.connect(self.handle_login)
        layout.addWidget(self.login_button)
        
        # Status
        self.status_label = QLabel()
        self.status_label.setStyleSheet("color: red;")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.hide()
        layout.addWidget(self.status_label)
        
        # Style
        self.setStyleSheet("""
            QMainWindow {
                background-color: white;
            }
            QLineEdit {
                padding: 8px;
                border: 1px solid #ccc;
                border-radius: 4px;
                font-size: 14px;
            }
            QPushButton {
                background-color: #2196F3;
                color: white;
                border: none;
                border-radius: 4px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
        """)
    
    def get_computer_id(self):
        """Generate unique computer ID"""
        hostname = socket.gethostname()
        mac = self.get_mac_address()
        return f"{hostname}-{mac}"
    
    def get_mac_address(self):
        """Get MAC address of first network interface"""
        try:
            interfaces = psutil.net_if_addrs()
            for interface, addrs in interfaces.items():
                for addr in addrs:
                    if addr.family == psutil.AF_LINK:
                        return addr.address.replace(':', '')
        except:
            return "unknown"
        return "unknown"
    
    def start_monitoring(self):
        """Start system monitoring"""
        self.monitor_timer = QTimer()
        self.monitor_timer.timeout.connect(self.send_stats)
        self.monitor_timer.start(5000)  # Every 5 seconds
    
    def send_stats(self):
        """Send system stats to server"""
        if not self.session_id:  # Only send stats when logged in
            return
            
        stats = {
            'computer_id': self.computer_id,
            'session_id': self.session_id,
            'stats': {
                'cpu_percent': psutil.cpu_percent(),
                'memory_percent': psutil.virtual_memory().percent,
                'disk_percent': psutil.disk_usage('/').percent,
                'timestamp': int(time.time())
            }
        }
        
        try:
            response = requests.post(
                f"{self.server_url}/api/remote/stats",
                json=stats
            )
            if response.status_code != 200:
                print(f"Failed to send stats: {response.text}")
        except Exception as e:
            print(f"Error sending stats: {str(e)}")
    
    def handle_login(self):
        """Handle login attempt"""
        username = self.username_input.text().strip()
        password = self.password_input.text()
        
        if not username or not password:
            self.show_status("Please enter both username and password")
            return
        
        try:
            response = requests.post(
                f"{self.server_url}/api/remote/login",
                json={
                    'username': username,
                    'password': password,
                    'computer_id': self.computer_id
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                self.session_id = data['session_id']
                self.start_session()
            else:
                self.show_status("Invalid username or password")
        except Exception as e:
            self.show_status(f"Connection error: {str(e)}")
    
    def start_session(self):
        """Start cafe session"""
        from .session_window import SessionWindow
        self.session_window = SessionWindow(
            server_url=self.server_url,
            computer_id=self.computer_id,
            session_id=self.session_id,
            parent=self
        )
        self.hide()  # Hide login window
        self.session_window.show()
    
    def show_status(self, message):
        """Show status message"""
        self.status_label.setText(message)
        self.status_label.show()

def main():
    app = QApplication(sys.argv)
    window = RemoteClientApp()
    window.show()
    sys.exit(app.exec())

if __name__ == '__main__':
    main()
