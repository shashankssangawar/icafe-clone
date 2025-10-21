from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session, declarative_base
from contextlib import contextmanager
import os

Base = declarative_base()

class Database:
    def __init__(self, db_url=None):
        self.db_url = db_url or os.getenv('DATABASE_URL', 'sqlite:///icafe.db')
        print(f"Database URL: {self.db_url}")
        self.engine = create_engine(self.db_url)
        self.Session = scoped_session(sessionmaker(bind=self.engine))
    
    def initialize(self):
        """Create all database tables"""
        Base.metadata.create_all(self.engine)
    
    @contextmanager
    def session_scope(self):
        """Provide a transactional scope around a series of operations"""
        session = self.Session()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    
    def get_session(self):
        """Get a new database session"""
        return self.Session()
    
    def close_all_sessions(self):
        """Close all database sessions"""
        self.Session.remove()
