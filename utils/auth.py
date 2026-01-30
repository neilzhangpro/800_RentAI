"""
Authentication utility class for Car Rental System.
Handles password hashing, verification, and current user session management.
"""

import hashlib
from typing import Optional
from models.user import User


class Authentication:
    """
    Authentication helper class for password management and session handling.
    """
    
    _current_user: Optional[User] = None
    
    @staticmethod
    def hash_password(password: str) -> str:
        """
        Hash a plain text password using SHA-256.
        In production, use bcrypt or argon2 for better security.
        
        Args:
            password: Plain text password to hash
            
        Returns:
            Hashed password string
        """
        if not password:
            return ""
        # hash the password using SHA-256
        return hashlib.sha256(password.encode('utf-8')).hexdigest()
    
    @staticmethod
    def verify_password(password: str, password_hash: str) -> bool:
        """
        Verify if a plain text password matches the stored hash.
        
        Args:
            password: Plain text password to verify
            password_hash: Stored password hash
            
        Returns:
            True if password matches, False otherwise
        """
        if not password or not password_hash:
            return False
        # hash the password using SHA-256 and compare with the stored hash
        return Authentication.hash_password(password) == password_hash
    
    @classmethod
    def get_current_user(cls) -> Optional[User]:
        """
        Get the currently logged-in user.
        
        Returns:
            Current User object if logged in, None otherwise
        """
        return cls._current_user
    
    @classmethod
    def set_current_user(cls, user: Optional[User]) -> None:
        """
        Set the currently logged-in user.
        
        Args:
            user: User object to set as current user, or None to log out
        """
        cls._current_user = user
    
    @classmethod
    def is_logged_in(cls) -> bool:
        """
        Check if a user is currently logged in.
        
        Returns:
            True if user is logged in, False otherwise
        """
        return cls._current_user is not None
    
    @classmethod
    def logout(cls) -> None:
        """
        Log out the current user.
        """
        cls._current_user = None
