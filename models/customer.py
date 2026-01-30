"""
Customer model class for Car Rental System.
Represents regular users who can rent cars.
"""

from typing import List
from .user import User


class Customer(User):
    """
    Customer class representing regular users who can rent cars.
    Inherits from User base class.
    """

    def __init__(self, user_id: str, username: str, password_hash: str, email: str):
        """
        Initialize a Customer object.

        Args:
            user_id: Unique identifier for the customer
            username: Customer's login username
            password_hash: Hashed password
            email: Customer's email address
        """
        super().__init__(user_id, username, password_hash, email, "Customer")

    def get_role(self) -> str:
        """
        Return customer role.
        Implementation of abstract method from User class.

        Returns:
            "Customer"
        """
        return "Customer"
