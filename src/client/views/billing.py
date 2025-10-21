from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QDialog, QFormLayout,
    QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox,
    QTabWidget, QMessageBox, QFrame
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor
from datetime import datetime

class PaymentDialog(QDialog):
    def __init__(self, amount, parent=None):
        super().__init__(parent)
        self.amount = amount
        self.setWindowTitle("Process Payment")
        self.setMinimumWidth(400)
        self.setup_ui()
    
    def setup_ui(self):
        layout = QFormLayout(self)
        
        # Amount display
        amount_label = QLabel(f"Amount Due: ${self.amount:.2f}")
        amount_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addRow(amount_label)
        
        # Payment method
        self.payment_method = QComboBox()
        self.payment_method.addItems(["Cash", "Credit Card", "Debit Card", "Digital Wallet"])
        layout.addRow("Payment Method:", self.payment_method)
        
        # Amount received (for cash payments)
        self.amount_received = QDoubleSpinBox()
        self.amount_received.setRange(0, 9999.99)
        self.amount_received.setValue(self.amount)
        self.amount_received.setPrefix("$")
        layout.addRow("Amount Received:", self.amount_received)
        
        # Change display
        self.change_label = QLabel("Change: $0.00")
        layout.addRow(self.change_label)
        
        # Connect signals
        self.amount_received.valueChanged.connect(self.calculate_change)
        self.payment_method.currentTextChanged.connect(self.on_payment_method_change)
        
        # Buttons
        button_layout = QHBoxLayout()
        self.process_btn = QPushButton("Process Payment")
        self.cancel_btn = QPushButton("Cancel")
        
        self.process_btn.clicked.connect(self.accept)
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addWidget(self.process_btn)
        button_layout.addWidget(self.cancel_btn)
        layout.addRow("", button_layout)
    
    def calculate_change(self):
        change = self.amount_received.value() - self.amount
        self.change_label.setText(f"Change: ${change:.2f}")
    
    def on_payment_method_change(self, method):
        # Only show amount received for cash payments
        is_cash = method == "Cash"
        self.amount_received.setEnabled(is_cash)
        self.change_label.setVisible(is_cash)

