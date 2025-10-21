from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QComboBox, QPushButton, QFrame, QGridLayout,
    QTableWidget, QTableWidgetItem, QTabWidget,
    QDateEdit, QSpacerItem, QSizePolicy
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QPainter, QColor
import random  # For demo data

class ChartWidget(QFrame):
    def __init__(self, title, parent=None):
        super().__init__(parent)
        self.title = title
        self.data = []  # Will hold the chart data
        self.setMinimumHeight(200)
        self.setFrameStyle(QFrame.Shape.Box | QFrame.Shadow.Raised)
        
        layout = QVBoxLayout(self)
        title_label = QLabel(title)
        title_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout.addWidget(title_label)
    
    def set_data(self, data):
        self.data = data
        self.update()
    
    def paintEvent(self, event):
        super().paintEvent(event)
        if not self.data:
            return
            
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Calculate chart dimensions
        padding = 30
        chart_width = self.width() - 2 * padding
        chart_height = self.height() - 2 * padding
        
        # Draw axes
        painter.drawLine(padding, self.height() - padding,
                        self.width() - padding, self.height() - padding)
        painter.drawLine(padding, padding,
                        padding, self.height() - padding)
        
        # Draw data points
        if len(self.data) > 1:
            max_value = max(self.data)
            point_spacing = chart_width / (len(self.data) - 1)
            
            # Create points
            points = []
            for i, value in enumerate(self.data):
                x = padding + i * point_spacing
                y = self.height() - padding - (value / max_value * chart_height)
                points.append((x, y))
            
            # Draw lines between points
            painter.setPen(QColor("#2196F3"))
            for i in range(len(points) - 1):
                painter.drawLine(int(points[i][0]), int(points[i][1]),
                               int(points[i+1][0]), int(points[i+1][1]))

class StatisticWidget(QFrame):
    def __init__(self, title, value, parent=None):
        super().__init__(parent)
        self.setFrameStyle(QFrame.Shape.Box | QFrame.Shadow.Raised)
        
        layout = QVBoxLayout(self)
        
        # Title
        title_label = QLabel(title)
        title_label.setStyleSheet("color: #666; font-size: 12px;")
        layout.addWidget(title_label)
        
        # Value
        self.value_label = QLabel(str(value))
        self.value_label.setStyleSheet("font-size: 24px; font-weight: bold;")
        layout.addWidget(self.value_label)
    
    def update_value(self, value):
        self.value_label.setText(str(value))

