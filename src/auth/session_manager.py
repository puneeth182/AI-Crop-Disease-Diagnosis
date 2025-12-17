"""
Session Manager Module

This module manages user session state within the Streamlit application
following the Single Responsibility Principle (SRP).

SOLID Principles Applied:
- SRP: Focused solely on session management
- ISP: Simple, focused interface for session operations
"""

from dataclasses import dataclass
from typing import Optional
import streamlit as st


@dataclass
class Session:
    """
    Represents a user session.
    
    Attributes:
        username: Username of the authenticated user
        is_authenticated: Boolean indicating authentication status
    """
    username: str
    is_authenticated: bool


class SessionManager:
    """
    Manages user session state in Streamlit.
    
    This class encapsulates all session-related operations,
    providing a clean interface for creating, retrieving,
    and destroying user sessions using Streamlit's session state.
    
    SOLID Principles:
    - SRP: Single responsibility - session management only
    - ISP: Simple, focused interface with minimal methods
    """
    
    def __init__(self, session_key: str = "user_session"):
        """
        Initialize session manager.
        
        Args:
            session_key: Key used to store session data in Streamlit session state
        """
        self.session_key = session_key
    
    def create_session(self, username: str) -> Session:
        """
        Create a new authenticated session for a user.
        
        Args:
            username: Username of the user to authenticate
            
        Returns:
            Session: New session object
        """
        session = Session(username=username, is_authenticated=True)
        
        # Store session in Streamlit session state
        st.session_state[self.session_key] = {
            "username": session.username,
            "is_authenticated": session.is_authenticated
        }
        
        return session
    
    def get_current_session(self) -> Optional[Session]:
        """
        Retrieve the current user session.
        
        Returns:
            Session: Current session if exists and authenticated, None otherwise
        """
        session_data = st.session_state.get(self.session_key)
        
        if not session_data:
            return None
        
        return Session(
            username=session_data.get("username", ""),
            is_authenticated=session_data.get("is_authenticated", False)
        )
    
    def is_authenticated(self) -> bool:
        """
        Check if there is an active authenticated session.
        
        Returns:
            bool: True if user is authenticated, False otherwise
        """
        session = self.get_current_session()
        return bool(session and session.is_authenticated)
    
    def destroy_session(self) -> None:
        """
        Destroy the current user session (logout).
        
        Removes session data from Streamlit session state.
        """
        if self.session_key in st.session_state:
            del st.session_state[self.session_key]
    
    def get_current_username(self) -> Optional[str]:
        """
        Get the username of the currently authenticated user.
        
        Returns:
            str: Username if authenticated, None otherwise
        """
        session = self.get_current_session()
        return session.username if session and session.is_authenticated else None
