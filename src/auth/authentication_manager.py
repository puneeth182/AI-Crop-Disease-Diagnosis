"""
Authentication Manager Module (Refactored)

This module provides authentication services using dependency injection,
following all SOLID principles.

SOLID Principles Applied:
- SRP: Focused solely on authentication coordination
- OCP: Extensible through dependency injection
- LSP: Works with any implementations of the injected interfaces
- ISP: Depends on focused interfaces (IUserRepository, IPasswordHasher)
- DIP: Depends on abstractions, not concrete implementations
"""

from typing import Optional

from .password_hasher import IPasswordHasher, BcryptPasswordHasher
from .session_manager import SessionManager, Session
from ..database.database_interface import IUserRepository
from ..database.user_repository import UserExistsError
from ..errors import AuthError, log_error


class AuthenticationManager:
    """
    Manages user authentication operations.
    
    This class coordinates authentication operations by delegating
    to specialized components through dependency injection. It demonstrates
    the Dependency Inversion Principle by depending on abstractions
    (IUserRepository, IPasswordHasher) rather than concrete implementations.
    
    Attributes:
        user_repository: Repository for user data access
        password_hasher: Password hashing service
        session_manager: Session management service
        
    SOLID Principles:
    - SRP: Single responsibility - authentication coordination
    - DIP: Depends on IUserRepository and IPasswordHasher interfaces
    - LSP: Works with any valid implementations of dependencies
    - ISP: Depends only on the methods it needs from each interface
    - OCP: Behavior can be extended by injecting different implementations
    """
    
    def __init__(
        self,
        user_repository: IUserRepository,
        password_hasher: Optional[IPasswordHasher] = None,
        session_manager: Optional[SessionManager] = None
    ):
        """
        Initialize authentication manager with injected dependencies.
        
        This demonstrates Dependency Injection - a key technique for
        implementing the Dependency Information Principle. Dependencies
        are provided from outside rather than created internally.
        
        Args:
            user_repository: Repository for user data operations
            password_hasher: Password hashing service (defaults to bcrypt)
            session_manager: Session management service (creates new if not provided)
        """
        # Dependency Injection: Accept dependencies through constructor
        self.user_repository = user_repository
        self.password_hasher = password_hasher or BcryptPasswordHasher()
        self.session_manager = session_manager or SessionManager()
    
    def authenticate(self, username: str, password: str) -> Session:
        """
        Authenticate a user with username and password.
        
        Args:
            username: Username to authenticate
            password: Plain text password
            
        Returns:
            Session: Authenticated session object
            
        Raises:
            AuthError: If authentication fails
        """
        # Validate inputs
        if not username or not password:
            raise AuthError("Username and password are required")
        
        # Retrieve user from repository (DIP - depends on abstraction)
        user = self.user_repository.get_user(username)
        
        if not user:
            raise AuthError("Invalid username or password")
        
        # Verify password using password hasher (DIP - depends on abstraction)
        password_hash = user.get('password_hash', '')
        if not self.password_hasher.verify_password(password, password_hash):
            raise AuthError("Invalid username or password")
        
        # Create session using session manager (SRP - delegate session creation)
        session = self.session_manager.create_session(username)
        
        return session
    
    def register_user(self, username: str, password: str) -> bool:
        """
        Register a new user account.
        
        Args:
            username: Desired username
            password: Plain text password
            
        Returns:
            bool: True if registration successful
            
        Raises:
            AuthError: If registration fails (e.g., username exists, invalid input)
        """
        # Validate username
        if not username or len(username.strip()) < 3:
            raise AuthError("Username must be at least 3 characters long")
        
        username = username.strip()
        
        # Validate password
        if not password or len(password) < 6:
            raise AuthError("Password must be at least 6 characters long")
        
        # Hash password using password hasher (DIP - depends on abstraction)
        try:
            password_hash = self.password_hasher.hash_password(password)
        except Exception as exc:
            log_error(exc)
            raise AuthError("Failed to process password") from exc
        
        # Create user in repository (DIP - depends on abstraction)
        try:
            self.user_repository.create_user(username, password_hash)
            return True
        except UserExistsError as exc:
            # Re-raise with user-friendly message
            raise AuthError(f"Username '{username}' is already taken") from exc
        except Exception as exc:
            log_error(exc)
            raise AuthError("Failed to create user account") from exc
    
    def is_authenticated(self) -> bool:
        """
        Check if the current user is authenticated.
        
        Returns:
            bool: True if authenticated, False otherwise
        """
        # Delegate to session manager (SRP - single responsibility)
        return self.session_manager.is_authenticated()
    
    def get_current_session(self) -> Optional[Session]:
        """
        Retrieve the current user session.
        
        Returns:
            Session: Current session if exists, None otherwise
        """
        # Delegate to session manager (SRP - single responsibility)
        return self.session_manager.get_current_session()
    
    def logout(self) -> None:
        """
        Logout the current user by destroying their session.
        """
        # Delegate to session manager (SRP - single responsibility)
        self.session_manager.destroy_session()
    
    def change_password(self, username: str, old_password: str, new_password: str) -> bool:
        """
        Change a user's password.
        
        Args:
            username: Username of account to update
            old_password: Current password for verification
            new_password: New password to set
            
        Returns:
            bool: True if password changed successfully
            
        Raises:
            AuthError: If password change fails
        """
        # Verify current password
        user = self.user_repository.get_user(username)
        if not user:
            raise AuthError("User not found")
        
        if not self.password_hasher.verify_password(old_password, user['password_hash']):
            raise AuthError("Current password is incorrect")
        
        # Validate new password
        if not new_password or len(new_password) < 6:
            raise AuthError("New password must be at least 6 characters long")
        
        # Hash new password and update
        new_password_hash = self.password_hasher.hash_password(new_password)
        self.user_repository.update_password(username, new_password_hash)
        
        return True


# Example of how DIP enables easy testing and substitution:
# You can create a MockUserRepository and MockPasswordHasher for testing
# without modifying the AuthenticationManager class:
#
# mock_repository = MockUserRepository()
# mock_hasher = MockPasswordHasher()
# auth = AuthenticationManager(mock_repository, mock_hasher)
# # Now you can test authentication without touching the real database
