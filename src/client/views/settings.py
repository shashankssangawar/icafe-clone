from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTabWidget, QFormLayout, QLineEdit,
    QSpinBox, QCheckBox, QComboBox, QFrame, QFileDialog,
    QMessageBox, QGroupBox
)
from PyQt6.QtCore import Qt, QSettings
import json
import os

class SettingsGroup(QGroupBox):
    def __init__(self, title, parent=None):
        super().__init__(title, parent)
        self.layout = QFormLayout(self)
        self.layout.setSpacing(10)
        self.layout.setContentsMargins(15, 15, 15, 15)

class SettingsView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.settings = QSettings('iCafe', 'iCafe Manager')
        self.setup_ui()
        self.load_settings()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Header
        header_layout = QHBoxLayout()
        title = QLabel("Settings")
        title.setStyleSheet("font-size: 20px; font-weight: bold;")
        header_layout.addWidget(title)
        
        # Save and Reset buttons
        header_layout.addStretch()
        self.save_btn = QPushButton("Save Changes")
        self.reset_btn = QPushButton("Reset to Default")
        
        self.save_btn.clicked.connect(self.save_settings)
        self.reset_btn.clicked.connect(self.reset_settings)
        
        header_layout.addWidget(self.save_btn)
        header_layout.addWidget(self.reset_btn)
        
        layout.addLayout(header_layout)
        
        # Settings tabs
        self.tab_widget = QTabWidget()
        
        # General settings
        general_tab = QWidget()
        general_layout = QVBoxLayout(general_tab)
        
        # Cafe Information
        cafe_group = SettingsGroup("Cafe Information")
        self.cafe_name = QLineEdit()
        self.cafe_address = QLineEdit()
        self.cafe_phone = QLineEdit()
        self.cafe_email = QLineEdit()
        
        cafe_group.layout.addRow("Cafe Name:", self.cafe_name)
        cafe_group.layout.addRow("Address:", self.cafe_address)
        cafe_group.layout.addRow("Phone:", self.cafe_phone)
        cafe_group.layout.addRow("Email:", self.cafe_email)
        
        general_layout.addWidget(cafe_group)
        
        # Business Hours
        hours_group = SettingsGroup("Business Hours")
        self.opening_time = QComboBox()
        self.closing_time = QComboBox()
        
        # Add time options
        times = [f"{h:02d}:00" for h in range(24)]
        self.opening_time.addItems(times)
        self.closing_time.addItems(times)
        
        hours_group.layout.addRow("Opening Time:", self.opening_time)
        hours_group.layout.addRow("Closing Time:", self.closing_time)
        
        general_layout.addWidget(hours_group)
        
        # System Settings
        system_group = SettingsGroup("System Settings")
        self.auto_backup = QCheckBox("Enable automatic backup")
        self.backup_interval = QSpinBox()
        self.backup_interval.setSuffix(" days")
        self.backup_interval.setRange(1, 30)
        
        system_group.layout.addRow(self.auto_backup)
        system_group.layout.addRow("Backup Interval:", self.backup_interval)
        
        general_layout.addWidget(system_group)
        
        # Add stretch to push everything to the top
        general_layout.addStretch()
        
        # Billing Settings tab
        billing_tab = QWidget()
        billing_layout = QVBoxLayout(billing_tab)
        
        # Rate Settings
        rate_group = SettingsGroup("Default Rates")
        self.default_rate = QSpinBox()
        self.default_rate.setPrefix("$")
        self.default_rate.setSuffix("/hour")
        self.default_rate.setRange(1, 100)
        
        self.student_discount = QSpinBox()
        self.student_discount.setSuffix("%")
        self.student_discount.setRange(0, 50)
        
        self.member_discount = QSpinBox()
        self.member_discount.setSuffix("%")
        self.member_discount.setRange(0, 50)
        
        rate_group.layout.addRow("Default Rate:", self.default_rate)
        rate_group.layout.addRow("Student Discount:", self.student_discount)
        rate_group.layout.addRow("Member Discount:", self.member_discount)
        
        billing_layout.addWidget(rate_group)
        
        # Payment Settings
        payment_group = SettingsGroup("Payment Settings")
        self.enable_cash = QCheckBox("Accept Cash Payments")
        self.enable_card = QCheckBox("Accept Card Payments")
        self.enable_digital = QCheckBox("Accept Digital Payments")
        self.tax_rate = QSpinBox()
        self.tax_rate.setSuffix("%")
        self.tax_rate.setRange(0, 30)
        
        payment_group.layout.addRow(self.enable_cash)
        payment_group.layout.addRow(self.enable_card)
        payment_group.layout.addRow(self.enable_digital)
        payment_group.layout.addRow("Tax Rate:", self.tax_rate)
        
        billing_layout.addWidget(payment_group)
        billing_layout.addStretch()
        
        # Network Settings tab
        network_tab = QWidget()
        network_layout = QVBoxLayout(network_tab)
        
        # Server Settings
        server_group = SettingsGroup("Server Settings")
        self.server_host = QLineEdit()
        self.server_port = QSpinBox()
        self.server_port.setRange(1024, 65535)
        
        server_group.layout.addRow("Server Host:", self.server_host)
        server_group.layout.addRow("Server Port:", self.server_port)
        
        network_layout.addWidget(server_group)
        
        # Network Security
        security_group = SettingsGroup("Security Settings")
        self.enable_ssl = QCheckBox("Enable SSL/TLS")
        self.cert_file = QLineEdit()
        self.cert_browse = QPushButton("Browse")
        
        cert_layout = QHBoxLayout()
        cert_layout.addWidget(self.cert_file)
        cert_layout.addWidget(self.cert_browse)
        
        security_group.layout.addRow(self.enable_ssl)
        security_group.layout.addRow("Certificate File:", cert_layout)
        
        self.cert_browse.clicked.connect(self.browse_certificate)
        
        network_layout.addWidget(security_group)
        network_layout.addStretch()
        
        # Add all tabs
        self.tab_widget.addTab(general_tab, "General")
        self.tab_widget.addTab(billing_tab, "Billing")
        self.tab_widget.addTab(network_tab, "Network")
        
        layout.addWidget(self.tab_widget)
        
        # Style the view
        self.style_widgets()
    
    def style_widgets(self):
        self.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #ccc;
                border-radius: 5px;
                margin-top: 1ex;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 3px 0 3px;
            }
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
            QLineEdit, QSpinBox, QComboBox {
                padding: 5px;
                border: 1px solid #ccc;
                border-radius: 4px;
            }
        """)
    
    def load_settings(self):
        """Load saved settings"""
        # General settings
        self.cafe_name.setText(self.settings.value('cafe/name', ''))
        self.cafe_address.setText(self.settings.value('cafe/address', ''))
        self.cafe_phone.setText(self.settings.value('cafe/phone', ''))
        self.cafe_email.setText(self.settings.value('cafe/email', ''))
        
        self.opening_time.setCurrentText(self.settings.value('hours/opening', '09:00'))
        self.closing_time.setCurrentText(self.settings.value('hours/closing', '22:00'))
        
        self.auto_backup.setChecked(self.settings.value('system/auto_backup', True, type=bool))
        self.backup_interval.setValue(self.settings.value('system/backup_interval', 7, type=int))
        
        # Billing settings
        self.default_rate.setValue(self.settings.value('billing/default_rate', 5, type=int))
        self.student_discount.setValue(self.settings.value('billing/student_discount', 20, type=int))
        self.member_discount.setValue(self.settings.value('billing/member_discount', 15, type=int))
        
        self.enable_cash.setChecked(self.settings.value('payment/cash', True, type=bool))
        self.enable_card.setChecked(self.settings.value('payment/card', True, type=bool))
        self.enable_digital.setChecked(self.settings.value('payment/digital', True, type=bool))
        self.tax_rate.setValue(self.settings.value('payment/tax_rate', 10, type=int))
        
        # Network settings
        self.server_host.setText(self.settings.value('network/host', 'localhost'))
        self.server_port.setValue(self.settings.value('network/port', 5000, type=int))
        self.enable_ssl.setChecked(self.settings.value('network/ssl', False, type=bool))
        self.cert_file.setText(self.settings.value('network/cert_file', ''))
    
    def save_settings(self):
        """Save current settings"""
        # General settings
        self.settings.setValue('cafe/name', self.cafe_name.text())
        self.settings.setValue('cafe/address', self.cafe_address.text())
        self.settings.setValue('cafe/phone', self.cafe_phone.text())
        self.settings.setValue('cafe/email', self.cafe_email.text())
        
        self.settings.setValue('hours/opening', self.opening_time.currentText())
        self.settings.setValue('hours/closing', self.closing_time.currentText())
        
        self.settings.setValue('system/auto_backup', self.auto_backup.isChecked())
        self.settings.setValue('system/backup_interval', self.backup_interval.value())
        
        # Billing settings
        self.settings.setValue('billing/default_rate', self.default_rate.value())
        self.settings.setValue('billing/student_discount', self.student_discount.value())
        self.settings.setValue('billing/member_discount', self.member_discount.value())
        
        self.settings.setValue('payment/cash', self.enable_cash.isChecked())
        self.settings.setValue('payment/card', self.enable_card.isChecked())
        self.settings.setValue('payment/digital', self.enable_digital.isChecked())
        self.settings.setValue('payment/tax_rate', self.tax_rate.value())
        
        # Network settings
        self.settings.setValue('network/host', self.server_host.text())
        self.settings.setValue('network/port', self.server_port.value())
        self.settings.setValue('network/ssl', self.enable_ssl.isChecked())
        self.settings.setValue('network/cert_file', self.cert_file.text())
        
        self.settings.sync()
        QMessageBox.information(self, "Success", "Settings saved successfully!")
    
    def reset_settings(self):
        """Reset settings to default values"""
        reply = QMessageBox.question(
            self, "Reset Settings",
            "Are you sure you want to reset all settings to default values?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.settings.clear()
            self.load_settings()
            QMessageBox.information(self, "Success", "Settings reset to default values!")
    
    def browse_certificate(self):
        """Browse for SSL certificate file"""
        filename, _ = QFileDialog.getOpenFileName(
            self,
            "Select SSL Certificate",
            "",
            "Certificate Files (*.pem *.crt);;All Files (*.*)"
        )
        
        if filename:
            self.cert_file.setText(filename)
