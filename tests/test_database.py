import os
import sys
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
sys.path.append(os.path.join(os.path.dirname(__file__), '../src/common'))

from database import Base
from models import User, Computer, Session, Transaction

@pytest.fixture
def engine():
    """Create a test database engine."""
    return create_engine('sqlite:///:memory:')

@pytest.fixture
def tables(engine):
    """Create all tables for testing."""
    Base.metadata.create_all(engine)
    yield
    Base.metadata.drop_all(engine)

@pytest.fixture
def session(engine, tables):
    """Create a new database session for testing."""
    connection = engine.connect()
    transaction = connection.begin()
    Session = sessionmaker(bind=connection)
    session = Session()
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()

def test_create_user(session):
    """Test user creation."""
    user = User(
        username='testuser',
        password_hash='hashedpassword',
        email='test@example.com',
        user_type='customer',
        is_active=True
    )
    session.add(user)
    session.commit()
    
    assert user.id is not None
    assert user.username == 'testuser'
    assert user.is_active is True

def test_create_computer(session):
    """Test computer creation."""
    computer = Computer(
        name='Test PC',
        ip_address='192.168.1.100',
        mac_address='00:11:22:33:44:55',
        status='available'
    )
    session.add(computer)
    session.commit()
    
    assert computer.id is not None
    assert computer.status == 'available'

def test_create_session(session):
    """Test session creation with user and computer."""
    # Create user
    user = User(
        username='sessionuser',
        password_hash='hashedpassword',
        email='session@example.com',
        user_type='customer'
    )
    session.add(user)
    
    # Create computer
    computer = Computer(
        name='Session PC',
        ip_address='192.168.1.101',
        mac_address='00:11:22:33:44:56',
        status='available'
    )
    session.add(computer)
    session.commit()
    
    # Create session
    cafe_session = Session(
        user_id=user.id,
        computer_id=computer.id,
        status='active',
        rate=5.0
    )
    session.add(cafe_session)
    session.commit()
    
    assert cafe_session.id is not None
    assert cafe_session.user_id == user.id
    assert cafe_session.computer_id == computer.id

def test_user_sessions_relationship(session):
    """Test relationship between user and their sessions."""
    # Create user
    user = User(
        username='relationuser',
        password_hash='hashedpassword',
        email='relation@example.com',
        user_type='customer'
    )
    session.add(user)
    
    # Create computer
    computer = Computer(
        name='Relation PC',
        ip_address='192.168.1.102',
        mac_address='00:11:22:33:44:57',
        status='available'
    )
    session.add(computer)
    session.commit()
    
    # Create multiple sessions for the user
    cafe_session1 = Session(
        user_id=user.id,
        computer_id=computer.id,
        status='completed',
        rate=5.0
    )
    cafe_session2 = Session(
        user_id=user.id,
        computer_id=computer.id,
        status='active',
        rate=5.0
    )
    
    session.add(cafe_session1)
    session.add(cafe_session2)
    session.commit()
    
    # Test relationship
    assert len(user.sessions) == 2
    assert user.sessions[0].status == 'completed'
    assert user.sessions[1].status == 'active'
