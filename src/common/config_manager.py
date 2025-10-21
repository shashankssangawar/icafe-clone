from PyQt6.QtCore import QSettings
import os
import json
from typing import Any, Dict, Optional
from pathlib import Path

class ConfigManager:
    """Manages application configuration using QSettings and JSON files."""
    
    # Default configuration values
    DEFAULT_CONFIG = {
        "cafe": {
            "name": "iCafe",
            "address": "",
            "phone": "",
            "email": "",
            "currency": "USD",
            "tax_rate": 0.0
        },
        "billing": {
            "default_rate": 5.0,
            "minimum_time": 30,  # minutes
            "time_blocks": 30,   # minutes
            "student_discount": 20.0,
            "member_discount": 15.0
        },
        "server": {
            "host": "localhost",
            "port": 5000,
            "ssl_enabled": False,
            "max_connections": 100
        },
        "security": {
            "session_timeout": 30,  # minutes
            "max_login_attempts": 3,
            "password_expiry_days": 90
        },
        "backup": {
            "enabled": True,
            "interval": 24,  # hours
            "keep_days": 30,
            "path": "backups/"
        },
        "ui": {
            "theme": "light",
            "language": "en",
            "date_format": "yyyy-MM-dd",
            "time_format": "HH:mm:ss"
        }
    }

    def __init__(self, organization: str = "iCafe", application: str = "iCafeManager"):
        """Initialize configuration manager."""
        self.settings = QSettings(organization, application)
        self.config_file = Path("config/settings.json")
        self.load_config()

    def load_config(self) -> None:
        """Load configuration from both QSettings and JSON file."""
        # Ensure config directory exists
        self.config_file.parent.mkdir(parents=True, exist_ok=True)

        # Load from JSON file if it exists
        if self.config_file.exists():
            with open(self.config_file, 'r') as f:
                file_config = json.load(f)
        else:
            file_config = {}

        # Merge with default config
        self.config = self._merge_configs(self.DEFAULT_CONFIG, file_config)

        # Load any overrides from QSettings
        for key in self.config.keys():
            value = self.settings.value(key)
            if value is not None:
                self.config[key] = value

    def save_config(self) -> None:
        """Save configuration to both QSettings and JSON file."""
        # Save to JSON file
        with open(self.config_file, 'w') as f:
            json.dump(self.config, f, indent=4)

        # Save to QSettings
        for key, value in self.config.items():
            self.settings.setValue(key, value)
        self.settings.sync()

    def get(self, section: str, key: str, default: Any = None) -> Any:
        """Get configuration value."""
        try:
            return self.config[section][key]
        except KeyError:
            return default

    def set(self, section: str, key: str, value: Any) -> None:
        """Set configuration value."""
        if section not in self.config:
            self.config[section] = {}
        self.config[section][key] = value
        self.save_config()

    def get_section(self, section: str) -> Dict[str, Any]:
        """Get entire configuration section."""
        return self.config.get(section, {})

    def reset_section(self, section: str) -> None:
        """Reset section to default values."""
        if section in self.DEFAULT_CONFIG:
            self.config[section] = self.DEFAULT_CONFIG[section].copy()
            self.save_config()

    def reset_all(self) -> None:
        """Reset all configuration to default values."""
        self.config = self.DEFAULT_CONFIG.copy()
        self.save_config()

    @staticmethod
    def _merge_configs(default: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
        """Deep merge two configuration dictionaries."""
        result = default.copy()
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = ConfigManager._merge_configs(result[key], value)
            else:
                result[key] = value
        return result

    def export_config(self, filepath: str) -> None:
        """Export configuration to a JSON file."""
        with open(filepath, 'w') as f:
            json.dump(self.config, f, indent=4)

    def import_config(self, filepath: str) -> None:
        """Import configuration from a JSON file."""
        if os.path.exists(filepath):
            with open(filepath, 'r') as f:
                imported_config = json.load(f)
            self.config = self._merge_configs(self.DEFAULT_CONFIG, imported_config)
            self.save_config()

# Example usage:
if __name__ == "__main__":
    config = ConfigManager()
    
    # Get configuration values
    cafe_name = config.get("cafe", "name")
    default_rate = config.get("billing", "default_rate")
    
    # Set configuration values
    config.set("cafe", "name", "My iCafe")
    config.set("billing", "default_rate", 6.0)
    
    # Get entire section
    billing_config = config.get_section("billing")
    
    # Reset section to defaults
    config.reset_section("billing")
    
    # Export/Import configuration
    config.export_config("config_backup.json")
    config.import_config("config_backup.json")
