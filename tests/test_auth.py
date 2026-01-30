"""
Unit tests for utils/auth.py - Authentication class.
Tests password hashing, verification, and session management.
"""

import pytest
from utils.auth import Authentication
from models.customer import Customer
from models.admin import Admin


class TestHashPassword:
    """Tests for hash_password static method."""

    def test_hash_password_returns_string(self, auth):
        """Verify hash_password returns a string type."""
        result = auth.hash_password("password123")
        assert isinstance(result, str)

    def test_hash_password_returns_64_char_hex(self, auth):
        """Verify SHA-256 hash produces 64 character hex string."""
        result = auth.hash_password("anypassword")
        assert len(result) == 64
        assert all(c in "0123456789abcdef" for c in result)

    def test_hash_password_deterministic(self, auth):
        """Verify same password always produces same hash."""
        password = "consistent_password"
        hash1 = auth.hash_password(password)
        hash2 = auth.hash_password(password)
        assert hash1 == hash2

    def test_hash_password_different_inputs_different_hashes(self, auth):
        """Verify different passwords produce different hashes."""
        hash1 = auth.hash_password("password1")
        hash2 = auth.hash_password("password2")
        assert hash1 != hash2

    def test_hash_password_case_sensitive(self, auth):
        """Verify password hashing is case-sensitive."""
        hash_lower = auth.hash_password("password")
        hash_upper = auth.hash_password("PASSWORD")
        hash_mixed = auth.hash_password("Password")
        assert hash_lower != hash_upper
        assert hash_lower != hash_mixed
        assert hash_upper != hash_mixed

    def test_hash_password_empty_returns_empty(self, auth):
        """Verify empty password returns empty string."""
        assert auth.hash_password("") == ""

    def test_hash_password_none_returns_empty(self, auth):
        """Verify None password returns empty string."""
        assert auth.hash_password(None) == ""

    def test_hash_password_with_spaces(self, auth):
        """Verify password with spaces is hashed correctly."""
        result = auth.hash_password("password with spaces")
        assert len(result) == 64

    def test_hash_password_special_characters(self, auth):
        """Verify password with special characters is hashed correctly."""
        result = auth.hash_password("p@$$w0rd!#%^&*()")
        assert len(result) == 64

    def test_hash_password_unicode(self, auth):
        """Verify Unicode password is hashed correctly."""
        result = auth.hash_password("密码测试パスワード")
        assert len(result) == 64

    def test_hash_password_known_value(self, auth):
        """Verify hash matches known SHA-256 value for 'admin123'."""
        # Pre-computed SHA-256 hash of 'admin123'
        expected = "240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9"
        result = auth.hash_password("admin123")
        assert result == expected


class TestVerifyPassword:
    """Tests for verify_password static method."""

    def test_verify_password_correct_match(self, auth):
        """Verify correct password returns True."""
        password = "correct_password"
        password_hash = auth.hash_password(password)
        assert auth.verify_password(password, password_hash) is True

    def test_verify_password_incorrect_no_match(self, auth):
        """Verify incorrect password returns False."""
        password_hash = auth.hash_password("correct_password")
        assert auth.verify_password("wrong_password", password_hash) is False

    def test_verify_password_empty_password_returns_false(self, auth):
        """Verify empty password returns False."""
        password_hash = auth.hash_password("somepassword")
        assert auth.verify_password("", password_hash) is False

    def test_verify_password_none_password_returns_false(self, auth):
        """Verify None password returns False."""
        password_hash = auth.hash_password("somepassword")
        assert auth.verify_password(None, password_hash) is False

    def test_verify_password_empty_hash_returns_false(self, auth):
        """Verify empty hash returns False."""
        assert auth.verify_password("password", "") is False

    def test_verify_password_none_hash_returns_false(self, auth):
        """Verify None hash returns False."""
        assert auth.verify_password("password", None) is False

    def test_verify_password_both_empty_returns_false(self, auth):
        """Verify both empty values return False."""
        assert auth.verify_password("", "") is False

    def test_verify_password_both_none_returns_false(self, auth):
        """Verify both None values return False."""
        assert auth.verify_password(None, None) is False

    def test_verify_password_case_sensitive(self, auth):
        """Verify password verification is case-sensitive."""
        password_hash = auth.hash_password("CaseSensitive")
        assert auth.verify_password("CaseSensitive", password_hash) is True
        assert auth.verify_password("casesensitive", password_hash) is False
        assert auth.verify_password("CASESENSITIVE", password_hash) is False


