"""Session management for Telegram bot users."""

import logging
from typing import Dict, Optional
from ..models.user_session import UserSession, FormStep, StudentData


logger = logging.getLogger(__name__)


class SessionManager:
    """Manages user sessions for the Telegram bot."""
    
    TTL_SECONDS = 3600  # 1 hour
    
    def __init__(self):
        """Initialize session manager."""
        self._sessions: Dict[int, dict] = {}
        
    def clear_expired_sessions(self) -> None:
        """Clear out sessions that have expired past TTL_SECONDS."""
        import time
        now = time.time()
        expired_users = [
            uid for uid, record in self._sessions.items() 
            if now - record.get('last_active', 0) > self.TTL_SECONDS
        ]
        for uid in expired_users:
            del self._sessions[uid]
            logger.info(f"Cleared EXPIRED session for user {uid}")
    
    def create_session(self, user_id: int) -> UserSession:
        """
        Create a new session for a user.
        
        Args:
            user_id: The Telegram user ID
        
        Returns:
            New UserSession instance
        """
        import time
        self.clear_expired_sessions()
        session = UserSession(user_id=user_id)
        self._sessions[user_id] = {'data': session, 'last_active': time.time()}
        logger.info(f"Created session for user {user_id}")
        return session
    
    def get_session(self, user_id: int) -> Optional[UserSession]:
        """
        Get an existing session.
        
        Args:
            user_id: The Telegram user ID
        
        Returns:
            UserSession if exists, None otherwise
        """
        import time
        self.clear_expired_sessions()
        record = self._sessions.get(user_id)
        if record:
            record['last_active'] = time.time()
            return record['data']
        return None
    
    def get_or_create_session(self, user_id: int) -> UserSession:
        """
        Get existing session or create a new one.
        
        Args:
            user_id: The Telegram user ID
        
        Returns:
            UserSession instance (new or existing)
        """
        session = self.get_session(user_id)
        if session is None:
            session = self.create_session(user_id)
        return session
    
    def update_session(self, user_id: int, session: UserSession) -> None:
        """
        Update an existing session.
        
        Args:
            user_id: The Telegram user ID
            session: Updated UserSession instance
        """
        import time
        self.clear_expired_sessions()
        if user_id in self._sessions:
            self._sessions[user_id]['data'] = session
            self._sessions[user_id]['last_active'] = time.time()
        else:
            self._sessions[user_id] = {'data': session, 'last_active': time.time()}
        logger.debug(f"Updated session for user {user_id}: step={session.current_step.value}")
    
    def clear_session(self, user_id: int) -> bool:
        """
        Clear a user's session.
        
        Args:
            user_id: The Telegram user ID
        
        Returns:
            True if session was cleared, False if it didn't exist
        """
        if user_id in self._sessions:
            del self._sessions[user_id]
            logger.info(f"Cleared session for user {user_id}")
            return True
        return False
    
    def get_all_sessions(self) -> Dict[int, UserSession]:
        """
        Get all active sessions.
        
        Returns:
            Dictionary of all sessions
        """
        self.clear_expired_sessions()
        return {uid: record['data'] for uid, record in self._sessions.items()}
    
    def session_count(self) -> int:
        """Get count of active sessions."""
        self.clear_expired_sessions()
        return len(self._sessions)
