"""
User Repository Implementation

This module implements the repository pattern for user data access,
providing a clean separation between data access and business logic.

SOLID Principles Applied:
- SRP: Focused solely on user data operations
- DIP: Depends on IDatabaseConnection interface, not concrete implementation
- LSP: Properly implements IUserRepository interface
"""

from typing import Optional, Dict, Any, List
import json
import os

from .database_interface import IUserRepository, IDatabaseConnection
from ..errors import AuthError, log_error


class UserExistsError(AuthError):
    """Raised when attempting to create a user that already exists."""
    pass


class UserNotFoundError(AuthError):
    """Raised when a requested user is not found."""
    pass


class UserRepository(IUserRepository):
    """
    Repository for user data access operations.
    
    This class provides CRUD operations for users, abstracting away
    the underlying database implementation. It depends on the
    IDatabaseConnection interface rather than a specific database,
    following the Dependency Inversion Principle.
    
    Attributes:
        db: Database connection implementing IDatabaseConnection
        
    SOLID Principles:
    - SRP: Single responsibility - user data access
    - DIP: Depends on IDatabaseConnection abstraction
    - LSP: Properly implements IUserRepository interface
    - ISP: Focused interface with only user-related methods
    """
    
    def __init__(self, db: IDatabaseConnection):
        """
        Initialize user repository with database connection.
        
        Args:
            db: Database connection implementing IDatabaseConnection
            
        Note:
            This demonstrates Dependency Injection - the repository receives
            its dependency rather than creating it, following DIP.
        """
        self.db = db
    
    def create_user(self, username: str, password_hash: str) -> bool:
        """
        Create a new user in the database.
        
        Args:
            username: Unique username
            password_hash: Hashed password
            
        Returns:
            bool: True if user created successfully
            
        Raises:
            UserExistsError: If username already exists
            DatabaseError: If creation fails
        """
        # Check if user already exists
        if self.user_exists(username):
            raise UserExistsError(f"Username '{username}' already exists")
        
        query = """
        INSERT INTO users (username, password_hash)
        VALUES (?, ?)
        """
        
        try:
            self.db.execute(query, (username, password_hash))
            return True
        except Exception as exc:
            log_error(exc)
            raise AuthError(f"Failed to create user: {exc}") from exc
    
    def get_user(self, username: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve a user by username.
        
        Args:
            username: Username to search for
            
        Returns:
            Dictionary containing user data, or None if not found
            Keys: id, username, password_hash, created_at, updated_at
            
        Raises:
            DatabaseError: If retrieval fails
        """
        query = """
        SELECT id, username, password_hash, created_at, updated_at
        FROM users
        WHERE username = ?
        """
        
        try:
            return self.db.fetch_one(query, (username,))
        except Exception as exc:
            log_error(exc)
            raise AuthError(f"Failed to retrieve user: {exc}") from exc
    
    def user_exists(self, username: str) -> bool:
        """
        Check if a user exists.
        
        Args:
            username: Username to check
            
        Returns:
            bool: True if user exists, False otherwise
            
        Raises:
            DatabaseError: If check fails
        """
        query = """
        SELECT COUNT(*) as count
        FROM users
        WHERE username = ?
        """
        
        try:
            result = self.db.fetch_one(query, (username,))
            return result and result['count'] > 0
        except Exception as exc:
            log_error(exc)
            raise AuthError(f"Failed to check user existence: {exc}") from exc
    
    def update_password(self, username: str, new_password_hash: str) -> bool:
        """
        Update a user's password.
        
        Args:
            username: Username to update
            new_password_hash: New hashed password
            
        Returns:
            bool: True if password updated successfully
            
        Raises:
            UserNotFoundError: If user doesn't exist
            DatabaseError: If update fails
        """
        if not self.user_exists(username):
            raise UserNotFoundError(f"User '{username}' not found")
        
        query = """
        UPDATE users
        SET password_hash = ?, updated_at = CURRENT_TIMESTAMP
        WHERE username = ?
        """
        
        try:
            self.db.execute(query, (new_password_hash, username))
            return True
        except Exception as exc:
            log_error(exc)
            raise AuthError(f"Failed to update password: {exc}") from exc
    
    def delete_user(self, username: str) -> bool:
        """
        Delete a user from the database.
        
        Args:
            username: Username to delete
            
        Returns:
            bool: True if user deleted successfully
            
        Raises:
            DatabaseError: If deletion fails
        """
        query = """
        DELETE FROM users
        WHERE username = ?
        """
        
        try:
            self.db.execute(query, (username,))
            return True
        except Exception as exc:
            log_error(exc)
            raise AuthError(f"Failed to delete user: {exc}") from exc
    
    def get_all_users(self) -> List[Dict[str, Any]]:
        """
        Retrieve all users from the database.
        
        Returns:
            List of dictionaries containing user data
            Each dictionary contains: id, username, password_hash, created_at, updated_at
            
        Raises:
            DatabaseError: If retrieval fails
        """
        query = """
        SELECT id, username, password_hash, created_at, updated_at
        FROM users
        ORDER BY created_at DESC
        """
        
        try:
            return self.db.fetch_all(query)
        except Exception as exc:
            log_error(exc)
            raise AuthError(f"Failed to retrieve users: {exc}") from exc
    
    def migrate_from_json(self, json_file_path: str) -> int:
        """
        Migrate users from legacy JSON file to database.
        
        This method reads user data from the old JSON storage format
        and imports it into the SQLite database. It's used during
        the migration from file-based to database storage.
        
        Args:
            json_file_path: Path to JSON file containing user data
            
        Returns:
            int: Number of users successfully migrated
            
        Raises:
            FileNotFoundError: If JSON file doesn't exist
            DatabaseError: If migration fails
        """
        if not os.path.exists(json_file_path):
            return 0
        
        try:
            with open(json_file_path, 'r', encoding='utf-8') as f:
                users_data = json.load(f)
            
            migrated_count = 0
            for username, user_data in users_data.items():
                try:
                    # Skip if user already exists in database
                    if self.user_exists(username):
                        continue
                    
                    self.create_user(
                        username=user_data['username'],
                        password_hash=user_data['password_hash']
                    )
                    migrated_count += 1
                except UserExistsError:
                    # User already exists, skip
                    continue
                except Exception as exc:
                    log_error(exc)
                    # Continue with next user even if one fails
                    continue
            
            return migrated_count
        except json.JSONDecodeError as exc:
            log_error(exc)
            return 0
        except Exception as exc:
            log_error(exc)
            raise AuthError(f"Failed to migrate users from JSON: {exc}") from exc
