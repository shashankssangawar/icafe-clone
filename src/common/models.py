from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from .database import Base

class UserType(enum.Enum):
    ADMIN = "admin"
    STAFF = "staff"
    CUSTOMER = "customer"

class PaymentType(enum.Enum):
    PREPAID = "prepaid"
    POSTPAID = "postpaid"

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(128), nullable=False)
    email = Column(String(120), unique=True)
    user_type = Column(Enum(UserType), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    balance = Column(Float, default=0.0)
    
    # Relationships
    sessions = relationship("Session", back_populates="user")
    transactions = relationship("Transaction", back_populates="user")

class Computer(Base):
    __tablename__ = 'computers'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(50), nullable=False)
    ip_address = Column(String(15), unique=True)
    mac_address = Column(String(17), unique=True)
    status = Column(String(20), default='available')  # available, in-use, maintenance, offline
    location = Column(String(50))
    specifications = Column(String(500))
    
    # Relationships
    sessions = relationship("Session", back_populates="computer")

class Session(Base):
    __tablename__ = 'sessions'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    computer_id = Column(Integer, ForeignKey('computers.id'))
    start_time = Column(DateTime, default=datetime.utcnow)
    end_time = Column(DateTime)
    duration = Column(Integer)  # in minutes
    status = Column(String(20))  # active, completed, terminated
    rate = Column(Float)
    total_cost = Column(Float)
    
    # Relationships
    user = relationship("User", back_populates="sessions")
    computer = relationship("Computer", back_populates="sessions")
    transactions = relationship("Transaction", back_populates="session")

class Transaction(Base):
    __tablename__ = 'transactions'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    session_id = Column(Integer, ForeignKey('sessions.id'), nullable=True)
    amount = Column(Float, nullable=False)
    transaction_type = Column(String(20))  # payment, refund, charge
    payment_method = Column(String(20))  # cash, card, digital
    timestamp = Column(DateTime, default=datetime.utcnow)
    description = Column(String(200))
    
    # Relationships
    user = relationship("User", back_populates="transactions")
    session = relationship("Session", back_populates="transactions")

class Product(Base):
    __tablename__ = 'products'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    description = Column(String(500))
    price = Column(Float, nullable=False)
    stock = Column(Integer, default=0)
    category = Column(String(50))
    barcode = Column(String(50), unique=True)
    
    # Relationships
    sales = relationship("Sale", back_populates="product")

class Sale(Base):
    __tablename__ = 'sales'
    
    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey('products.id'))
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Float, nullable=False)
    total_price = Column(Float, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    product = relationship("Product", back_populates="sales")

class SystemLog(Base):
    __tablename__ = 'system_logs'
    
    id = Column(Integer, primary_key=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    level = Column(String(20))  # info, warning, error
    source = Column(String(50))
    message = Column(String(500))
    details = Column(String(1000))
