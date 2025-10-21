#!/usr/bin/env python3
import os
import sys

# Add the src directory to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from common.database import Base
from common.models import User, Computer, Session, Transaction, Product, Sale, SystemLog
from datetime import datetime
import bcrypt

def init_database(database_url):
    """Initialize the database and create all tables."""
    engine = create_engine(database_url)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    
    # Create admin user
    create_admin_user(session)
    # Create sample data
    create_sample_data(session)
    
    session.close()
    return engine

def create_admin_user(session):
    """Create default admin user if it doesn't exist."""
    admin = session.query(User).filter_by(username='admin').first()
    if not admin:
        # Generate password hash
        password = 'admin123'  # Default password
        salt = bcrypt.gensalt()
        password_hash = bcrypt.hashpw(password.encode('utf-8'), salt)
        
        admin = User(
            username='admin',
            password_hash=password_hash,
            email='admin@icafe.local',
            user_type='admin',
            is_active=True
        )
        session.add(admin)
        session.commit()
        print("Created default admin user (username: admin, password: admin123)")

def create_sample_data(session):
    """Create sample data for testing."""
    # Create sample computers
    computers = []
    for i in range(1, 11):
        computer = Computer(
            name=f'Computer {i}',
            ip_address=f'192.168.1.{10+i}',
            mac_address=f'00:11:22:33:44:{50+i:02x}',
            status='available',
            location=f'Station {i}',
            specifications='Intel i5, 16GB RAM, 512GB SSD'
        )
        computers.append(computer)
    
    session.add_all(computers)
    session.commit()
    print("Created sample computers")

def main():
    """Main setup function."""
    database_url = os.getenv('DATABASE_URL', 'sqlite:///icafe.db')
    try:
        init_database(database_url)
        print("Database initialized successfully!")
    except Exception as e:
        print(f"Error initializing database: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
