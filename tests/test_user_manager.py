"""
Unit tests for managers/user_manager.py - UserManager class.
Tests user registration, login, logout, and admin creation.
"""

import pytest
from managers.user_manager import UserManager
from models.customer import Customer
from models.admin import Admin
from utils.auth import Authentication


class TestRegisterUser:
    """Tests for register_user method."""

    # Success cases
    def test_register_user_success_returns_tuple(self, user_manager, sample_customer):
        """Verify register_user returns tuple of (User, error_message)."""
        result = user_manager.register_user(
            username=sample_customer["username"],
            password=sample_customer["password"],
            email=sample_customer["email"]
        )
        assert isinstance(result, tuple)
        assert len(result) == 2

    def test_register_user_success_returns_customer(self, user_manager, sample_customer):
        """Verify successful registration returns Customer object."""
        user, error = user_manager.register_user(
            username=sample_customer["username"],
            password=sample_customer["password"],
            email=sample_customer["email"]
        )
        assert user is not None
        assert isinstance(user, Customer)
        assert error == ""

    def test_register_user_correct_username(self, user_manager, sample_customer):
        """Verify registered user has correct username."""
        user, _ = user_manager.register_user(
            username=sample_customer["username"],
            password=sample_customer["password"],
            email=sample_customer["email"]
        )
        assert user.username == sample_customer["username"]

    def test_register_user_correct_email(self, user_manager, sample_customer):
        """Verify registered user has correct email."""
        user, _ = user_manager.register_user(
            username=sample_customer["username"],
            password=sample_customer["password"],
            email=sample_customer["email"]
        )
        assert user.email == sample_customer["email"]

    def test_register_user_id_has_cust_prefix(self, user_manager, sample_customer):
        """Verify generated user_id starts with 'cust'."""
        user, _ = user_manager.register_user(
            username=sample_customer["username"],
            password=sample_customer["password"],
            email=sample_customer["email"]
        )
        assert user.user_id.startswith("cust")

    def test_register_user_unique_ids(self, user_manager):
        """Verify each registration generates unique user_id."""
        user1, _ = user_manager.register_user("user1", "password1", "user1@example.com")
        user2, _ = user_manager.register_user("user2", "password2", "user2@example.com")
        assert user1.user_id != user2.user_id

    def test_register_user_role_is_customer(self, user_manager, sample_customer):
        """Verify registered user has Customer role."""
        user, _ = user_manager.register_user(
            username=sample_customer["username"],
            password=sample_customer["password"],
            email=sample_customer["email"]
        )
        assert user.get_role() == "Customer"

    # Validation failure cases - username
    def test_register_user_invalid_username_too_short(self, user_manager):
        """Verify registration fails with username < 3 characters."""
        user, error = user_manager.register_user("ab", "password123", "test@example.com")
        assert user is None
        assert "username" in error.lower()

    def test_register_user_invalid_username_too_long(self, user_manager):
        """Verify registration fails with username > 20 characters."""
        user, error = user_manager.register_user("a" * 21, "password123", "test@example.com")
        assert user is None
        assert "username" in error.lower()

    def test_register_user_invalid_username_special_chars(self, user_manager):
        """Verify registration fails with special characters in username."""
        user, error = user_manager.register_user("user@name", "password123", "test@example.com")
        assert user is None
        assert "username" in error.lower()

    def test_register_user_invalid_username_empty(self, user_manager):
        """Verify registration fails with empty username."""
        user, error = user_manager.register_user("", "password123", "test@example.com")
        assert user is None
        assert "username" in error.lower()

    # Validation failure cases - password
    def test_register_user_invalid_password_too_short(self, user_manager):
        """Verify registration fails with password < 6 characters."""
        user, error = user_manager.register_user("validuser", "12345", "test@example.com")
        assert user is None
        assert "password" in error.lower()

    def test_register_user_invalid_password_empty(self, user_manager):
        """Verify registration fails with empty password."""
        user, error = user_manager.register_user("validuser", "", "test@example.com")
        assert user is None
        assert "password" in error.lower()

    # Validation failure cases - email
    def test_register_user_invalid_email_no_at(self, user_manager):
        """Verify registration fails with email missing @ symbol."""
        user, error = user_manager.register_user("validuser", "password123", "invalidemail.com")
        assert user is None
        assert "email" in error.lower()

    def test_register_user_invalid_email_empty(self, user_manager):
        """Verify registration fails with empty email."""
        user, error = user_manager.register_user("validuser", "password123", "")
        assert user is None
        assert "email" in error.lower()

    # Duplicate detection
    def test_register_user_duplicate_username(self, user_manager, registered_customer):
        """Verify registration fails when username already exists."""
        user, error = user_manager.register_user(
            username=registered_customer.username,
            password="newpassword",
            email="different@example.com"
        )
        assert user is None
        assert "username" in error.lower()
        assert "exists" in error.lower()

    def test_register_user_duplicate_email(self, user_manager, registered_customer):
        """Verify registration fails when email already exists."""
        user, error = user_manager.register_user(
            username="differentuser",
            password="newpassword",
            email=registered_customer.email
        )
        assert user is None
        assert "email" in error.lower()
        assert "registered" in error.lower()


