from datetime import datetime, timedelta
import logging
from typing import Dict, List, Optional
from dataclasses import dataclass
import uuid

@dataclass
class ServerSession:
    """Data class for server-side session tracking."""
    id: str
    user_id: int
    computer_id: int
    start_time: datetime
    status: str  # active, paused, ended
    end_time: Optional[datetime] = None
    last_ping: Optional[datetime] = None

class SessionManager:
    """Manages server-side session tracking."""
    
    def __init__(self):
        self.active_sessions: Dict[str, ServerSession] = {}
        self.logger = logging.getLogger(__name__)
        self.ping_timeout = timedelta(minutes=5)  # Session timeout threshold
    
    def create_session(self, user_id: int, computer_id: int) -> ServerSession:
        """Create a new server session."""
        try:
            # Check if computer is already in use
            for session in self.active_sessions.values():
                if (session.computer_id == computer_id and 
                    session.status == 'active'):
                    raise ValueError(f"Computer {computer_id} is already in use")
            
            session = ServerSession(
                id=str(uuid.uuid4()),
                user_id=user_id,
                computer_id=computer_id,
                start_time=datetime.now(),
                status='active',
                last_ping=datetime.now()
            )
            
            self.active_sessions[session.id] = session
            self.logger.info(
                f"Created server session {session.id} for user {user_id} "
                f"on computer {computer_id}"
            )
            
            return session
            
        except Exception as e:
            self.logger.error(f"Error creating server session: {e}")
            raise
    
    def end_session(self, session_id: str) -> ServerSession:
        """End a server session."""
        try:
            if session_id not in self.active_sessions:
                raise ValueError(f"Session {session_id} not found")
            
            session = self.active_sessions[session_id]
            if session.status == 'ended':
                raise ValueError(f"Session {session_id} is already ended")
            
            session.end_time = datetime.now()
            session.status = 'ended'
            
            self.logger.info(f"Ended server session {session_id}")
            return session
            
        except Exception as e:
            self.logger.error(f"Error ending server session: {e}")
            raise
    
    def update_session_ping(self, session_id: str) -> None:
        """Update session's last ping time."""
        try:
            if session_id in self.active_sessions:
                session = self.active_sessions[session_id]
                session.last_ping = datetime.now()
                
        except Exception as e:
            self.logger.error(f"Error updating session ping: {e}")
            raise
    
    def check_session_timeouts(self) -> List[str]:
        """Check for and handle timed-out sessions."""
        timed_out_sessions = []
        current_time = datetime.now()
        
        for session_id, session in self.active_sessions.items():
            if (session.status == 'active' and
                session.last_ping and
                current_time - session.last_ping > self.ping_timeout):
                
                session.status = 'ended'
                session.end_time = current_time
                timed_out_sessions.append(session_id)
                
                self.logger.warning(
                    f"Session {session_id} timed out due to inactivity"
                )
        
        return timed_out_sessions
    
    def get_active_sessions(self) -> List[ServerSession]:
        """Get all active sessions."""
        return [s for s in self.active_sessions.values() 
                if s.status == 'active']
    
    def get_session(self, session_id: str) -> Optional[ServerSession]:
        """Get session by ID."""
        return self.active_sessions.get(session_id)
    
    def get_computer_session(self, computer_id: int) -> Optional[ServerSession]:
        """Get active session for a computer."""
        return next(
            (s for s in self.active_sessions.values()
             if s.computer_id == computer_id and s.status == 'active'),
            None
        )
    
    def get_user_sessions(self, user_id: int) -> List[ServerSession]:
        """Get all sessions for a user."""
        return [s for s in self.active_sessions.values() 
                if s.user_id == user_id]
