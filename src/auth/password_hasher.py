"""
Password Hasher Module

This module provides password hashing functionality following the
Open/Closed Principle (OCP) and Single Responsibility Principle (SRP).

SOLID Principles Applied:
- SRP: Focused solely on password hashing operations
- OCP: Extensible to support different hashing algorithms
- DIP: Provides abstraction for password hashing
"""

from abc import ABC, abstractmethod
import bcrypt

from ..errors import AuthError, log_error


class IPasswordHasher(ABC):
    """
    Interface for password hashing operations.
    
    This interface defines the contract for password hashing and verification,
    allowing different hashing algorithms to be used interchangeably.
    
    SOLID Principles:
    - SRP: Single responsibility - password hashing
    - OCP: Open for extension (new hashers), closed for modification
    - DIP: Abstraction that high-level modules depend on
    """
    
    @abstractmethod
    def hash_password(self, plain_password: str) -> str:
        """
        Hash a plain text password.
        
        Args:
            plain_password: Plain text password to hash
            
        Returns:
            str: Hashed password as string
            
        Raises:
            AuthError: If hashing fails
        """
        pass
    
    @abstractmethod
    def verify_password(self, plain_password: str, password_hash: str) -> bool:
        """
        Verify a plain text password against a hash.
        
        Args:
            plain_password: Plain text password to verify
            password_hash: Hashed password to compare against
            
        Returns:
            bool: True if password matches, False otherwise
            
        Raises:
            AuthError: If verification fails
        """
        pass


class BcryptPasswordHasher(IPasswordHasher):
    """
    Password hasher implementation using bcrypt algorithm.
    
    Bcrypt is a secure password hashing function designed to be
    computationally expensive, making it resistant to brute-force attacks.
    
    This class implements the IPasswordHasher interface and can be
    substituted with other implementations following the Liskov
    Substitution Principle (LSP).
    
    SOLID Principles:
    - SRP: Focused solely on bcrypt password hashing
    - LSP: Properly implements IPasswordHasher interface
    - OCP: Existing code remains unchanged when adding new hashers
    """
    
    def __init__(self, rounds: int = 12):
        """
        Initialize bcrypt hasher with specified number of rounds.
        
        Args:
            rounds: Number of bcrypt rounds (higher = more secure but slower)
                   Default is 12, which is recommended for most use cases
        """
        self.rounds = rounds
    
    def hash_password(self, plain_password: str) -> str:
        """
        Hash a plain text password using bcrypt.
        
        Args:
            plain_password: Plain text password to hash
            
        Returns:
            str: Hashed password as UTF-8 string
            
        Raises:
            AuthError: If hashing fails
        """
        try:
            # Generate salt and hash password
            password_bytes = plain_password.encode('utf-8')
            salt = bcrypt.gensalt(rounds=self.rounds)
            hashed = bcrypt.hashpw(password_bytes, salt)
            
            # Return as string for database storage
            return hashed.decode('utf-8')
        except Exception as exc:
            log_error(exc)
            raise AuthError(f"Failed to hash password: {exc}") from exc
    
    def verify_password(self, plain_password: str, password_hash: str) -> bool:
        """
        Verify a plain text password against a bcrypt hash.
        
        Args:
            plain_password: Plain text password to verify
            password_hash: Bcrypt hashed password to compare against
            
        Returns:
            bool: True if password matches, False otherwise
            
        Raises:
            AuthError: If verification fails unexpectedly
        """
        try:
            password_bytes = plain_password.encode('utf-8')
            hash_bytes = password_hash.encode('utf-8')
            
            # bcrypt.checkpw returns True if match, False otherwise
            return bcrypt.checkpw(password_bytes, hash_bytes)
        except ValueError:
            # Invalid hash format
            return False
        except Exception as exc:
            log_error(exc)
            # Don't raise on verification failure, just return False
            return False


# Example of OCP: If we wanted to add a different hashing algorithm,
# we would create a new class implementing IPasswordHasher without
# modifying existing code:
#
# class Argon2PasswordHasher(IPasswordHasher):
#     def hash_password(self, plain_password: str) -> str:
#         # Argon2 implementation
#         pass
#
#     def verify_password(self, plain_password: str, password_hash: str) -> bool:
#         # Argon2 verification
#         pass