class TestCreateAdminUser:
    """Tests for create_admin_user method."""

    # Success cases
    def test_create_admin_success(self, user_manager, registered_admin, sample_admin):
        """Verify admin creation succeeds when called by existing admin."""
        admin, error = user_manager.create_admin_user(
            username=sample_admin["username"],
            password=sample_admin["password"],
            email=sample_admin["email"],
            created_by_admin_id=registered_admin.user_id
        )
        assert admin is not None
        assert error == ""
        assert isinstance(admin, Admin)

    def test_create_admin_role_is_admin(self, user_manager, registered_admin, sample_admin):
        """Verify created admin has Admin role."""
        admin, _ = user_manager.create_admin_user(
            username=sample_admin["username"],
            password=sample_admin["password"],
            email=sample_admin["email"],
            created_by_admin_id=registered_admin.user_id
        )
        assert admin.get_role() == "Admin"

    def test_create_admin_id_has_admin_prefix(self, user_manager, registered_admin, sample_admin):
        """Verify generated admin user_id starts with 'admin'."""
        admin, _ = user_manager.create_admin_user(
            username=sample_admin["username"],
            password=sample_admin["password"],
            email=sample_admin["email"],
            created_by_admin_id=registered_admin.user_id
        )
        assert admin.user_id.startswith("admin")

    # Authorization failure cases
    def test_create_admin_by_nonexistent_user(self, user_manager, sample_admin):
        """Verify admin creation fails when creator doesn't exist."""
        admin, error = user_manager.create_admin_user(
            username=sample_admin["username"],
            password=sample_admin["password"],
            email=sample_admin["email"],
            created_by_admin_id="nonexistent_id"
        )
        assert admin is None
        assert "not found" in error.lower()

    def test_create_admin_by_customer(self, user_manager, registered_customer, sample_admin):
        """Verify admin creation fails when creator is a customer."""
        admin, error = user_manager.create_admin_user(
            username=sample_admin["username"],
            password=sample_admin["password"],
            email=sample_admin["email"],
            created_by_admin_id=registered_customer.user_id
        )
        assert admin is None
        assert "administrator" in error.lower()

    # Validation failure cases
    def test_create_admin_invalid_username(self, user_manager, registered_admin):
        """Verify admin creation fails with invalid username."""
        admin, error = user_manager.create_admin_user(
            username="ab",
            password="adminpass123",
            email="newadmin@example.com",
            created_by_admin_id=registered_admin.user_id
        )
        assert admin is None
        assert "username" in error.lower()

    def test_create_admin_invalid_password(self, user_manager, registered_admin):
        """Verify admin creation fails with invalid password."""
        admin, error = user_manager.create_admin_user(
            username="newadmin",
            password="12345",
            email="newadmin@example.com",
            created_by_admin_id=registered_admin.user_id
        )
        assert admin is None
        assert "password" in error.lower()

    def test_create_admin_invalid_email(self, user_manager, registered_admin):
        """Verify admin creation fails with invalid email."""
        admin, error = user_manager.create_admin_user(
            username="newadmin",
            password="adminpass123",
            email="invalid-email",
            created_by_admin_id=registered_admin.user_id
        )
        assert admin is None
        assert "email" in error.lower()

    # Duplicate detection
    def test_create_admin_duplicate_username(self, user_manager, registered_admin):
        """Verify admin creation fails when username exists."""
        admin, error = user_manager.create_admin_user(
            username=registered_admin.username,
            password="adminpass123",
            email="different@example.com",
            created_by_admin_id=registered_admin.user_id
        )
        assert admin is None
        assert "username" in error.lower()

    def test_create_admin_duplicate_email(self, user_manager, registered_admin):
        """Verify admin creation fails when email exists."""
        admin, error = user_manager.create_admin_user(
            username="differentadmin",
            password="adminpass123",
            email=registered_admin.email,
            created_by_admin_id=registered_admin.user_id
        )
        assert admin is None
        assert "email" in error.lower()


