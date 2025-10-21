from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
                             QTableWidgetItem, QPushButton, QLabel, QSpinBox,
                             QComboBox, QMessageBox)
from PyQt6.QtCore import Qt

class InventoryView(QWidget):
    """Inventory management view."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        
    def init_ui(self):
        """Initialize the UI."""
        layout = QVBoxLayout()
        
        # Header
        header_layout = QHBoxLayout()
        title = QLabel("Inventory Management")
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        # Add Item button
        add_btn = QPushButton("Add Item")
        add_btn.clicked.connect(self.add_item)
        header_layout.addWidget(add_btn)
        
        layout.addLayout(header_layout)
        
        # Filter section
        filter_layout = QHBoxLayout()
        
        # Category filter
        category_label = QLabel("Category:")
        self.category_combo = QComboBox()
        self.category_combo.addItems(["All", "Snacks", "Drinks", "Accessories"])
        filter_layout.addWidget(category_label)
        filter_layout.addWidget(self.category_combo)
        
        # Stock filter
        stock_label = QLabel("Stock Level:")
        self.stock_combo = QComboBox()
        self.stock_combo.addItems(["All", "Low Stock", "Out of Stock"])
        filter_layout.addWidget(stock_label)
        filter_layout.addWidget(self.stock_combo)
        
        filter_layout.addStretch()
        layout.addLayout(filter_layout)
        
        # Inventory table
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "ID", "Name", "Category", "Stock", "Price", "Actions"
        ])
        self.table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.table)
        
        self.setLayout(layout)
        self.load_inventory()
    
    def load_inventory(self):
        """Load inventory data into table."""
        # Sample data - replace with actual data from database
        sample_data = [
            (1, "Coffee", "Drinks", 100, 2.50),
            (2, "Chips", "Snacks", 50, 1.00),
            (3, "USB Drive", "Accessories", 20, 10.00),
            (4, "Soda", "Drinks", 150, 1.50),
            (5, "Cookies", "Snacks", 75, 1.25)
        ]
        
        self.table.setRowCount(len(sample_data))
        
        for row, (id_, name, category, stock, price) in enumerate(sample_data):
            self.table.setItem(row, 0, QTableWidgetItem(str(id_)))
            self.table.setItem(row, 1, QTableWidgetItem(name))
            self.table.setItem(row, 2, QTableWidgetItem(category))
            self.table.setItem(row, 3, QTableWidgetItem(str(stock)))
            self.table.setItem(row, 4, QTableWidgetItem(f"${price:.2f}"))
            
            # Actions
            actions_layout = QHBoxLayout()
            edit_btn = QPushButton("Edit")
            delete_btn = QPushButton("Delete")
            
            edit_btn.clicked.connect(lambda _, r=row: self.edit_item(r))
            delete_btn.clicked.connect(lambda _, r=row: self.delete_item(r))
            
            actions_widget = QWidget()
            actions_layout.addWidget(edit_btn)
            actions_layout.addWidget(delete_btn)
            actions_layout.setContentsMargins(0, 0, 0, 0)
            actions_widget.setLayout(actions_layout)
            
            self.table.setCellWidget(row, 5, actions_widget)
    
    def add_item(self):
        """Add new inventory item."""
        # Implement add item functionality
        QMessageBox.information(
            self,
            "Add Item",
            "Add item functionality to be implemented"
        )
    
    def edit_item(self, row):
        """Edit inventory item."""
        item_id = self.table.item(row, 0).text()
        QMessageBox.information(
            self,
            "Edit Item",
            f"Edit item {item_id} functionality to be implemented"
        )
    
    def delete_item(self, row):
        """Delete inventory item."""
        item_id = self.table.item(row, 0).text()
        reply = QMessageBox.question(
            self,
            "Delete Item",
            f"Are you sure you want to delete item {item_id}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.table.removeRow(row)
