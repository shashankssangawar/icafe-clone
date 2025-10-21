from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QDialog, QFormLayout,
    QLineEdit, QComboBox, QMessageBox, QTabWidget
)
from PyQt6.QtCore import Qt

class NewUserDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("New User")
        self.setMinimumWidth(400)
        self.setup_ui()
    
    def setup_ui(self):
        layout = QFormLayout(self)
        
        # User details
        self.username = QLineEdit()
        self.email = QLineEdit()
        self.phone = QLineEdit()
        self.membership = QComboBox()
        self.membership.addItems(["Regular", "Student", "Premium"])
        
        layout.addRow("Username:", self.username)
        layout.addRow("Email:", self.email)
        layout.addRow("Phone:", self.phone)
        layout.addRow("Membership:", self.membership)
        
        # Buttons
        button_layout = QHBoxLayout()
        self.save_btn = QPushButton("Save")
        self.cancel_btn = QPushButton("Cancel")
        
        self.save_btn.clicked.connect(self.accept)
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addWidget(self.save_btn)
        button_layout.addWidget(self.cancel_btn)
        layout.addRow("", button_layout)

class UserManagementView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Header
        header_layout = QHBoxLayout()
        title = QLabel("User Management")
        title.setStyleSheet("font-size: 20px; font-weight: bold;")
        header_layout.addWidget(title)
        
        # Add User button
        new_user_btn = QPushButton("Add User")
        new_user_btn.clicked.connect(self.show_new_user_dialog)
        header_layout.addStretch()
        header_layout.addWidget(new_user_btn)
        
        layout.addLayout(header_layout)
        
        # Tab widget for different user views
        self.tab_widget = QTabWidget()
        self.tab_widget.addTab(self.create_active_users_tab(), "Active Users")
        self.tab_widget.addTab(self.create_membership_tab(), "Memberships")
        
        layout.addWidget(self.tab_widget)
        
        # Style the view
        self.style_widgets()
    
    def create_active_users_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Users table
        self.users_table = QTableWidget()
        self.users_table.setColumnCount(7)
        self.users_table.setHorizontalHeaderLabels([
            "Username", "Email", "Phone", "Membership",
            "Balance", "Last Visit", "Actions"
        ])
        
        # Set column widths
        self.users_table.setColumnWidth(0, 150)  # Username
        self.users_table.setColumnWidth(1, 200)  # Email
        self.users_table.setColumnWidth(2, 120)  # Phone
        self.users_table.setColumnWidth(3, 100)  # Membership
        self.users_table.setColumnWidth(4, 100)  # Balance
        self.users_table.setColumnWidth(5, 150)  # Last Visit
        self.users_table.setColumnWidth(6, 200)  # Actions
        
        layout.addWidget(self.users_table)
        
        # Add dummy data
        self.add_dummy_users()
        
        return tab
    
    def create_membership_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Membership plans table
        self.plans_table = QTableWidget()
        self.plans_table.setColumnCount(5)
        self.plans_table.setHorizontalHeaderLabels([
            "Plan Name", "Hourly Rate", "Benefits",
            "Active Users", "Actions"
        ])
        
        # Set column widths
        self.plans_table.setColumnWidth(0, 150)  # Plan Name
        self.plans_table.setColumnWidth(1, 100)  # Hourly Rate
        self.plans_table.setColumnWidth(2, 300)  # Benefits
        self.plans_table.setColumnWidth(3, 100)  # Active Users
        self.plans_table.setColumnWidth(4, 150)  # Actions
        
        layout.addWidget(self.plans_table)
        
        # Add dummy membership plans
        self.add_dummy_plans()
        
        return tab
    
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
    
    def show_new_user_dialog(self):
        dialog = NewUserDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            username = dialog.username.text()
            email = dialog.email.text()
            phone = dialog.phone.text()
            membership = dialog.membership.currentText()
            
            # Add new user to table
            self.add_user(username, email, phone, membership)
    
    def add_user(self, username, email, phone, membership):
        row = self.users_table.rowCount()
        self.users_table.insertRow(row)
        
        # Add user data
        self.users_table.setItem(row, 0, QTableWidgetItem(username))
        self.users_table.setItem(row, 1, QTableWidgetItem(email))
        self.users_table.setItem(row, 2, QTableWidgetItem(phone))
        self.users_table.setItem(row, 3, QTableWidgetItem(membership))
        self.users_table.setItem(row, 4, QTableWidgetItem("$0.00"))
        self.users_table.setItem(row, 5, QTableWidgetItem("Never"))
        
        # Add action buttons
        actions_widget = QWidget()
        actions_layout = QHBoxLayout(actions_widget)
        actions_layout.setContentsMargins(0, 0, 0, 0)
        
        edit_btn = QPushButton("Edit")
        delete_btn = QPushButton("Delete")
        
        edit_btn.clicked.connect(lambda: self.edit_user(row))
        delete_btn.clicked.connect(lambda: self.delete_user(row))
        
        actions_layout.addWidget(edit_btn)
        actions_layout.addWidget(delete_btn)
        
        self.users_table.setCellWidget(row, 6, actions_widget)
    
    def edit_user(self, row):
        # TODO: Implement user editing
        pass
    
    def delete_user(self, row):
        reply = QMessageBox.question(
            self, "Delete User",
            "Are you sure you want to delete this user?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.users_table.removeRow(row)
    
    def add_dummy_users(self):
        """Add some dummy users for demonstration"""
        self.add_user("john_doe", "john@example.com", "555-0123", "Regular")
        self.add_user("jane_smith", "jane@example.com", "555-0124", "Premium")
        self.add_user("bob_student", "bob@school.edu", "555-0125", "Student")
    
    def add_dummy_plans(self):
        """Add dummy membership plans"""
        plans = [
            ("Regular", "$5/hr", "Basic computer access", "45"),
            ("Student", "$3/hr", "Discounted rate, printing credits", "28"),
            ("Premium", "$8/hr", "Priority access, free snacks, unlimited printing", "15")
        ]
        
        for plan in plans:
            row = self.plans_table.rowCount()
            self.plans_table.insertRow(row)
            
            for col, value in enumerate(plan):
                self.plans_table.setItem(row, col, QTableWidgetItem(value))
            
            # Add action buttons
            actions_widget = QWidget()
            actions_layout = QHBoxLayout(actions_widget)
            actions_layout.setContentsMargins(0, 0, 0, 0)
            
            edit_btn = QPushButton("Edit")
            edit_btn.clicked.connect(lambda r=row: self.edit_plan(r))
            actions_layout.addWidget(edit_btn)
            
            self.plans_table.setCellWidget(row, 4, actions_widget)
    
    def edit_plan(self, row):
        # TODO: Implement plan editing
        pass
