"""
Admin model class for Car Rental System.
Represents system administrators with management privileges.
"""

from .user import User


class Admin(User):
    """
    Admin class representing system administrators.
    Inherits from User base class.
    """

    def __init__(self, user_id: str, username: str, password_hash: str, email: str):
        """
        Initialize an Admin object.

        Args:
            user_id: Unique identifier for the admin
            username: Admin's login username
            password_hash: Hashed password
            email: Admin's email address
        """
        super().__init__(user_id, username, password_hash, email, "Admin")

    def get_role(self) -> str:
        """
        Return admin role.
        Implementation of abstract method from User class.

        Returns:
            "Admin"
        """
        return "Admin"