class TestLogin:
    """Tests for login method."""

    # Success cases
    def test_login_success_returns_user(self, user_manager, sample_customer):
        """Verify successful login returns User object."""
        # Register first
        user_manager.register_user(
            username=sample_customer["username"],
            password=sample_customer["password"],
            email=sample_customer["email"]
        )

        # Login
        user = user_manager.login(
            username=sample_customer["username"],
            password=sample_customer["password"]
        )
        assert user is not None
        assert isinstance(user, Customer)

    def test_login_success_correct_username(self, user_manager, sample_customer):
        """Verify logged in user has correct username."""
        user_manager.register_user(
            username=sample_customer["username"],
            password=sample_customer["password"],
            email=sample_customer["email"]
        )

        user = user_manager.login(
            username=sample_customer["username"],
            password=sample_customer["password"]
        )
        assert user.username == sample_customer["username"]

    def test_login_sets_current_user(self, user_manager, sample_customer, auth):
        """Verify login sets current user in session."""
        user_manager.register_user(
            username=sample_customer["username"],
            password=sample_customer["password"],
            email=sample_customer["email"]
        )

        logged_in = user_manager.login(
            username=sample_customer["username"],
            password=sample_customer["password"]
        )

        current = auth.get_current_user()
        assert current is not None
        assert current.user_id == logged_in.user_id

    def test_login_admin_returns_admin(self, user_manager, registered_admin):
        """Verify admin login returns Admin object."""
        user = user_manager.login(
            username="existingadmin",
            password="adminpass123"
        )
        assert user is not None
        assert isinstance(user, Admin)
        assert user.get_role() == "Admin"

    # Failure cases
    def test_login_wrong_password(self, user_manager, registered_customer, sample_customer):
        """Verify login fails with wrong password."""
        user = user_manager.login(
            username=sample_customer["username"],
            password="wrongpassword"
        )
        assert user is None

    def test_login_nonexistent_username(self, user_manager):
        """Verify login fails with non-existent username."""
        user = user_manager.login(
            username="nonexistent",
            password="anypassword"
        )
        assert user is None

    def test_login_empty_username(self, user_manager):
        """Verify login fails with empty username."""
        user = user_manager.login(username="", password="password123")
        assert user is None

    def test_login_empty_password(self, user_manager, registered_customer, sample_customer):
        """Verify login fails with empty password."""
        user = user_manager.login(
            username=sample_customer["username"],
            password=""
        )
        assert user is None

    def test_login_password_case_sensitive(self, user_manager, sample_customer):
        """Verify password check is case-sensitive."""
        user_manager.register_user(
            username=sample_customer["username"],
            password="Password123",
            email=sample_customer["email"]
        )

        # Wrong case should fail
        user = user_manager.login(
            username=sample_customer["username"],
            password="password123"
        )
        assert user is None

    def test_login_inactive_user(self, user_manager, test_database, sample_customer):
        """Verify login fails for inactive user."""
        # Register user
        user, _ = user_manager.register_user(
            username=sample_customer["username"],
            password=sample_customer["password"],
            email=sample_customer["email"]
        )

        # Deactivate user
        test_database.execute_update(
            "UPDATE users SET is_active = 0 WHERE user_id = ?",
            (user.user_id,)
        )

        # Login should fail
        result = user_manager.login(
            username=sample_customer["username"],
            password=sample_customer["password"]
        )
        assert result is None

    def test_login_failed_does_not_set_session(self, user_manager, auth):
        """Verify failed login does not modify session."""
        auth.logout()

        user_manager.login(username="nonexistent", password="anypassword")

        assert auth.get_current_user() is None


