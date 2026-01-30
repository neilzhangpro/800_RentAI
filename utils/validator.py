"""
Validation utility class for Car Rental System.
Provides static methods for data validation.
"""

import re


class ValidationHelper:
    """
    Helper class with static methods for validating various data types.
    """

    @staticmethod
    def validate_email(email: str) -> bool:
        """
        Validate email address format.

        Args:
            email: Email address to validate

        Returns:
            True if email format is valid, False otherwise
        """
        if not email or not isinstance(email, str):
            return False
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))

    @staticmethod
    def validate_username(username: str) -> bool:
        """
        Validate username format.
        Username should be alphanumeric and 3-20 characters long.

        Args:
            username: Username to validate

        Returns:
            True if username format is valid, False otherwise
        """
        if not username or not isinstance(username, str):
            return False
        # Allow alphanumeric characters and underscore, 3-20 characters
        pattern = r'^[a-zA-Z0-9_]{3,20}$'
        return bool(re.match(pattern, username))

    @staticmethod
    def validate_password(password: str) -> bool:
        """
        Validate password strength.
        Password should be at least 6 characters long.

        Args:
            password: Password to validate

        Returns:
            True if password meets requirements, False otherwise
        """
        if not password or not isinstance(password, str):
            return False
        return len(password) >= 6