class TestGetCurrentUser:
    """Tests for get_current_user class method."""

    def test_get_current_user_initially_none(self, auth):
        """Verify current user is None when no one is logged in."""
        Authentication._current_user = None
        assert auth.get_current_user() is None

    def test_get_current_user_after_set(self, auth):
        """Verify get_current_user returns the set user."""
        customer = Customer("cust001", "testuser", "hash", "test@example.com")
        auth.set_current_user(customer)

        result = auth.get_current_user()
        assert result is customer


class TestSetCurrentUser:
    """Tests for set_current_user class method."""

    def test_set_current_user_customer(self, auth):
        """Verify setting Customer as current user."""
        customer = Customer("cust001", "testcust", "hash", "cust@example.com")
        auth.set_current_user(customer)
        assert auth.get_current_user() == customer

    def test_set_current_user_admin(self, auth):
        """Verify setting Admin as current user."""
        admin = Admin("admin001", "testadmin", "hash", "admin@example.com")
        auth.set_current_user(admin)
        assert auth.get_current_user() == admin

    def test_set_current_user_none_clears_session(self, auth):
        """Verify setting None clears the current user."""
        customer = Customer("cust001", "testuser", "hash", "test@example.com")
        auth.set_current_user(customer)
        assert auth.get_current_user() is not None

        auth.set_current_user(None)
        assert auth.get_current_user() is None

    def test_set_current_user_replaces_previous(self, auth):
        """Verify setting new user replaces previous user."""
        customer1 = Customer("cust001", "user1", "hash", "user1@example.com")
        customer2 = Customer("cust002", "user2", "hash", "user2@example.com")

        auth.set_current_user(customer1)
        assert auth.get_current_user().username == "user1"

        auth.set_current_user(customer2)
        assert auth.get_current_user().username == "user2"


class TestIsLoggedIn:
    """Tests for is_logged_in class method."""

    def test_is_logged_in_false_when_no_user(self, auth):
        """Verify is_logged_in returns False when no user is set."""
        Authentication._current_user = None
        assert auth.is_logged_in() is False

    def test_is_logged_in_true_when_user_set(self, auth):
        """Verify is_logged_in returns True when user is set."""
        customer = Customer("cust001", "testuser", "hash", "test@example.com")
        auth.set_current_user(customer)
        assert auth.is_logged_in() is True

    def test_is_logged_in_false_after_logout(self, auth):
        """Verify is_logged_in returns False after logout."""
        customer = Customer("cust001", "testuser", "hash", "test@example.com")
        auth.set_current_user(customer)
        assert auth.is_logged_in() is True

        auth.logout()
        assert auth.is_logged_in() is False


class TestLogout:
    """Tests for logout class method."""

    def test_logout_clears_current_user(self, auth):
        """Verify logout sets current user to None."""
        customer = Customer("cust001", "testuser", "hash", "test@example.com")
        auth.set_current_user(customer)

        auth.logout()
        assert auth.get_current_user() is None

    def test_logout_when_not_logged_in(self, auth):
        """Verify logout when not logged in does not raise error."""
        Authentication._current_user = None
        # Should not raise exception
        auth.logout()
        assert auth.get_current_user() is None

    def test_logout_multiple_times(self, auth):
        """Verify multiple logout calls do not raise errors."""
        customer = Customer("cust001", "testuser", "hash", "test@example.com")
        auth.set_current_user(customer)

        auth.logout()
        auth.logout()
        auth.logout()
        assert auth.get_current_user() is None


class TestSessionPersistence:
    """Tests for session state across instances."""

    def test_session_shared_across_instances(self, auth):
        """Verify session state is shared across Authentication instances."""
        customer = Customer("cust001", "testuser", "hash", "test@example.com")
        auth.set_current_user(customer)

        # Create new instance
        auth2 = Authentication()
        assert auth2.get_current_user() == customer

    def test_logout_affects_all_instances(self, auth):
        """Verify logout from one instance affects all instances."""
        customer = Customer("cust001", "testuser", "hash", "test@example.com")
        auth.set_current_user(customer)

        auth2 = Authentication()
        auth.logout()

        assert auth2.is_logged_in() is False

    def test_class_method_access_without_instance(self):
        """Verify class methods work without creating an instance."""
        Authentication._current_user = None

        customer = Customer("cust001", "testuser", "hash", "test@example.com")
        Authentication.set_current_user(customer)

        assert Authentication.get_current_user() == customer
        assert Authentication.is_logged_in() is True

        Authentication.logout()
        assert Authentication.is_logged_in() is False
