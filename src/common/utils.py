import os
import json
import hashlib
import datetime
from decimal import Decimal
import bcrypt
from typing import Dict, Any, Optional

class TimeUtils:
    @staticmethod
    def format_duration(minutes: int) -> str:
        """Convert minutes to human-readable duration."""
        hours = minutes // 60
        remaining_minutes = minutes % 60
        return f"{hours}h {remaining_minutes:02d}m"
    
    @staticmethod
    def calculate_duration(start_time: datetime.datetime,
                         end_time: Optional[datetime.datetime] = None) -> int:
        """Calculate duration in minutes between two timestamps."""
        if end_time is None:
            end_time = datetime.datetime.now()
        delta = end_time - start_time
        return int(delta.total_seconds() / 60)

class PriceUtils:
    @staticmethod
    def calculate_session_cost(duration_minutes: int, rate_per_hour: float,
                             discount_percent: float = 0) -> float:
        """Calculate session cost with optional discount."""
        hours = duration_minutes / 60
        base_cost = hours * rate_per_hour
        discount = base_cost * (discount_percent / 100)
        return round(base_cost - discount, 2)
    
    @staticmethod
    def format_currency(amount: float) -> str:
        """Format amount as currency string."""
        return f"${amount:.2f}"

class SecurityUtils:
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash password using bcrypt."""
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')
    
    @staticmethod
    def verify_password(password: str, hashed_password: str) -> bool:
        """Verify password against hash."""
        return bcrypt.checkpw(
            password.encode('utf-8'),
            hashed_password.encode('utf-8')
        )
    
    @staticmethod
    def generate_session_id() -> str:
        """Generate unique session identifier."""
        unique_string = f"{datetime.datetime.now()}-{os.urandom(8).hex()}"
        return hashlib.sha256(unique_string.encode()).hexdigest()[:12]

class ConfigManager:
    def __init__(self, config_file: str):
        self.config_file = config_file
        self.config = self.load_config()
    
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from file."""
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r') as f:
                return json.load(f)
        return {}
    
    def save_config(self) -> None:
        """Save configuration to file."""
        os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
        with open(self.config_file, 'w') as f:
            json.dump(self.config, f, indent=4)
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value."""
        return self.config.get(key, default)
    
    def set(self, key: str, value: Any) -> None:
        """Set configuration value."""
        self.config[key] = value
        self.save_config()

class ValidationUtils:
    @staticmethod
    def validate_email(email: str) -> bool:
        """Validate email format."""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    @staticmethod
    def validate_phone(phone: str) -> bool:
        """Validate phone number format."""
        import re
        pattern = r'^\+?1?\d{9,15}$'
        return bool(re.match(pattern, phone))
    
    @staticmethod
    def validate_ip_address(ip: str) -> bool:
        """Validate IP address format."""
        import re
        pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
        if not re.match(pattern, ip):
            return False
        return all(0 <= int(x) <= 255 for x in ip.split('.'))

class SystemUtils:
    @staticmethod
    def get_system_info() -> Dict[str, Any]:
        """Get system information."""
        import psutil
        
        return {
            'cpu_percent': psutil.cpu_percent(interval=1),
            'memory_percent': psutil.virtual_memory().percent,
            'disk_usage': psutil.disk_usage('/').percent,
            'network_interfaces': psutil.net_if_addrs()
        }
    
    @staticmethod
    def format_bytes(bytes_: int) -> str:
        """Format bytes to human-readable size."""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes_ < 1024:
                return f"{bytes_:.2f} {unit}"
            bytes_ /= 1024
        return f"{bytes_:.2f} PB"

# Example usage:
if __name__ == "__main__":
    # Time utilities
    duration = TimeUtils.format_duration(125)  # "2h 05m"
    
    # Price calculation
    cost = PriceUtils.calculate_session_cost(125, 5.0, 10)  # $9.38
    
    # Password hashing
    password = "mypassword123"
    hashed = SecurityUtils.hash_password(password)
    is_valid = SecurityUtils.verify_password(password, hashed)  # True
    
    # Configuration management
    config = ConfigManager("config/app_config.json")
    config.set("theme", "dark")
    theme = config.get("theme")  # "dark"
    
    # System information
    sys_info = SystemUtils.get_system_info()
    print(f"CPU Usage: {sys_info['cpu_percent']}%")
