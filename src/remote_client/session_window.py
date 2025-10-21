from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QProgressBar
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont
import requests
import time

class SessionWindow(QMainWindow):
    def __init__(self, server_url, computer_id, session_id, parent=None):
        super().__init__(parent)
        self.server_url = server_url
        self.computer_id = computer_id
        self.session_id = session_id
        self.start_time = time.time()
        self.setup_ui()
        self.start_timer()
    
    def setup_ui(self):
        self.setWindowTitle("iCafe Session")
        self.setFixedSize(400, 300)
        
        # Main widget
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QVBoxLayout(main_widget)
        layout.setSpacing(20)
        layout.setContentsMargins(40, 40, 40, 40)
        
        # Title
        title = QLabel("Active Session")
        title_font = QFont()
        title_font.setPointSize(24)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # Computer info
        self.info_label = QLabel(f"Computer ID: {self.computer_id}")
        self.info_label.setStyleSheet("color: #666;")
        self.info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.info_label)
        
        # Time elapsed
        self.time_label = QLabel("Time: 00:00:00")
        self.time_label.setStyleSheet("font-size: 18px;")
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.time_label)
        
        # System stats
        stats_layout = QVBoxLayout()
        
        # CPU Usage
        cpu_layout = QVBoxLayout()
        cpu_label = QLabel("CPU Usage")
        cpu_label.setStyleSheet("color: #666;")
        self.cpu_bar = QProgressBar()
        self.cpu_bar.setMinimumHeight(20)
        self.cpu_bar.setMaximum(100)
        cpu_layout.addWidget(cpu_label)
        cpu_layout.addWidget(self.cpu_bar)
        stats_layout.addLayout(cpu_layout)
        
        # Memory Usage
        memory_layout = QVBoxLayout()
        memory_label = QLabel("Memory Usage")
        memory_label.setStyleSheet("color: #666;")
        self.memory_bar = QProgressBar()
        self.memory_bar.setMinimumHeight(20)
        self.memory_bar.setMaximum(100)
        memory_layout.addWidget(memory_label)
        memory_layout.addWidget(self.memory_bar)
        stats_layout.addLayout(memory_layout)
        
        layout.addLayout(stats_layout)
        
        # Logout button
        self.logout_button = QPushButton("End Session")
        self.logout_button.setMinimumHeight(40)
        self.logout_button.clicked.connect(self.handle_logout)
        layout.addWidget(self.logout_button)
        
        # Apply styles
        self.setStyleSheet("""
            QMainWindow {
                background-color: white;
            }
            QPushButton {
                background-color: #f44336;
                color: white;
                border: none;
                border-radius: 4px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #d32f2f;
            }
            QProgressBar {
                border: 1px solid #ccc;
                border-radius: 4px;
                text-align: center;
            }
            QProgressBar::chunk {
                background-color: #2196F3;
                border-radius: 3px;
            }
        """)
    
    def start_timer(self):
        """Start session timer"""
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_time)
        self.timer.start(1000)  # Update every second
    
    def update_time(self):
        """Update elapsed time display"""
        elapsed = int(time.time() - self.start_time)
        hours = elapsed // 3600
        minutes = (elapsed % 3600) // 60
        seconds = elapsed % 60
        self.time_label.setText(f"Time: {hours:02d}:{minutes:02d}:{seconds:02d}")
    
    def update_stats(self, stats):
        """Update system stats display"""
        self.cpu_bar.setValue(int(stats.get('cpu_percent', 0)))
        self.memory_bar.setValue(int(stats.get('memory_percent', 0)))
    
    def handle_logout(self):
        """Handle logout request"""
        try:
            response = requests.post(
                f"{self.server_url}/api/remote/logout",
                json={
                    'session_id': self.session_id,
                    'computer_id': self.computer_id
                }
            )
            
            if response.status_code == 200:
                self.timer.stop()
                self.close()
                if self.parent():
                    self.parent().show()  # Show login window again
            else:
                print(f"Logout failed: {response.text}")
        except Exception as e:
            print(f"Logout error: {str(e)}")
