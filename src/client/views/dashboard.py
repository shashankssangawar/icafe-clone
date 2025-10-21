from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QGridLayout, QFrame
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QIcon
import datetime

class StatWidget(QFrame):
    def __init__(self, title, value, icon=None, parent=None):
        super().__init__(parent)
        self.setFrameStyle(QFrame.Shape.Box | QFrame.Shadow.Raised)
        self.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
                padding: 15px;
            }
        """)
        
        layout = QVBoxLayout(self)
        
        # Title
        title_label = QLabel(title)
        title_label.setStyleSheet("color: #666;")
        layout.addWidget(title_label)
        
        # Value
        value_label = QLabel(str(value))
        value_font = QFont()
        value_font.setPointSize(24)
        value_font.setBold(True)
        value_label.setFont(value_font)
        layout.addWidget(value_label)

class DashboardView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        
        # Update timer for real-time stats
        self.update_timer = QTimer(self)
        self.update_timer.timeout.connect(self.update_stats)
        self.update_timer.start(5000)  # Update every 5 seconds
        
    def setup_ui(self):
        """Setup the dashboard interface"""
        layout = QVBoxLayout(self)
        
        # Set background color for dashboard
        self.setStyleSheet("""
            QWidget {
                background-color: #f5f5f5;
            }
        """)
        
        # Header
        header_layout = QHBoxLayout()
        title = QLabel("Dashboard")
        title_font = QFont()
        title_font.setPointSize(20)
        title_font.setBold(True)
        title.setFont(title_font)
        header_layout.addWidget(title)
        
        # Current time
        self.time_label = QLabel()
        self.time_label.setStyleSheet("color: #666;")
        self.update_time()
        header_layout.addStretch()
        header_layout.addWidget(self.time_label)
        
        layout.addLayout(header_layout)
        layout.addSpacing(20)
        
        # Stats grid
        stats_layout = QGridLayout()
        stats_layout.setSpacing(20)
        
        # Add stat widgets
        self.active_users = StatWidget("Active Users", "0")
        self.total_revenue = StatWidget("Today's Revenue", "$0.00")
        self.available_computers = StatWidget("Available Computers", "0")
        self.active_sessions = StatWidget("Active Sessions", "0")
        
        stats_layout.addWidget(self.active_users, 0, 0)
        stats_layout.addWidget(self.total_revenue, 0, 1)
        stats_layout.addWidget(self.available_computers, 1, 0)
        stats_layout.addWidget(self.active_sessions, 1, 1)
        
        layout.addLayout(stats_layout)
        layout.addSpacing(30)
        
        # Quick actions
        actions_layout = QHBoxLayout()
        
        # Create and style buttons
        new_user_btn = QPushButton("New User")
        new_session_btn = QPushButton("New Session")
        view_reports_btn = QPushButton("View Reports")
        
        buttons = [new_user_btn, new_session_btn, view_reports_btn]
        for btn in buttons:
            btn.setMinimumHeight(40)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #2196F3;
                    color: white;
                    border: none;
                    border-radius: 4px;
                    padding: 8px 16px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #1976D2;
                }
                QPushButton:pressed {
                    background-color: #0D47A1;
                }
            """)
            actions_layout.addWidget(btn)
        
        # Connect button signals
        new_user_btn.clicked.connect(lambda: self.parent().content_stack.setCurrentWidget(self.parent().user_management_view))
        new_session_btn.clicked.connect(lambda: self.parent().content_stack.setCurrentWidget(self.parent().session_management_view))
        view_reports_btn.clicked.connect(lambda: self.parent().content_stack.setCurrentWidget(self.parent().reports_view))
        
        layout.addLayout(actions_layout)
        layout.addStretch()
        
    def style_widgets(self):
        """Apply styles to widgets"""
        self.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 10px;
                font-size: 14px;
                min-width: 120px;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
            QPushButton:pressed {
                background-color: #0D47A1;
            }
        """)
        
    def update_time(self):
        """Update the current time display"""
        current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.time_label.setText(current_time)
        
    def update_stats(self):
        """Update dashboard statistics"""
        # TODO: Implement real data fetching
        self.update_time()
        
        # Dummy updates for demonstration
        # In real implementation, these would fetch data from the server
        pass
