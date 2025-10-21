from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QGridLayout, QFrame, QProgressBar, QTabWidget
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor, QPalette
import random  # For demo purposes only

class ComputerStatusWidget(QFrame):
    def __init__(self, computer_id, parent=None):
        super().__init__(parent)
        self.computer_id = computer_id
        self.setFrameStyle(QFrame.Shape.Box | QFrame.Shadow.Raised)
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Computer name
        self.name_label = QLabel(f"Computer {self.computer_id}")
        self.name_label.setStyleSheet("font-weight: bold;")
        layout.addWidget(self.name_label)
        
        # Status indicator
        self.status_label = QLabel("Available")
        self.status_label.setStyleSheet("color: green;")
        layout.addWidget(self.status_label)
        
        # Resource usage
        self.cpu_bar = QProgressBar()
        self.memory_bar = QProgressBar()
        self.network_bar = QProgressBar()
        
        layout.addWidget(QLabel("CPU:"))
        layout.addWidget(self.cpu_bar)
        layout.addWidget(QLabel("Memory:"))
        layout.addWidget(self.memory_bar)
        layout.addWidget(QLabel("Network:"))
        layout.addWidget(self.network_bar)
        
        # Set initial values
        self.update_usage(0, 0, 0)
        
    def update_usage(self, cpu, memory, network):
        self.cpu_bar.setValue(cpu)
        self.memory_bar.setValue(memory)
        self.network_bar.setValue(network)
        
        # Update color based on usage
        for bar in [self.cpu_bar, self.memory_bar, self.network_bar]:
            self.set_progress_color(bar, bar.value())
    
    def set_progress_color(self, bar, value):
        if value < 60:
            color = "#4CAF50"  # Green
        elif value < 80:
            color = "#FFC107"  # Yellow
        else:
            color = "#F44336"  # Red
            
        bar.setStyleSheet(f"""
            QProgressBar {{
                border: 1px solid #ccc;
                border-radius: 3px;
                text-align: center;
            }}
            QProgressBar::chunk {{
                background-color: {color};
            }}
        """)
    
    def set_status(self, status):
        self.status_label.setText(status)
        if status == "In Use":
            self.status_label.setStyleSheet("color: #FFC107;")  # Yellow
        elif status == "Available":
            self.status_label.setStyleSheet("color: #4CAF50;")  # Green
        elif status == "Offline":
            self.status_label.setStyleSheet("color: #F44336;")  # Red
        elif status == "Maintenance":
            self.status_label.setStyleSheet("color: #2196F3;")  # Blue

class NetworkStatsWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Network statistics
        stats_grid = QGridLayout()
        
        labels = [
            "Total Bandwidth:", "Active Connections:",
            "Download Speed:", "Upload Speed:",
            "Peak Usage Today:", "Total Data Today:"
        ]
        
        self.stat_values = {}
        for i, label in enumerate(labels):
            stats_grid.addWidget(QLabel(label), i, 0)
            value_label = QLabel("0")
            value_label.setStyleSheet("font-weight: bold;")
            stats_grid.addWidget(value_label, i, 1)
            self.stat_values[label] = value_label
        
        layout.addLayout(stats_grid)
        layout.addStretch()
    
    def update_stats(self, stats_dict):
        for label, value in stats_dict.items():
            if label in self.stat_values:
                self.stat_values[label].setText(str(value))

class MonitoringView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        
        # Update timer
        self.update_timer = QTimer(self)
        self.update_timer.timeout.connect(self.update_stats)
        self.update_timer.start(2000)  # Update every 2 seconds
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Header
        header_layout = QHBoxLayout()
        title = QLabel("System Monitoring")
        title.setStyleSheet("font-size: 20px; font-weight: bold;")
        header_layout.addWidget(title)
        
        # Status summary
        self.status_label = QLabel("All Systems Operational")
        self.status_label.setStyleSheet("color: green; font-weight: bold;")
        header_layout.addStretch()
        header_layout.addWidget(self.status_label)
        
        layout.addLayout(header_layout)
        
        # Tab widget
        self.tab_widget = QTabWidget()
        
        # Computers grid tab
        computers_tab = QWidget()
        computers_layout = QGridLayout(computers_tab)
        
        # Create computer status widgets
        self.computer_widgets = {}
        for i in range(12):  # 12 computers
            row = i // 4
            col = i % 4
            computer = ComputerStatusWidget(i + 1)
            computers_layout.addWidget(computer, row, col)
            self.computer_widgets[i + 1] = computer
        
        # Network statistics tab
        self.network_stats = NetworkStatsWidget()
        
        # Add tabs
        self.tab_widget.addTab(computers_tab, "Computers")
        self.tab_widget.addTab(self.network_stats, "Network Statistics")
        
        layout.addWidget(self.tab_widget)
        
        # Style the view
        self.style_widgets()
    
    def style_widgets(self):
        self.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 5px;
                padding: 10px;
            }
            QProgressBar {
                border: 1px solid #ccc;
                border-radius: 3px;
                text-align: center;
            }
        """)
    
    def update_stats(self):
        """Update all statistics (demo data)"""
        # Update computer stats
        for computer_id, widget in self.computer_widgets.items():
            # Generate random stats for demonstration
            cpu = random.randint(0, 100)
            memory = random.randint(0, 100)
            network = random.randint(0, 100)
            
            widget.update_usage(cpu, memory, network)
            
            # Randomly set status
            status = random.choice([
                "Available", "In Use", "Available",  # Weight toward Available
                "Maintenance", "Offline"
            ])
            widget.set_status(status)
        
        # Update network stats
        network_stats = {
            "Total Bandwidth:": "1000 Mbps",
            "Active Connections:": f"{random.randint(10, 50)}",
            "Download Speed:": f"{random.randint(1, 100)} Mbps",
            "Upload Speed:": f"{random.randint(1, 20)} Mbps",
            "Peak Usage Today:": f"{random.randint(50, 95)}%",
            "Total Data Today:": f"{random.randint(10, 100)} GB"
        }
        self.network_stats.update_stats(network_stats)
        
        # Update overall status
        all_operational = all(
            widget.status_label.text() != "Offline"
            for widget in self.computer_widgets.values()
        )
        
        if all_operational:
            self.status_label.setText("All Systems Operational")
            self.status_label.setStyleSheet("color: green; font-weight: bold;")
        else:
            self.status_label.setText("Some Systems Offline")
            self.status_label.setStyleSheet("color: red; font-weight: bold;")
