from datetime import datetime, timedelta
import bcrypt
import jwt
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import json
from pathlib import Path
import uuid

@dataclass
class Membership:
    """Data class for membership levels."""
    id: str
    name: str
    discount_percent: float
    duration_days: int
    price: float
    benefits: List[str]
    is_active: bool = True

@dataclass
class User:
    """Data class for user accounts."""
    id: str
    username: str
    email: str
    password_hash: str
    role: str  # admin, staff, customer
    created_at: datetime
    last_login: Optional[datetime] = None
    membership_id: Optional[str] = None
    membership_expires: Optional[datetime] = None
    is_active: bool = True
    profile: Dict[str, Any] = None

class UserManager:
    """Manages user accounts, authentication, and memberships."""
    
    # JWT configuration
    JWT_SECRET = "your-secret-key"  # Should be loaded from environment
    JWT_EXPIRY = timedelta(hours=24)
    
    def __init__(self, data_dir: str = "data/users"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        self.users: Dict[str, User] = {}
        self.memberships: Dict[str, Membership] = {}
        
        self.logger = logging.getLogger(__name__)
        self.load_data()
        self.setup_default_memberships()

    def setup_default_memberships(self) -> None:
        """Set up default membership levels."""
        defaults = [
            ("basic", "Basic", 5, 30, 19.99, ["5% discount", "Priority support"]),
            ("premium", "Premium", 10, 30, 29.99, [
                "10% discount",
                "Priority support",
                "Free printing (100 pages/month)",
                "Reserved seating"
            ]),
            ("vip", "VIP", 15, 30, 49.99, [
                "15% discount",
                "24/7 Priority support",
                "Unlimited printing",
                "Reserved seating",
                "Free snacks"
            ])
        ]
        
        for id_, name, discount, duration, price, benefits in defaults:
            if id_ not in self.memberships:
                self.add_membership(id_, name, discount, duration, price, benefits)

    def create_user(self, username: str, email: str, password: str,
                   role: str = "customer") -> User:
        """Create a new user account."""
        try:
            # Validate inputs
            if not username or not email or not password:
                raise ValueError("Username, email, and password are required")
            
            # Check for existing username/email
            if any(u.username == username for u in self.users.values()):
                raise ValueError(f"Username {username} already exists")
            if any(u.email == email for u in self.users.values()):
                raise ValueError(f"Email {email} already exists")
            
            # Hash password
            password_hash = bcrypt.hashpw(
                password.encode('utf-8'),
                bcrypt.gensalt()
            ).decode('utf-8')
            
            # Create user
            user = User(
                id=str(uuid.uuid4()),
                username=username,
                email=email,
                password_hash=password_hash,
                role=role,
                created_at=datetime.now(),
                profile={}
            )
            
            self.users[user.id] = user
            self.save_data()
            
            self.logger.info(f"Created new user: {username}")
            return user
            
        except Exception as e:
            self.logger.error(f"Error creating user: {e}")
            raise

    def authenticate(self, username: str, password: str) -> Optional[str]:
        """Authenticate user and return JWT token."""
        try:
            # Find user
            user = next(
                (u for u in self.users.values() if u.username == username),
                None
            )
            print(user)
            if not user:
                return None
            
            # Verify password
            if not bcrypt.checkpw(
                password.encode('utf-8'),
                user.password_hash.encode('utf-8')
            ):
                return None
            
            # Update last login
            user.last_login = datetime.now()
            self.save_data()
            
            # Generate token
            token = jwt.encode({
                'user_id': user.id,
                'username': user.username,
                'role': user.role,
                'exp': datetime.utcnow() + self.JWT_EXPIRY
            }, self.JWT_SECRET, algorithm='HS256')
            
            return token
            
        except Exception as e:
            self.logger.error(f"Error during authentication: {e}")
            raise

    def verify_token(self, token: str) -> Optional[Dict]:
        """Verify JWT token and return payload."""
        try:
            payload = jwt.decode(
                token,
                self.JWT_SECRET,
                algorithms=['HS256']
            )
            return payload
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None

    def add_membership(self, id_: str, name: str, discount_percent: float,
                      duration_days: int, price: float,
                      benefits: List[str]) -> Membership:
        """Add a new membership level."""
        membership = Membership(
            id=id_,
            name=name,
            discount_percent=discount_percent,
            duration_days=duration_days,
            price=price,
            benefits=benefits
        )
        self.memberships[membership.id] = membership
        self.save_data()
        return membership

    def assign_membership(self, user_id: str,
                        membership_id: str) -> User:
        """Assign membership to user."""
        try:
            if user_id not in self.users:
                raise ValueError(f"User {user_id} not found")
            if membership_id not in self.memberships:
                raise ValueError(f"Membership {membership_id} not found")
            
            user = self.users[user_id]
            membership = self.memberships[membership_id]
            
            user.membership_id = membership_id
            user.membership_expires = datetime.now() + timedelta(
                days=membership.duration_days
            )
            
            self.save_data()
            return user
            
        except Exception as e:
            self.logger.error(f"Error assigning membership: {e}")
            raise

    def update_user(self, user_id: str, **kwargs) -> User:
        """Update user attributes."""
        try:
            if user_id not in self.users:
                raise ValueError(f"User {user_id} not found")
            
            user = self.users[user_id]
            
            # Update allowed fields
            allowed_fields = ['email', 'role', 'is_active', 'profile']
            for field, value in kwargs.items():
                if field in allowed_fields:
                    setattr(user, field, value)
            
            self.save_data()
            return user
            
        except Exception as e:
            self.logger.error(f"Error updating user: {e}")
            raise

    def change_password(self, user_id: str, new_password: str) -> None:
        """Change user password."""
        try:
            if user_id not in self.users:
                raise ValueError(f"User {user_id} not found")
            
            user = self.users[user_id]
            user.password_hash = bcrypt.hashpw(
                new_password.encode('utf-8'),
                bcrypt.gensalt()
            ).decode('utf-8')
            
            self.save_data()
            
        except Exception as e:
            self.logger.error(f"Error changing password: {e}")
            raise

    def get_user(self, user_id: str) -> Optional[User]:
        """Get user by ID."""
        return self.users.get(user_id)

    def get_user_by_username(self, username: str) -> Optional[User]:
        """Get user by username."""
        return next(
            (u for u in self.users.values() if u.username == username),
            None
        )

    def get_active_users(self) -> List[User]:
        """Get all active users."""
        return [u for u in self.users.values() if u.is_active]

    def get_users_by_role(self, role: str) -> List[User]:
        """Get users by role."""
        return [u for u in self.users.values() if u.role == role]

    def save_data(self) -> None:
        """Save user data to files."""
        try:
            # Save users
            users_data = {
                id_: self._serialize_user(u)
                for id_, u in self.users.items()
            }
            with open(self.data_dir / "users.json", "w") as f:
                json.dump(users_data, f, indent=2)
            
            # Save memberships
            memberships_data = {
                id_: self._serialize_membership(m)
                for id_, m in self.memberships.items()
            }
            with open(self.data_dir / "memberships.json", "w") as f:
                json.dump(memberships_data, f, indent=2)
                
        except Exception as e:
            self.logger.error(f"Error saving user data: {e}")
            raise

    def load_data(self) -> None:
        """Load user data from files."""
        try:
            # Load users
            if (self.data_dir / "users.json").exists():
                with open(self.data_dir / "users.json", "r") as f:
                    data = json.load(f)
                    self.users = {
                        id_: self._deserialize_user(u)
                        for id_, u in data.items()
                    }
            
            # Load memberships
            if (self.data_dir / "memberships.json").exists():
                with open(self.data_dir / "memberships.json", "r") as f:
                    data = json.load(f)
                    self.memberships = {
                        id_: self._deserialize_membership(m)
                        for id_, m in data.items()
                    }
                    
        except Exception as e:
            self.logger.error(f"Error loading user data: {e}")
            raise

    @staticmethod
    def _serialize_user(u: User) -> Dict:
        """Serialize user to dictionary."""
        return {
            "id": u.id,
            "username": u.username,
            "email": u.email,
            "password_hash": u.password_hash,
            "role": u.role,
            "created_at": u.created_at.isoformat(),
            "last_login": u.last_login.isoformat() if u.last_login else None,
            "membership_id": u.membership_id,
            "membership_expires": (
                u.membership_expires.isoformat()
                if u.membership_expires else None
            ),
            "is_active": u.is_active,
            "profile": u.profile
        }

    @staticmethod
    def _deserialize_user(data: Dict) -> User:
        """Deserialize user from dictionary."""
        return User(
            id=data["id"],
            username=data["username"],
            email=data["email"],
            password_hash=data["password_hash"],
            role=data["role"],
            created_at=datetime.fromisoformat(data["created_at"]),
            last_login=(
                datetime.fromisoformat(data["last_login"])
                if data["last_login"] else None
            ),
            membership_id=data["membership_id"],
            membership_expires=(
                datetime.fromisoformat(data["membership_expires"])
                if data["membership_expires"] else None
            ),
            is_active=data["is_active"],
            profile=data["profile"]
        )

    @staticmethod
    def _serialize_membership(m: Membership) -> Dict:
        """Serialize membership to dictionary."""
        return {
            "id": m.id,
            "name": m.name,
            "discount_percent": m.discount_percent,
            "duration_days": m.duration_days,
            "price": m.price,
            "benefits": m.benefits,
            "is_active": m.is_active
        }

    @staticmethod
    def _deserialize_membership(data: Dict) -> Membership:
        """Deserialize membership from dictionary."""
        return Membership(
            id=data["id"],
            name=data["name"],
            discount_percent=data["discount_percent"],
            duration_days=data["duration_days"],
            price=data["price"],
            benefits=data["benefits"],
            is_active=data["is_active"]
        )

# Example usage:
if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(level=logging.INFO)
    
    # Create user manager
    manager = UserManager()
    
    # Create a user
    user = manager.create_user(
        username="john_doe",
        email="john@example.com",
        password="secure123",
        role="customer"
    )
    
    # Authenticate user
    token = manager.authenticate("john_doe", "secure123")
    if token:
        # Verify token
        payload = manager.verify_token(token)
        print(f"Authenticated user: {payload['username']}")
        
        # Assign membership
        manager.assign_membership(user.id, "premium")
