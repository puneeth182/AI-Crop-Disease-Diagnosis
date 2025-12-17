"""
Authentication Module - Backward Compatibility Layer

This module maintains backward compatibility with existing code
while delegating to the new SOLID-compliant authentication module.

SOLID Principles Applied:
- All actual logic moved to auth.authentication_manager module
- This file simply re-exports for backward compatibility
"""

# Re-export from new structured module for backward compatibility
from .auth.session_manager import Session
from .auth.authentication_manager import AuthenticationManager

# Legacy User class for backward compatibility (though it's not used in new code)
from dataclasses import dataclass

@dataclass
class User:
    """Legacy User dataclass for backward compatibility."""
    username: str
    password_hash: str

__all__ = [
    'User',
    'Session',
    'AuthenticationManager'
]
