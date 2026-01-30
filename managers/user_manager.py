"""
User Manager class for Car Rental System.
Handles user registration, login, and authentication operations.
"""

from typing import Optional, Dict, Any, List, Tuple
from models.user import User
from models.customer import Customer
from models.admin import Admin
from utils.database import Database
from utils.auth import Authentication
from utils.validator import ValidationHelper
from config import ROLE_CUSTOMER, ROLE_ADMIN
import re
import uuid


class UserManager:
    """
    Manages user-related operations including registration and login.
    """
    
    def __init__(self):
        """Initialize UserManager with database connection."""
        self._db = Database.get_instance()
        self._auth = Authentication()
        self._validator = ValidationHelper()
    
    def register_user(self, username: str, password: str, email: str) -> tuple[Optional[User], str]:
        """
        Register a new customer user in the system.
        Note: This method only creates Customer accounts. Use create_admin_user() for Admin accounts.

        Args:
            username: Desired username (3-20 alphanumeric characters)
            password: Plain text password (min 6 characters)
            email: User's email address

        Returns:
            Tuple of (User object, error_message):
            - (User, "") if successful
            - (None, error_message) if failed with specific reason
        """
        # Step 1: Validate username format
        if not self._validator.validate_username(username):
            return None, "Invalid username format. Must be 3-20 alphanumeric characters."

        # Step 2: Validate password strength
        if not self._validator.validate_password(password):
            return None, "Invalid password. Must be at least 6 characters."

        # Step 3: Validate email format
        if not self._validator.validate_email(email):
            return None, "Invalid email format."

        # Step 4: Check if username already exists in database
        if self.get_user_by_username(username):
            return None, "Username already exists. Please choose a different username."

        # Step 5: Check if email already exists in database
        if self._db.get_user_by_email(email):
            return None, "Email already registered. Please use a different email."

        # Step 6: Hash password for secure storage
        password_hash = self._auth.hash_password(password)

        # Step 7: Generate unique user_id with prefix 'cust'
        user_id = f"cust{str(uuid.uuid4())[:8]}"

        # Step 8: Create Customer object
        customer = Customer(user_id, username, password_hash, email)

        # Step 9: Save to database
        if self._db.save_user(customer):
            return customer, ""

        # Database save failed
        return None, "Failed to save user to database. Please try again."
    
    def create_admin_user(self, username: str, password: str, email: str,
                          created_by_admin_id: str) -> tuple[Optional[Admin], str]:
        """
        Create a new admin user. Only existing admins can call this method.
        This ensures admin accounts can only be created by authorized personnel.

        Args:
            username: Desired username (3-20 alphanumeric characters)
            password: Plain text password (min 6 characters)
            email: User's email address
            created_by_admin_id: ID of the admin creating this account (for authorization)

        Returns:
            Tuple of (Admin object, error_message):
            - (Admin, "") if successful
            - (None, error_message) if failed with specific reason
        """
        # Step 1: Verify the creator is a valid admin user
        creator_data = self._db.get_user_by_id(created_by_admin_id)
        if not creator_data:
            return None, "Creator admin not found."

        # Check if creator has admin role
        if creator_data.get('role') != ROLE_ADMIN:
            return None, "Only administrators can create admin accounts."

        # Step 2: Validate username format
        if not self._validator.validate_username(username):
            return None, "Invalid username format. Must be 3-20 alphanumeric characters."

        # Step 3: Validate password strength
        if not self._validator.validate_password(password):
            return None, "Invalid password. Must be at least 6 characters."

        # Step 4: Validate email format
        if not self._validator.validate_email(email):
            return None, "Invalid email format."

        # Step 5: Check if username already exists in database
        if self.get_user_by_username(username):
            return None, "Username already exists. Please choose a different username."

        # Step 6: Check if email already exists in database
        if self._db.get_user_by_email(email):
            return None, "Email already registered. Please use a different email."

        # Step 7: Hash password for secure storage
        password_hash = self._auth.hash_password(password)

        # Step 8: Generate unique user_id with prefix 'admin'
        user_id = f"admin{str(uuid.uuid4())[:8]}"

        # Step 9: Create Admin object
        admin = Admin(user_id, username, password_hash, email)

        # Step 10: Save to database
        if self._db.save_user(admin):
            return admin, ""

        # Database save failed
        return None, "Failed to save admin to database. Please try again."
    
    def login(self, username: str, password: str) -> Optional[User]:
        """
        Authenticate user and perform login.
        
        Args:
            username: User's username
            password: Plain text password
            
        Returns:
            User object if login successful, None otherwise
        """
         # 1. Get user from database by username
        user_data = self.get_user_by_username(username)
        if not user_data:
            return None
        
        # 2. Verify password
        stored_hash = user_data['password_hash']
        if not self._auth.verify_password(password, stored_hash):
            return None
        
        # 3. Check if user is active
        if not user_data.get('is_active', 0):
            return None
        
        # 4. Create User object (Customer or Admin based on role)
        user = self._create_user_object(user_data)
        if not user:
            return None
        
        # 5. Set as current user
        self._auth.set_current_user(user)
        
        # 6. Return User object
        return user
    
    def logout(self) -> None:
        """
        Log out the current user.
        """
        self._auth.logout()
    
    def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve user information by username.
        
        Args:
            username: Username to search for
            
        Returns:
            User dictionary if found, None otherwise
        """
        return self._db.get_user_by_username(username)

    
    def get_user_by_id(self, user_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve user information by user ID.
        
        Args:
            user_id: User ID to search for
            
        Returns:
            User dictionary if found, None otherwise
        """
        return self._db.get_user_by_id(user_id)
    
    def _create_user_object(self, user_data: Dict[str, Any]) -> Optional[User]:
        """
        Create User object (Customer or Admin) from database data.
        
        Args:
            user_data: Dictionary containing user data from database
            
        Returns:
            User object (Customer or Admin)
        """
        if not user_data:
            return None
        
        # safe way to get role
        role = user_data.get('role','Customer')
        user_id = user_data.get('user_id','')
        username = user_data.get('username','')
        password_hash = user_data.get('password_hash','')
        email = user_data.get('email','')
        if role == ROLE_ADMIN:
            return Admin(user_id, username, password_hash, email)
        else:
            return Customer(user_id, username, password_hash, email)

    def get_all_users(self) -> List[User]:
        """
        Get all users from the system.
        Returns a list of User objects (Customer or Admin).

        Returns:
            List of User objects
        """
        # Get all user records from database
        user_records = self._db.get_all_users()

        # Convert database records to User objects
        users = []
        for record in user_records:
            user = self._create_user_object(record)
            if user:
                users.append(user)

        return users

    def delete_user(self, user_id: str, admin_user_id: str) -> Tuple[bool, str]:
        """
        Delete a user from the system.
        Only admins can delete users. Cannot delete admin accounts or self.

        Args:
            user_id: ID of the user to delete
            admin_user_id: ID of the admin performing the deletion

        Returns:
            Tuple of (success, error_message):
            - (True, "") if successful
            - (False, error_message) if failed
        """
        # Step 1: Verify the admin performing the action
        admin_data = self._db.get_user_by_id(admin_user_id)
        if not admin_data:
            return False, "Admin user not found."

        # Check if the user performing delete is an admin
        if admin_data.get('role') != ROLE_ADMIN:
            return False, "Only administrators can delete users."

        # Step 2: Prevent admin from deleting themselves
        if user_id == admin_user_id:
            return False, "You cannot delete yourself."

        # Step 3: Get the user to be deleted
        user_data = self._db.get_user_by_id(user_id)
        if not user_data:
            return False, "User not found."

        # Step 4: Prevent deletion of admin accounts
        if user_data.get('role') == ROLE_ADMIN:
            return False, "Admin accounts cannot be deleted."

        # Step 5: Check if user has active bookings
        if self._db.has_active_bookings_for_user(user_id):
            return False, "Cannot delete user with active bookings."

        # Step 6: Delete the user from database
        if self._db.delete_user(user_id):
            return True, ""

        return False, "Failed to delete user from database."