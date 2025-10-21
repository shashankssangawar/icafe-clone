from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QStackedWidget, QMessageBox
)
from PyQt6.QtCore import Qt
from .views.login import LoginView
from .views.dashboard import DashboardView
from .views.user_management import UserManagementView
from .views.session_management import SessionManagementView
from .views.billing import BillingView
from .views.monitoring import MonitoringView
from .views.inventory import InventoryView
from .views.reports import ReportsView
from .views.settings import SettingsView

class ICafeClientApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("iCafe Manager")
        self.setMinimumSize(1200, 800)
        
        # Initialize the main widget and layout
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QHBoxLayout(self.central_widget)
        
        # Create the main content area first
        self.content_stack = QStackedWidget()
        
        # Initialize views
        self.initialize_views()
        
        # Create the sidebar for navigation
        self.setup_sidebar()
        
        # Add the stacked widget to layout
        self.layout.addWidget(self.content_stack)
        
        # Apply global styles
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f5f5;
            }
            QStackedWidget {
                background-color: #f5f5f5;
            }
        """)
        
        # Start with login view
        self.show_login()
    
    def setup_sidebar(self):
        sidebar = QWidget()
        sidebar.setMaximumWidth(200)
        sidebar.setStyleSheet("""
            QWidget {
                background-color: #ffffff;
                border-right: 1px solid #e0e0e0;
            }
        """)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setSpacing(2)
        sidebar_layout.setContentsMargins(5, 10, 5, 10)
        
        # Add navigation buttons
        self.nav_buttons = {
            'dashboard': QPushButton("Dashboard"),
            'users': QPushButton("User Management"),
            'sessions': QPushButton("Session Management"),
            'billing': QPushButton("Billing"),
            'monitoring': QPushButton("System Monitoring"),
            'inventory': QPushButton("Inventory"),
            'reports': QPushButton("Reports"),
            'settings': QPushButton("Settings"),
            'logout': QPushButton("Logout")
        }
        
        # Connect button signals
        self.nav_buttons['dashboard'].clicked.connect(lambda: self.content_stack.setCurrentWidget(self.views['dashboard']))
        self.nav_buttons['users'].clicked.connect(lambda: self.content_stack.setCurrentWidget(self.views['users']))
        self.nav_buttons['sessions'].clicked.connect(lambda: self.content_stack.setCurrentWidget(self.views['sessions']))
        self.nav_buttons['billing'].clicked.connect(lambda: self.content_stack.setCurrentWidget(self.views['billing']))
        self.nav_buttons['monitoring'].clicked.connect(lambda: self.content_stack.setCurrentWidget(self.views['monitoring']))
        self.nav_buttons['inventory'].clicked.connect(lambda: self.content_stack.setCurrentWidget(self.views['inventory']))
        self.nav_buttons['reports'].clicked.connect(lambda: self.content_stack.setCurrentWidget(self.views['reports']))
        self.nav_buttons['settings'].clicked.connect(lambda: self.content_stack.setCurrentWidget(self.views['settings']))
        self.nav_buttons['logout'].clicked.connect(self.handle_logout)
        
        # Style the buttons
        for button in self.nav_buttons.values():
            button.setMinimumHeight(40)
            button.setStyleSheet("""
                QPushButton {
                    text-align: left;
                    padding: 10px;
                    border: none;
                    border-radius: 5px;
                    margin: 2px;
                    font-size: 14px;
                }
                QPushButton:hover {
                    background-color: #2196F3;
                    color: white;
                }
                QPushButton:pressed {
                    background-color: #1976D2;
                }
            """)
            sidebar_layout.addWidget(button)
            button.setVisible(False)  # Hide initially until login
        
        sidebar_layout.addStretch()
        self.layout.insertWidget(0, sidebar)  # Add sidebar at the beginning
    
    def initialize_views(self):
        """Initialize all views and add them to the stack"""
        # Initialize all main views
        self.login_view = LoginView(self)
        self.login_view.login_successful.connect(self.handle_login_success)
        
        self.dashboard_view = DashboardView(self)
        self.user_management_view = UserManagementView(self)
        self.session_management_view = SessionManagementView(self)
        self.billing_view = BillingView(self)
        self.monitoring_view = MonitoringView(self)
        self.inventory_view = InventoryView(self)
        self.reports_view = ReportsView(self)
        self.settings_view = SettingsView(self)
        
        # Store views in a dictionary for easy access
        self.views = {
            'login': self.login_view,
            'dashboard': self.dashboard_view,
            'users': self.user_management_view,
            'sessions': self.session_management_view,
            'billing': self.billing_view,
            'monitoring': self.monitoring_view,
            'inventory': self.inventory_view,
            'reports': self.reports_view,
            'settings': self.settings_view
        }
        
        # Add all views to the stack
        for view in self.views.values():
            self.content_stack.addWidget(view)
    
    def show_login(self):
        """Switch to login view and hide navigation"""
        self.content_stack.setCurrentWidget(self.views['login'])
        for button in self.nav_buttons.values():
            button.setVisible(False)
    
    def show_dashboard(self):
        """Switch to dashboard and show navigation"""
        self.content_stack.setCurrentWidget(self.views['dashboard'])
        for button in self.nav_buttons.values():
            button.setVisible(True)
    
    def handle_login_success(self, user_data):
        """Handle successful login"""
        self.user_data = user_data
        self.show_dashboard()
        # Update the window title with username
        self.setWindowTitle(f"iCafe Manager - {user_data['username']}")
    
    def handle_logout(self):
        """Handle logout action"""
        self.user_data = None
        self.setWindowTitle("iCafe Manager")
        self.show_login()
    
    def closeEvent(self, event):
        """Handle application closure"""
        reply = QMessageBox.question(
            self, 'Exit',
            'Are you sure you want to exit?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            event.accept()
        else:
            event.ignore()
