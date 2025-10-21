from datetime import datetime, timedelta
import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from decimal import Decimal
import uuid

@dataclass
class Session:
    """Data class for computer sessions."""
    id: str
    user_id: int
    computer_id: int
    start_time: datetime
    end_time: Optional[datetime] = None
    rate_per_hour: Decimal
    discount_percent: Decimal = Decimal('0')
    status: str = 'active'  # active, paused, ended
    total_cost: Optional[Decimal] = None
    notes: str = ''

class SessionManager:
    """Manages computer sessions and billing."""
    
    def __init__(self):
        self.active_sessions: Dict[str, Session] = {}
        self.logger = logging.getLogger(__name__)
        
    def start_session(self, user_id: int, computer_id: int,
                     rate_per_hour: float, discount_percent: float = 0) -> Session:
        """Start a new computer session."""
        try:
            # Check if computer is already in use
            for session in self.active_sessions.values():
                if (session.computer_id == computer_id and 
                    session.status == 'active'):
                    raise ValueError(f"Computer {computer_id} is already in use")
            
            session = Session(
                id=str(uuid.uuid4()),
                user_id=user_id,
                computer_id=computer_id,
                start_time=datetime.now(),
                rate_per_hour=Decimal(str(rate_per_hour)),
                discount_percent=Decimal(str(discount_percent))
            )
            
            self.active_sessions[session.id] = session
            self.logger.info(
                f"Started session {session.id} for user {user_id} "
                f"on computer {computer_id}"
            )
            
            return session
            
        except Exception as e:
            self.logger.error(f"Error starting session: {e}")
            raise

    def end_session(self, session_id: str) -> Session:
        """End an active session."""
        try:
            if session_id not in self.active_sessions:
                raise ValueError(f"Session {session_id} not found")
            
            session = self.active_sessions[session_id]
            if session.status == 'ended':
                raise ValueError(f"Session {session_id} is already ended")
            
            session.end_time = datetime.now()
            session.status = 'ended'
            session.total_cost = self.calculate_cost(session)
            
            self.logger.info(
                f"Ended session {session_id}. "
                f"Total cost: ${session.total_cost}"
            )
            
            return session
            
        except Exception as e:
            self.logger.error(f"Error ending session: {e}")
            raise

    def pause_session(self, session_id: str) -> Session:
        """Pause an active session."""
        try:
            if session_id not in self.active_sessions:
                raise ValueError(f"Session {session_id} not found")
            
            session = self.active_sessions[session_id]
            if session.status != 'active':
                raise ValueError(
                    f"Cannot pause session {session_id} "
                    f"with status {session.status}"
                )
            
            session.status = 'paused'
            self.logger.info(f"Paused session {session_id}")
            
            return session
            
        except Exception as e:
            self.logger.error(f"Error pausing session: {e}")
            raise

    def resume_session(self, session_id: str) -> Session:
        """Resume a paused session."""
        try:
            if session_id not in self.active_sessions:
                raise ValueError(f"Session {session_id} not found")
            
            session = self.active_sessions[session_id]
            if session.status != 'paused':
                raise ValueError(
                    f"Cannot resume session {session_id} "
                    f"with status {session.status}"
                )
            
            session.status = 'active'
            self.logger.info(f"Resumed session {session_id}")
            
            return session
            
        except Exception as e:
            self.logger.error(f"Error resuming session: {e}")
            raise

    def get_session(self, session_id: str) -> Optional[Session]:
        """Get session by ID."""
        return self.active_sessions.get(session_id)

    def get_active_sessions(self) -> List[Session]:
        """Get all active sessions."""
        return [s for s in self.active_sessions.values() 
                if s.status == 'active']

    def get_sessions_by_user(self, user_id: int) -> List[Session]:
        """Get all sessions for a specific user."""
        return [s for s in self.active_sessions.values() 
                if s.user_id == user_id]

    def get_sessions_by_computer(self, computer_id: int) -> List[Session]:
        """Get all sessions for a specific computer."""
        return [s for s in self.active_sessions.values() 
                if s.computer_id == computer_id]

    def calculate_cost(self, session: Session) -> Decimal:
        """Calculate cost for a session."""
        if not session.start_time:
            return Decimal('0')
        
        end_time = session.end_time or datetime.now()
        duration = end_time - session.start_time
        hours = Decimal(str(duration.total_seconds() / 3600))
        
        base_cost = hours * session.rate_per_hour
        discount = base_cost * (session.discount_percent / Decimal('100'))
        
        return (base_cost - discount).quantize(Decimal('0.01'))

    def get_session_duration(self, session_id: str) -> timedelta:
        """Get the duration of a session."""
        session = self.get_session(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")
        
        end_time = session.end_time or datetime.now()
        return end_time - session.start_time

    def get_session_status(self, session_id: str) -> Tuple[str, Decimal, timedelta]:
        """Get status, current cost, and duration of a session."""
        session = self.get_session(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")
        
        current_cost = self.calculate_cost(session)
        duration = self.get_session_duration(session_id)
        
        return session.status, current_cost, duration

    def extend_session(self, session_id: str, minutes: int) -> Session:
        """Extend an active session."""
        try:
            if session_id not in self.active_sessions:
                raise ValueError(f"Session {session_id} not found")
            
            session = self.active_sessions[session_id]
            if session.status == 'ended':
                raise ValueError(f"Cannot extend ended session {session_id}")
            
            if session.end_time:
                session.end_time += timedelta(minutes=minutes)
            
            self.logger.info(
                f"Extended session {session_id} by {minutes} minutes"
            )
            
            return session
            
        except Exception as e:
            self.logger.error(f"Error extending session: {e}")
            raise

# Example usage:
if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(level=logging.INFO)
    
    # Create session manager
    manager = SessionManager()
    
    # Start a new session
    session = manager.start_session(
        user_id=1,
        computer_id=1,
        rate_per_hour=5.0,
        discount_percent=10
    )
    
    # Get session status
    status, cost, duration = manager.get_session_status(session.id)
    print(f"Session status: {status}")
    print(f"Current cost: ${cost}")
    print(f"Duration: {duration}")