class ReportsView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Header with filters
        header_layout = QHBoxLayout()
        
        # Title
        title = QLabel("Reports & Analytics")
        title.setStyleSheet("font-size: 20px; font-weight: bold;")
        header_layout.addWidget(title)
        
        # Date range
        header_layout.addStretch()
        self.date_from = QDateEdit()
        self.date_from.setDate(QDate.currentDate().addDays(-30))
        self.date_to = QDateEdit()
        self.date_to.setDate(QDate.currentDate())
        
        header_layout.addWidget(QLabel("From:"))
        header_layout.addWidget(self.date_from)
        header_layout.addWidget(QLabel("To:"))
        header_layout.addWidget(self.date_to)
        
        # Update button
        update_btn = QPushButton("Update")
        update_btn.clicked.connect(self.update_reports)
        header_layout.addWidget(update_btn)
        
        layout.addLayout(header_layout)
        
        # Key statistics
        stats_layout = QHBoxLayout()
        
        self.total_revenue = StatisticWidget("Total Revenue", "$0")
        self.total_users = StatisticWidget("Total Users", "0")
        self.avg_session = StatisticWidget("Avg. Session Duration", "0h")
        self.peak_hours = StatisticWidget("Peak Hours", "0")
        
        stats_layout.addWidget(self.total_revenue)
        stats_layout.addWidget(self.total_users)
        stats_layout.addWidget(self.avg_session)
        stats_layout.addWidget(self.peak_hours)
        
        layout.addLayout(stats_layout)
        
        # Charts section
        charts_layout = QGridLayout()
        
        self.revenue_chart = ChartWidget("Revenue Trend")
        self.usage_chart = ChartWidget("Usage Statistics")
        
        charts_layout.addWidget(self.revenue_chart, 0, 0)
        charts_layout.addWidget(self.usage_chart, 0, 1)
        
        layout.addLayout(charts_layout)
        
        # Detailed reports tabs
        self.tab_widget = QTabWidget()
        
        # Financial report tab
        self.financial_table = QTableWidget()
        self.setup_financial_table()
        self.tab_widget.addTab(self.financial_table, "Financial Report")
        
        # Usage report tab
        self.usage_table = QTableWidget()
        self.setup_usage_table()
        self.tab_widget.addTab(self.usage_table, "Usage Report")
        
        # User activity tab
        self.activity_table = QTableWidget()
        self.setup_activity_table()
        self.tab_widget.addTab(self.activity_table, "User Activity")
        
        layout.addWidget(self.tab_widget)
        
        # Initial update
        self.update_reports()
    
    def setup_financial_table(self):
        self.financial_table.setColumnCount(6)
        self.financial_table.setHorizontalHeaderLabels([
            "Date", "Revenue", "Sessions",
            "Avg. Revenue/Session", "Products", "Total"
        ])
    
    def setup_usage_table(self):
        self.usage_table.setColumnCount(6)
        self.usage_table.setHorizontalHeaderLabels([
            "Computer", "Total Hours", "Sessions",
            "Peak Usage", "Maintenance", "Utilization"
        ])
    
    def setup_activity_table(self):
        self.activity_table.setColumnCount(6)
        self.activity_table.setHorizontalHeaderLabels([
            "User", "Total Time", "Sessions",
            "Avg. Session", "Total Spent", "Last Visit"
        ])
    
    def update_reports(self):
        """Update all reports with new data"""
        # Update key statistics (demo data)
        self.total_revenue.update_value("$2,450.00")
        self.total_users.update_value("156")
        self.avg_session.update_value("2.3h")
        self.peak_hours.update_value("14:00-18:00")
        
        # Update charts (demo data)
        revenue_data = [random.randint(50, 200) for _ in range(30)]
        usage_data = [random.randint(20, 100) for _ in range(30)]
        
        self.revenue_chart.set_data(revenue_data)
        self.usage_chart.set_data(usage_data)
        
        # Update financial report
        self.update_financial_report()
        self.update_usage_report()
        self.update_activity_report()
    
    def update_financial_report(self):
        """Update financial report table"""
        self.financial_table.setRowCount(0)
        
        # Demo data
        for i in range(30):
            row = self.financial_table.rowCount()
            self.financial_table.insertRow(row)
            
            date = QDate.currentDate().addDays(-i)
            revenue = random.randint(50, 200)
            sessions = random.randint(5, 20)
            avg_revenue = revenue / sessions
            products = random.randint(10, 50)
            
            self.financial_table.setItem(row, 0, QTableWidgetItem(date.toString("yyyy-MM-dd")))
            self.financial_table.setItem(row, 1, QTableWidgetItem(f"${revenue:.2f}"))
            self.financial_table.setItem(row, 2, QTableWidgetItem(str(sessions)))
            self.financial_table.setItem(row, 3, QTableWidgetItem(f"${avg_revenue:.2f}"))
            self.financial_table.setItem(row, 4, QTableWidgetItem(f"${products:.2f}"))
            self.financial_table.setItem(row, 5, QTableWidgetItem(f"${revenue + products:.2f}"))
    
    def update_usage_report(self):
        """Update usage report table"""
        self.usage_table.setRowCount(0)
        
        # Demo data
        for i in range(10):
            row = self.usage_table.rowCount()
            self.usage_table.insertRow(row)
            
            total_hours = random.randint(40, 200)
            sessions = random.randint(20, 100)
            peak = random.randint(60, 95)
            maintenance = random.randint(1, 5)
            utilization = random.randint(50, 90)
            
            self.usage_table.setItem(row, 0, QTableWidgetItem(f"Computer {i+1}"))
            self.usage_table.setItem(row, 1, QTableWidgetItem(f"{total_hours}h"))
            self.usage_table.setItem(row, 2, QTableWidgetItem(str(sessions)))
            self.usage_table.setItem(row, 3, QTableWidgetItem(f"{peak}%"))
            self.usage_table.setItem(row, 4, QTableWidgetItem(f"{maintenance}h"))
            self.usage_table.setItem(row, 5, QTableWidgetItem(f"{utilization}%"))
    
    def update_activity_report(self):
        """Update user activity report table"""
        self.activity_table.setRowCount(0)
        
        # Demo data
        users = ["John D.", "Jane S.", "Bob M.", "Alice W.", "Charlie P."]
        for user in users:
            row = self.activity_table.rowCount()
            self.activity_table.insertRow(row)
            
            total_time = random.randint(10, 100)
            sessions = random.randint(5, 50)
            avg_session = total_time / sessions
            total_spent = total_time * random.randint(3, 8)
            
            self.activity_table.setItem(row, 0, QTableWidgetItem(user))
            self.activity_table.setItem(row, 1, QTableWidgetItem(f"{total_time}h"))
            self.activity_table.setItem(row, 2, QTableWidgetItem(str(sessions)))
            self.activity_table.setItem(row, 3, QTableWidgetItem(f"{avg_session:.1f}h"))
            self.activity_table.setItem(row, 4, QTableWidgetItem(f"${total_spent:.2f}"))
            self.activity_table.setItem(row, 5, QTableWidgetItem("Today"))
