#!/usr/bin/env python3
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from PyQt6.QtWidgets import QApplication
from client.client_app import ICafeClientApp
from dotenv import load_dotenv

def main():
    """Main entry point for the iCafe Manager application."""
    # Load environment variables
    load_dotenv()
    
    # Initialize Qt Application
    app = QApplication(sys.argv)
    app.setApplicationName("iCafe Manager")
    app.setOrganizationName("iCafe Solutions")
    
    # Create and show the main window
    main_window = ICafeClientApp()
    main_window.show()
    
    # Start the event loop
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
