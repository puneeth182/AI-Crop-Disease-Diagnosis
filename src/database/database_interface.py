"""
Database Interface Module

This module defines abstract base classes for database operations following the
Dependency Inversion Principle (DIP). High-level modules depend on these abstractions
rather than concrete database implementations.

SOLID Principles Applied:
- DIP: Abstractions for database operations
- ISP: Focused, client-specific interfaces
- SRP: Each interface has a single, well-defined responsibility
"""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List


class IDatabaseConnection(ABC):
    """
    Interface for database connection management.
    
    This interface defines the contract for establishing and managing
    database connections, ensuring loose coupling between the application
    and specific database implementations.
    
    SOLID Principle: Dependency Inversion Principle (DIP)
    - High-level modules depend on this abstraction, not concrete implementations
    """
    
    @abstractmethod
    def connect(self) -> None:
        """
        Establish a connection to the database.
        
        Raises:
            DatabaseError: If connection fails
        """
        pass
    
    @abstractmethod
    def disconnect(self) -> None:
        """
        Close the database connection.
        
        Raises:
            DatabaseError: If disconnection fails
        """
        pass
    
    @abstractmethod
    def is_connected(self) -> bool:
        """
        Check if database connection is active.
        
        Returns:
            bool: True if connected, False otherwise
        """
        pass
    
    @abstractmethod
    def execute(self, query: str, params: Optional[tuple] = None) -> None:
        """
        Execute a database query without returning results.
        
        Args:
            query: SQL query string
            params: Optional query parameters
            
        Raises:
            DatabaseError: If query execution fails
        """
        pass
    
    @abstractmethod
    def fetch_one(self, query: str, params: Optional[tuple] = None) -> Optional[Dict[str, Any]]:
        """
        Execute a query and fetch one result.
        
        Args:
            query: SQL query string
            params: Optional query parameters
            
        Returns:
            Dictionary containing the result row, or None if no results
            
        Raises:
            DatabaseError: If query execution fails
        """
        pass
    
    @abstractmethod
    def fetch_all(self, query: str, params: Optional[tuple] = None) -> List[Dict[str, Any]]:
        """
        Execute a query and fetch all results.
        
        Args:
            query: SQL query string
            params: Optional query parameters
            
        Returns:
            List of dictionaries containing result rows
            
        Raises:
            DatabaseError: If query execution fails
        """
        pass
    
    @abstractmethod
    def commit(self) -> None:
        """
        Commit the current transaction.
        
        Raises:
            DatabaseError: If commit fails
        """
        pass
    
    @abstractmethod
    def rollback(self) -> None:
        """
        Rollback the current transaction.
        
        Raises:
            DatabaseError: If rollback fails
        """
        pass


class IUserRepository(ABC):
    """
    Interface for user data repository operations.
    
    This interface defines the contract for user CRUD operations,
    allowing different storage mechanisms to be used interchangeably.
    
    SOLID Principles:
    - SRP: Focused solely on user data operations
    - ISP: Client-specific interface (only user-related methods)
    - DIP: Abstraction that high-level authentication modules depend on
    """
    
    @abstractmethod
    def create_user(self, username: str, password_hash: str) -> bool:
        """
        Create a new user in the database.
        
        Args:
            username: Unique username
            password_hash: Hashed password
            
        Returns:
            bool: True if user created successfully
            
        Raises:
            DatabaseError: If creation fails
            UserExistsError: If username already exists
        """
        pass
    
    @abstractmethod
    def get_user(self, username: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve a user by username.
        
        Args:
            username: Username to search for
            
        Returns:
            Dictionary containing user data, or None if not found
            
        Raises:
            DatabaseError: If retrieval fails
        """
        pass
    
    @abstractmethod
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
        pass
    
    @abstractmethod
    def update_password(self, username: str, new_password_hash: str) -> bool:
        """
        Update a user's password.
        
        Args:
            username: Username to update
            new_password_hash: New hashed password
            
        Returns:
            bool: True if password updated successfully
            
        Raises:
            DatabaseError: If update fails
            UserNotFoundError: If user doesn't exist
        """
        pass
    
    @abstractmethod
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
        pass
    
    @abstractmethod
    def get_all_users(self) -> List[Dict[str, Any]]:
        """
        Retrieve all users from the database.
        
        Returns:
            List of dictionaries containing user data
            
        Raises:
            DatabaseError: If retrieval fails
        """
        pass
