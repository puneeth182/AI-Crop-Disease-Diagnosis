"""
SQLite Database Implementation

This module provides a concrete implementation of the database interfaces
using SQLite, following the Liskov Substitution Principle (LSP).

SOLID Principles Applied:
- LSP: Correctly implements IDatabaseConnection interface
- SRP: Single responsibility - SQLite database operations
- DIP: Implements abstraction, allowing easy substitution
"""

import sqlite3
import os
from typing import Optional, Dict, Any, List
from contextlib import contextmanager

from .database_interface import IDatabaseConnection
from ..errors import AppError, log_error


class DatabaseError(AppError):
    """Database operation errors."""
    pass


class SQLiteDatabase(IDatabaseConnection):
    """
    SQLite implementation of the database connection interface.
    
    This class manages SQLite database connections and provides methods
    for executing queries and managing transactions. It properly implements
    the IDatabaseConnection interface, ensuring it can be substituted
    wherever that interface is expected (LSP).
    
    Attributes:
        db_path: Path to the SQLite database file
        connection: Active SQLite connection
        
    SOLID Principles:
    - SRP: Manages only SQLite connection and query execution
    - LSP: Properly substitutable for IDatabaseConnection
    - DIP: Implements the abstraction defined in database_interface
    """
    
    def __init__(self, db_path: str):
        """
        Initialize SQLite database connection.
        
        Args:
            db_path: Path to SQLite database file
            
        Note:
            Database file and directory are created if they don't exist.
        """
        self.db_path = db_path
        self.connection: Optional[sqlite3.Connection] = None
        
        # Ensure database directory exists
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
    
    def connect(self) -> None:
        """
        Establish connection to SQLite database.
        
        Creates the database file if it doesn't exist.
        Enables row_factory for dictionary-like access to results.
        
        Raises:
            DatabaseError: If connection fails
        """
        try:
            if self.connection is None or not self.is_connected():
                self.connection = sqlite3.connect(self.db_path, check_same_thread=False)
                # Enable dictionary-like access to rows
                self.connection.row_factory = sqlite3.Row
                log_error(Exception(f"Connected to SQLite database: {self.db_path}"))
        except sqlite3.Error as exc:
            log_error(exc)
            raise DatabaseError(f"Failed to connect to database: {exc}") from exc
    
    def disconnect(self) -> None:
        """
        Close the database connection.
        
        Commits any pending transactions before closing.
        
        Raises:
            DatabaseError: If disconnection fails
        """
        try:
            if self.connection and self.is_connected():
                self.connection.commit()
                self.connection.close()
                self.connection = None
        except sqlite3.Error as exc:
            log_error(exc)
            raise DatabaseError(f"Failed to disconnect from database: {exc}") from exc
    
    def is_connected(self) -> bool:
        """
        Check if database connection is active.
        
        Returns:
            bool: True if connected, False otherwise
        """
        if self.connection is None:
            return False
        try:
            # Test connection with a simple query
            self.connection.execute("SELECT 1")
            return True
        except sqlite3.Error:
            return False
    
    def execute(self, query: str, params: Optional[tuple] = None) -> None:
        """
        Execute a database query without returning results.
        
        Automatically connects if not already connected.
        
        Args:
            query: SQL query string
            params: Optional query parameters
            
        Raises:
            DatabaseError: If query execution fails
        """
        if not self.is_connected():
            self.connect()
        
        try:
            cursor = self.connection.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            self.connection.commit()
        except sqlite3.Error as exc:
            log_error(exc)
            self.rollback()
            raise DatabaseError(f"Failed to execute query: {exc}") from exc
    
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
        if not self.is_connected():
            self.connect()
        
        try:
            cursor = self.connection.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            row = cursor.fetchone()
            if row:
                return dict(row)
            return None
        except sqlite3.Error as exc:
            log_error(exc)
            raise DatabaseError(f"Failed to fetch one result: {exc}") from exc
    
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
        if not self.is_connected():
            self.connect()
        
        try:
            cursor = self.connection.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        except sqlite3.Error as exc:
            log_error(exc)
            raise DatabaseError(f"Failed to fetch all results: {exc}") from exc
    
    def commit(self) -> None:
        """
        Commit the current transaction.
        
        Raises:
            DatabaseError: If commit fails
        """
        if not self.is_connected():
            return
        
        try:
            self.connection.commit()
        except sqlite3.Error as exc:
            log_error(exc)
            raise DatabaseError(f"Failed to commit transaction: {exc}") from exc
    
    def rollback(self) -> None:
        """
        Rollback the current transaction.
        
        Raises:
            DatabaseError: If rollback fails
        """
        if not self.is_connected():
            return
        
        try:
            self.connection.rollback()
        except sqlite3.Error as exc:
            log_error(exc)
            raise DatabaseError(f"Failed to rollback transaction: {exc}") from exc
    
    @contextmanager
    def transaction(self):
        """
        Context manager for database transactions.
        
        Automatically commits on success or rolls back on error.
        
        Example:
            with db.transaction():
                db.execute("INSERT INTO users ...")
                db.execute("UPDATE users ...")
        
        Yields:
            self: The database instance for chaining operations
        """
        try:
            yield self
            self.commit()
        except Exception as exc:
            self.rollback()
            raise exc
    
    def initialize_schema(self) -> None:
        """
        Initialize the database schema.
        
        Creates the users table if it doesn't exist.
        This method is called during application startup.
        
        Raises:
            DatabaseError: If schema creation fails
        """
        create_users_table = """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        
        create_index = """
        CREATE INDEX IF NOT EXISTS idx_username ON users(username)
        """
        
        try:
            self.execute(create_users_table)
            self.execute(create_index)
        except DatabaseError as exc:
            log_error(exc)
            raise DatabaseError(f"Failed to initialize database schema: {exc}") from exc
