import jwt
import bcrypt
import logging
from datetime import datetime, timedelta
from typing import Dict, Optional, Tuple

class AuthManager:
    """Manages authentication and authorization."""
    
    def __init__(self, secret_key: str):
        self.secret_key = secret_key
        self.token_expiry = timedelta(hours=8)
        self.logger = logging.getLogger(__name__)
    
    def hash_password(self, password: str) -> bytes:
        """Hash a password using bcrypt."""
        return bcrypt.hashpw(password.encode(), bcrypt.gensalt())
    
    def verify_password(self, password: str, hashed: bytes) -> bool:
        """Verify a password against its hash."""
        return bcrypt.checkpw(password.encode(), hashed)
    
    def generate_token(self, user_data: Dict) -> str:
        """Generate a JWT token."""
        try:
            payload = {
                **user_data,
                'exp': datetime.utcnow() + self.token_expiry
            }
            return jwt.encode(payload, self.secret_key, algorithm='HS256')
            
        except Exception as e:
            self.logger.error(f"Error generating token: {e}")
            raise
    
    def verify_token(self, token: str) -> Tuple[bool, Optional[Dict]]:
        """Verify a JWT token."""
        try:
            payload = jwt.decode(
                token,
                self.secret_key,
                algorithms=['HS256']
            )
            return True, payload
            
        except jwt.ExpiredSignatureError:
            self.logger.warning("Token has expired")
            return False, None
            
        except jwt.InvalidTokenError as e:
            self.logger.warning(f"Invalid token: {e}")
            return False, None
            
        except Exception as e:
            self.logger.error(f"Error verifying token: {e}")
            return False, None
    
    def check_permission(self, user_data: Dict, required_role: str) -> bool:
        """Check if user has required role."""
        try:
            user_role = user_data.get('role', '')
            
            # Define role hierarchy
            role_hierarchy = {
                'admin': ['admin', 'manager', 'staff', 'user'],
                'manager': ['manager', 'staff', 'user'],
                'staff': ['staff', 'user'],
                'user': ['user']
            }
            
            allowed_roles = role_hierarchy.get(user_role, [])
            return required_role in allowed_roles
            
        except Exception as e:
            self.logger.error(f"Error checking permissions: {e}")
            return False
