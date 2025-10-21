from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QComboBox, QSpinBox,
    QDialog, QFormLayout, QMessageBox
)
from PyQt6.QtCore import Qt, QTimer
import datetime

class NewSessionDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("New Session")
        self.setup_ui()
    
    def setup_ui(self):
        layout = QFormLayout(self)
        
        # Computer selection
        self.computer_combo = QComboBox()
        self.computer_combo.addItems([f"Computer {i}" for i in range(1, 11)])
        layout.addRow("Computer:", self.computer_combo)
        
        # Time duration
        self.duration_spin = QSpinBox()
        self.duration_spin.setRange(1, 24)
        self.duration_spin.setValue(1)
        self.duration_spin.setSuffix(" hour(s)")
        layout.addRow("Duration:", self.duration_spin)
        
        # Rate type
        self.rate_combo = QComboBox()
        self.rate_combo.addItems(["Regular", "Student", "Member"])
        layout.addRow("Rate Type:", self.rate_combo)
        
        # Buttons
        button_layout = QHBoxLayout()
        self.ok_button = QPushButton("Start Session")
        self.cancel_button = QPushButton("Cancel")
        
        self.ok_button.clicked.connect(self.accept)
        self.cancel_button.clicked.connect(self.reject)
        
        button_layout.addWidget(self.ok_button)
        button_layout.addWidget(self.cancel_button)
        layout.addRow("", button_layout)

class SessionManagementView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        
        # Update timer for session times
        self.update_timer = QTimer(self)
        self.update_timer.timeout.connect(self.update_sessions)
        self.update_timer.start(1000)  # Update every second
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Header
        header_layout = QHBoxLayout()
        title = QLabel("Session Management")
        title.setStyleSheet("font-size: 20px; font-weight: bold;")
        header_layout.addWidget(title)
        
        # New Session button
        new_session_btn = QPushButton("New Session")
        new_session_btn.clicked.connect(self.show_new_session_dialog)
        header_layout.addStretch()
        header_layout.addWidget(new_session_btn)
        
        layout.addLayout(header_layout)
        
        # Active Sessions Table
        self.sessions_table = QTableWidget()
        self.sessions_table.setColumnCount(7)
        self.sessions_table.setHorizontalHeaderLabels([
            "Computer", "User", "Start Time", "Duration",
            "Time Left", "Rate", "Actions"
        ])
        
        # Set column widths
        self.sessions_table.setColumnWidth(0, 100)  # Computer
        self.sessions_table.setColumnWidth(1, 150)  # User
        self.sessions_table.setColumnWidth(2, 150)  # Start Time
        self.sessions_table.setColumnWidth(3, 100)  # Duration
        self.sessions_table.setColumnWidth(4, 100)  # Time Left
        self.sessions_table.setColumnWidth(5, 100)  # Rate
        self.sessions_table.setColumnWidth(6, 200)  # Actions
        
        layout.addWidget(self.sessions_table)
        
        # Style the view
        self.style_widgets()
        
        # Add some dummy data
        self.add_dummy_sessions()
        
    def style_widgets(self):
        self.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 15px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
            QPushButton:pressed {
                background-color: #0D47A1;
            }
            QTableWidget {
                border: 1px solid #ddd;
                border-radius: 4px;
                background-color: white;
            }
            QTableWidget::item {
                padding: 5px;
            }
            QHeaderView::section {
                background-color: #f5f5f5;
                padding: 5px;
                border: 1px solid #ddd;
                font-weight: bold;
            }
        """)
    
    def show_new_session_dialog(self):
        dialog = NewSessionDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            computer = dialog.computer_combo.currentText()
            duration = dialog.duration_spin.value()
            rate_type = dialog.rate_combo.currentText()
            
            # Add new session to table
            self.add_session(computer, "User1", duration, rate_type)
    
    def add_session(self, computer, user, duration, rate_type):
        row = self.sessions_table.rowCount()
        self.sessions_table.insertRow(row)
        
        # Add session data
        self.sessions_table.setItem(row, 0, QTableWidgetItem(computer))
        self.sessions_table.setItem(row, 1, QTableWidgetItem(user))
        start_time = datetime.datetime.now()
        self.sessions_table.setItem(row, 2, QTableWidgetItem(start_time.strftime("%H:%M:%S")))
        self.sessions_table.setItem(row, 3, QTableWidgetItem(f"{duration}h"))
        self.sessions_table.setItem(row, 4, QTableWidgetItem(f"{duration}:00:00"))
        self.sessions_table.setItem(row, 5, QTableWidgetItem(rate_type))
        
        # Add action buttons
        actions_widget = QWidget()
        actions_layout = QHBoxLayout(actions_widget)
        actions_layout.setContentsMargins(0, 0, 0, 0)
        
        extend_btn = QPushButton("Extend")
        end_btn = QPushButton("End")
        
        extend_btn.clicked.connect(lambda: self.extend_session(row))
        end_btn.clicked.connect(lambda: self.end_session(row))
        
        actions_layout.addWidget(extend_btn)
        actions_layout.addWidget(end_btn)
        
        self.sessions_table.setCellWidget(row, 6, actions_widget)
    
    def extend_session(self, row):
        current_duration = self.sessions_table.item(row, 3).text()
        hours = int(current_duration.replace("h", ""))
        new_duration = hours + 1
        self.sessions_table.setItem(row, 3, QTableWidgetItem(f"{new_duration}h"))
    
    def end_session(self, row):
        reply = QMessageBox.question(
            self, "End Session",
            "Are you sure you want to end this session?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.sessions_table.removeRow(row)
    
    def update_sessions(self):
        """Update the time left for all active sessions"""
        for row in range(self.sessions_table.rowCount()):
            time_left = self.sessions_table.item(row, 4).text()
            hours, minutes, seconds = map(int, time_left.split(":"))
            
            total_seconds = hours * 3600 + minutes * 60 + seconds
            if total_seconds > 0:
                total_seconds -= 1
                new_hours = total_seconds // 3600
                new_minutes = (total_seconds % 3600) // 60
                new_seconds = total_seconds % 60
                
                new_time = f"{new_hours:02d}:{new_minutes:02d}:{new_seconds:02d}"
                self.sessions_table.setItem(row, 4, QTableWidgetItem(new_time))
    
    def add_dummy_sessions(self):
        """Add some dummy sessions for demonstration"""
        self.add_session("Computer 1", "John Doe", 2, "Regular")
        self.add_session("Computer 5", "Jane Smith", 1, "Student")