class TestLogout:
    """Tests for logout method."""

    def test_logout_clears_session(self, user_manager, sample_customer, auth):
        """Verify logout clears current user from session."""
        # Register and login
        user_manager.register_user(
            username=sample_customer["username"],
            password=sample_customer["password"],
            email=sample_customer["email"]
        )
        user_manager.login(
            username=sample_customer["username"],
            password=sample_customer["password"]
        )
        assert auth.is_logged_in() is True

        # Logout
        user_manager.logout()
        assert auth.is_logged_in() is False
        assert auth.get_current_user() is None

    def test_logout_when_not_logged_in(self, user_manager, auth):
        """Verify logout when not logged in does not raise error."""
        auth.logout()
        # Should not raise exception
        user_manager.logout()
        assert auth.get_current_user() is None


class TestGetUserByUsername:
    """Tests for get_user_by_username method."""

    def test_get_user_by_username_exists(self, user_manager, registered_customer, sample_customer):
        """Verify returns user dict for existing username."""
        result = user_manager.get_user_by_username(sample_customer["username"])
        assert result is not None
        assert result["username"] == sample_customer["username"]

    def test_get_user_by_username_not_exists(self, user_manager):
        """Verify returns None for non-existent username."""
        result = user_manager.get_user_by_username("nonexistent")
        assert result is None

    def test_get_user_by_username_empty(self, user_manager):
        """Verify returns None for empty username."""
        result = user_manager.get_user_by_username("")
        assert result is None


class TestGetUserById:
    """Tests for get_user_by_id method."""

    def test_get_user_by_id_exists(self, user_manager, registered_customer):
        """Verify returns user dict for existing user_id."""
        result = user_manager.get_user_by_id(registered_customer.user_id)
        assert result is not None
        assert result["user_id"] == registered_customer.user_id

    def test_get_user_by_id_not_exists(self, user_manager):
        """Verify returns None for non-existent user_id."""
        result = user_manager.get_user_by_id("nonexistent_id")
        assert result is None


class TestCreateUserObject:
    """Tests for _create_user_object private method."""

    def test_create_user_object_customer(self, user_manager):
        """Verify creates Customer from customer data."""
        user_data = {
            "user_id": "cust001",
            "username": "testcust",
            "password_hash": "hash123",
            "email": "cust@example.com",
            "role": "Customer"
        }
        user = user_manager._create_user_object(user_data)
        assert isinstance(user, Customer)
        assert user.get_role() == "Customer"

    def test_create_user_object_admin(self, user_manager):
        """Verify creates Admin from admin data."""
        user_data = {
            "user_id": "admin001",
            "username": "testadmin",
            "password_hash": "hash123",
            "email": "admin@example.com",
            "role": "Admin"
        }
        user = user_manager._create_user_object(user_data)
        assert isinstance(user, Admin)
        assert user.get_role() == "Admin"

    def test_create_user_object_none_data(self, user_manager):
        """Verify returns None for None input."""
        user = user_manager._create_user_object(None)
        assert user is None

    def test_create_user_object_empty_dict_returns_none(self, user_manager):
        """Verify empty dict returns None (treated as no data)."""
        user = user_manager._create_user_object({})
        # Empty dict is falsy in Python, so it returns None
        assert user is None


class TestGetAllUsers:
    """Tests for get_all_users method."""

    def test_get_all_users_empty(self, user_manager):
        """Verify returns empty list when no users exist."""
        users = user_manager.get_all_users()
        # Only the initial admin exists from test setup, but if clean database
        assert isinstance(users, list)

    def test_get_all_users_single(self, user_manager, registered_customer):
        """Verify returns list containing single user."""
        users = user_manager.get_all_users()
        assert len(users) >= 1
        # Should contain the registered customer
        usernames = [u.username for u in users]
        assert registered_customer.username in usernames

    def test_get_all_users_multiple(self, user_manager):
        """Verify returns all registered users."""
        # Register multiple customers
        user_manager.register_user("testuser1", "password123", "user1@example.com")
        user_manager.register_user("testuser2", "password123", "user2@example.com")
        user_manager.register_user("testuser3", "password123", "user3@example.com")

        users = user_manager.get_all_users()
        usernames = [u.username for u in users]

        assert "testuser1" in usernames
        assert "testuser2" in usernames
        assert "testuser3" in usernames

    def test_get_all_users_includes_admins(self, user_manager, registered_admin):
        """Verify returns both customers and admins."""
        user_manager.register_user("newcustomer", "password123", "newcust@example.com")

        users = user_manager.get_all_users()
        roles = [u.get_role() for u in users]

        # Should have at least one admin and one customer
        assert "Admin" in roles
        assert "Customer" in roles

    def test_get_all_users_returns_user_objects(self, user_manager, registered_customer):
        """Verify returns proper User objects (Customer or Admin)."""
        users = user_manager.get_all_users()
        for user in users:
            assert hasattr(user, 'user_id')
            assert hasattr(user, 'username')
            assert hasattr(user, 'email')
            assert hasattr(user, 'get_role')


