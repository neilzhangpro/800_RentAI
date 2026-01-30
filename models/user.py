"""
User base class for Car Rental System.
Abstract base class demonstrating inheritance and polymorphism.
"""

from abc import ABC, abstractmethod


class User(ABC):
    """
    Abstract base class for all users in the system.
    Demonstrates inheritance and polymorphism.
    """
    
    def __init__(self, user_id: str, username: str, password_hash: str, email: str, role: str):
        """
        Initialize a User object.
        
        Args:
            user_id: Unique identifier for the user
            username: User's login username
            password_hash: Hashed password (never store plain text)
            email: User's email address
            role: User's role (Customer or Admin)
        """
        self._user_id = user_id
        self._username = username
        self._password_hash = password_hash
        self._email = email
        self._role = role
    
    @property
    def user_id(self) -> str:
        """Get user ID."""
        return self._user_id
    
    @property
    def username(self) -> str:
        """Get username."""
        return self._username
    
    @property
    def email(self) -> str:
        """Get email."""
        return self._email
    
    @property
    def role(self) -> str:
        """Get role."""
        return self._role
    
    @abstractmethod
    def get_role(self) -> str:
        """
        Abstract method to get user role.
        Must be implemented by subclasses (demonstrates polymorphism).
        
        Returns:
            User role as string
        """
        pass