class BillingView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Header
        header_layout = QHBoxLayout()
        title = QLabel("Billing & Payments")
        title.setStyleSheet("font-size: 20px; font-weight: bold;")
        header_layout.addWidget(title)
        
        # Quick action buttons
        new_invoice_btn = QPushButton("New Invoice")
        new_invoice_btn.clicked.connect(self.create_new_invoice)
        header_layout.addStretch()
        header_layout.addWidget(new_invoice_btn)
        
        layout.addLayout(header_layout)
        
        # Tab widget
        self.tab_widget = QTabWidget()
        self.tab_widget.addTab(self.create_active_sessions_tab(), "Active Sessions")
        self.tab_widget.addTab(self.create_invoices_tab(), "Invoices")
        self.tab_widget.addTab(self.create_pricing_tab(), "Pricing")
        
        layout.addWidget(self.tab_widget)
    
    def create_active_sessions_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Active sessions table
        self.sessions_table = QTableWidget()
        self.sessions_table.setColumnCount(7)
        self.sessions_table.setHorizontalHeaderLabels([
            "Computer", "User", "Start Time", "Duration",
            "Rate", "Amount", "Actions"
        ])
        
        # Set column widths
        self.sessions_table.setColumnWidth(0, 100)  # Computer
        self.sessions_table.setColumnWidth(1, 150)  # User
        self.sessions_table.setColumnWidth(2, 150)  # Start Time
        self.sessions_table.setColumnWidth(3, 100)  # Duration
        self.sessions_table.setColumnWidth(4, 100)  # Rate
        self.sessions_table.setColumnWidth(5, 100)  # Amount
        self.sessions_table.setColumnWidth(6, 200)  # Actions
        
        layout.addWidget(self.sessions_table)
        
        # Add dummy data
        self.add_dummy_sessions()
        
        return tab
    
    def create_invoices_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Invoices table
        self.invoices_table = QTableWidget()
        self.invoices_table.setColumnCount(7)
        self.invoices_table.setHorizontalHeaderLabels([
            "Invoice #", "User", "Date", "Items",
            "Total", "Status", "Actions"
        ])
        
        # Set column widths
        self.invoices_table.setColumnWidth(0, 100)  # Invoice #
        self.invoices_table.setColumnWidth(1, 150)  # User
        self.invoices_table.setColumnWidth(2, 150)  # Date
        self.invoices_table.setColumnWidth(3, 200)  # Items
        self.invoices_table.setColumnWidth(4, 100)  # Total
        self.invoices_table.setColumnWidth(5, 100)  # Status
        self.invoices_table.setColumnWidth(6, 200)  # Actions
        
        layout.addWidget(self.invoices_table)
        
        # Add dummy data
        self.add_dummy_invoices()
        
        return tab
    
    def create_pricing_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Pricing table
        self.pricing_table = QTableWidget()
        self.pricing_table.setColumnCount(5)
        self.pricing_table.setHorizontalHeaderLabels([
            "Plan", "Hourly Rate", "Daily Rate",
            "Weekly Rate", "Actions"
        ])
        
        # Set column widths
        self.pricing_table.setColumnWidth(0, 150)  # Plan
        self.pricing_table.setColumnWidth(1, 100)  # Hourly Rate
        self.pricing_table.setColumnWidth(2, 100)  # Daily Rate
        self.pricing_table.setColumnWidth(3, 100)  # Weekly Rate
        self.pricing_table.setColumnWidth(4, 150)  # Actions
        
        layout.addWidget(self.pricing_table)
        
        # Add dummy pricing data
        self.add_dummy_pricing()
        
        return tab
    
    def add_dummy_sessions(self):
        """Add dummy active sessions for demonstration"""
        sessions = [
            ("Computer 1", "John Doe", "2:30 PM", "1h 30m", "$5/hr", "$7.50"),
            ("Computer 5", "Jane Smith", "3:15 PM", "45m", "$3/hr", "$2.25")
        ]
        
        for session in sessions:
            row = self.sessions_table.rowCount()
            self.sessions_table.insertRow(row)
            
            for col, value in enumerate(session):
                self.sessions_table.setItem(row, col, QTableWidgetItem(value))
            
            # Add action buttons
            actions_widget = QWidget()
            actions_layout = QHBoxLayout(actions_widget)
            actions_layout.setContentsMargins(0, 0, 0, 0)
            
            pay_btn = QPushButton("Pay")
            pay_btn.clicked.connect(lambda r=row: self.process_payment(r))
            actions_layout.addWidget(pay_btn)
            
            self.sessions_table.setCellWidget(row, 6, actions_widget)
    
    def add_dummy_invoices(self):
        """Add dummy invoices for demonstration"""
        invoices = [
            ("INV-001", "John Doe", "2023-10-01", "Computer Usage (2h)", "$10.00", "Paid"),
            ("INV-002", "Jane Smith", "2023-10-02", "Computer Usage (1h), Printing", "$8.50", "Pending")
        ]
        
        for invoice in invoices:
            row = self.invoices_table.rowCount()
            self.invoices_table.insertRow(row)
            
            for col, value in enumerate(invoice):
                item = QTableWidgetItem(value)
                if col == 5:  # Status column
                    if value == "Paid":
                        item.setForeground(QColor("#4CAF50"))
                    else:
                        item.setForeground(QColor("#FFC107"))
                self.invoices_table.setItem(row, col, item)
            
            # Add action buttons
            actions_widget = QWidget()
            actions_layout = QHBoxLayout(actions_widget)
            actions_layout.setContentsMargins(0, 0, 0, 0)
            
            view_btn = QPushButton("View")
            view_btn.clicked.connect(lambda r=row: self.view_invoice(r))
            actions_layout.addWidget(view_btn)
            
            self.invoices_table.setCellWidget(row, 6, actions_widget)
    
    def add_dummy_pricing(self):
        """Add dummy pricing plans for demonstration"""
        plans = [
            ("Regular", "$5.00", "$40.00", "$150.00"),
            ("Student", "$3.00", "$25.00", "$90.00"),
            ("Premium", "$8.00", "$60.00", "$200.00")
        ]
        
        for plan in plans:
            row = self.pricing_table.rowCount()
            self.pricing_table.insertRow(row)
            
            for col, value in enumerate(plan):
                self.pricing_table.setItem(row, col, QTableWidgetItem(value))
            
            # Add action buttons
            actions_widget = QWidget()
            actions_layout = QHBoxLayout(actions_widget)
            actions_layout.setContentsMargins(0, 0, 0, 0)
            
            edit_btn = QPushButton("Edit")
            edit_btn.clicked.connect(lambda r=row: self.edit_pricing(r))
            actions_layout.addWidget(edit_btn)
            
            self.pricing_table.setCellWidget(row, 4, actions_widget)
    
    def process_payment(self, row):
        amount = float(self.sessions_table.item(row, 5).text().replace("$", ""))
        dialog = PaymentDialog(amount, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            QMessageBox.information(self, "Success", "Payment processed successfully!")
            self.sessions_table.removeRow(row)
    
    def create_new_invoice(self):
        # TODO: Implement new invoice creation
        pass
    
    def view_invoice(self, row):
        # TODO: Implement invoice viewing
        pass
    
    def edit_pricing(self, row):
        # TODO: Implement pricing editing
        pass