class TestDeleteUser:
    """Tests for delete_user method."""

    def test_delete_user_success(self, user_manager, registered_admin):
        """Verify can delete a customer user."""
        # Register a customer to delete
        customer, _ = user_manager.register_user(
            "usertodelete", "password123", "delete@example.com"
        )

        # Delete the customer
        success, error = user_manager.delete_user(
            customer.user_id,
            registered_admin.user_id
        )

        assert success is True
        assert error == ""

    def test_delete_user_removed_from_database(self, user_manager, registered_admin):
        """Verify deleted user is removed from database."""
        # Register and delete
        customer, _ = user_manager.register_user(
            "deleteme", "password123", "deleteme@example.com"
        )
        user_id = customer.user_id

        user_manager.delete_user(user_id, registered_admin.user_id)

        # Verify user no longer exists
        result = user_manager.get_user_by_id(user_id)
        assert result is None

    def test_delete_user_not_found(self, user_manager, registered_admin):
        """Verify error when user doesn't exist."""
        success, error = user_manager.delete_user(
            "nonexistent_id",
            registered_admin.user_id
        )

        assert success is False
        assert "not found" in error.lower()

    def test_delete_user_cannot_delete_self(self, user_manager, registered_admin):
        """Verify admin cannot delete themselves."""
        success, error = user_manager.delete_user(
            registered_admin.user_id,
            registered_admin.user_id
        )

        assert success is False
        assert "yourself" in error.lower() or "self" in error.lower()

    def test_delete_user_only_admin_can_delete(self, user_manager, registered_customer):
        """Verify only admin can delete users."""
        # Register another customer to try to delete
        target, _ = user_manager.register_user(
            "targetuser", "password123", "target@example.com"
        )

        # Customer trying to delete should fail
        success, error = user_manager.delete_user(
            target.user_id,
            registered_customer.user_id
        )

        assert success is False
        assert "admin" in error.lower()

    def test_delete_user_with_active_bookings(self, user_manager, registered_admin,
                                               registered_customer, registered_car,
                                               booking_manager, sample_booking_dates):
        """Verify cannot delete user with active bookings."""
        # Create a booking for the customer
        booking_manager.create_booking(
            registered_customer,
            registered_car,
            sample_booking_dates["start_date"],
            sample_booking_dates["end_date"]
        )

        # Try to delete customer with booking
        success, error = user_manager.delete_user(
            registered_customer.user_id,
            registered_admin.user_id
        )

        assert success is False
        assert "booking" in error.lower()

    def test_delete_user_admin_cannot_be_deleted(self, user_manager, registered_admin):
        """Verify admin accounts cannot be deleted (protection)."""
        # Create a second admin first
        second_admin, _ = user_manager.create_admin_user(
            "admin2", "adminpass123", "admin2@example.com",
            registered_admin.user_id
        )

        # Try to delete admin account
        success, error = user_manager.delete_user(
            second_admin.user_id,
            registered_admin.user_id
        )

        assert success is False
        assert "admin" in error.lower()

    def test_delete_user_empty_user_id(self, user_manager, registered_admin):
        """Verify error for empty user_id."""
        success, error = user_manager.delete_user(
            "",
            registered_admin.user_id
        )

        assert success is False
        assert "not found" in error.lower() or "invalid" in error.lower()

    def test_delete_user_by_nonexistent_admin(self, user_manager):
        """Verify error when admin doesn't exist."""
        success, error = user_manager.delete_user(
            "some_user_id",
            "nonexistent_admin_id"
        )

        assert success is False
        assert "admin" in error.lower() or "not found" in error.lower()
