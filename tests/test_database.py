"""
Unit tests for utils/database.py - Database class.
Tests singleton pattern, query execution, and user-related database operations.
Only covers implemented functionality (excludes TODO methods).
"""

import pytest
from utils.database import Database
from models.customer import Customer
from models.admin import Admin


class TestSingletonPattern:
    """Tests for Database singleton pattern implementation."""

    def test_get_instance_returns_database(self, test_database):
        """Verify get_instance returns a Database object."""
        db = Database.get_instance()
        assert isinstance(db, Database)

    def test_singleton_returns_same_instance(self, test_database):
        """Verify multiple calls to get_instance return the same object."""
        db1 = Database.get_instance()
        db2 = Database.get_instance()
        assert db1 is db2

    def test_new_returns_same_instance(self, test_database):
        """Verify creating new Database returns existing singleton."""
        db1 = Database()
        db2 = Database()
        assert db1 is db2


class TestExecuteQuery:
    """Tests for execute_query method (SELECT operations)."""

    def test_execute_query_returns_list(self, test_database):
        """Verify execute_query returns a list."""
        result = test_database.execute_query("SELECT 1 as value")
        assert isinstance(result, list)

    def test_execute_query_returns_dict_items(self, test_database):
        """Verify query results contain dictionaries."""
        result = test_database.execute_query("SELECT 1 as value")
        assert len(result) == 1
        assert isinstance(result[0], dict)
        assert result[0]["value"] == 1

    def test_execute_query_empty_table(self, test_database):
        """Verify empty table returns empty list."""
        result = test_database.execute_query("SELECT * FROM users")
        assert result == []

    def test_execute_query_with_params(self, test_database):
        """Verify parameterized query works correctly."""
        # Insert test data first
        test_database.execute_update(
            "INSERT INTO users (user_id, username, password_hash, email, role) VALUES (?, ?, ?, ?, ?)",
            ("u001", "testuser", "hash123", "test@example.com", "Customer")
        )

        # Query with parameter
        result = test_database.execute_query(
            "SELECT * FROM users WHERE username = ?",
            ("testuser",)
        )
        assert len(result) == 1
        assert result[0]["username"] == "testuser"

    def test_execute_query_invalid_sql_returns_empty(self, test_database):
        """Verify invalid SQL returns empty list instead of raising."""
        result = test_database.execute_query("SELECT * FROM nonexistent_table")
        assert result == []

    def test_execute_query_multiple_rows(self, test_database):
        """Verify query returns multiple rows correctly."""
        # Insert multiple users
        test_database.execute_update(
            "INSERT INTO users (user_id, username, password_hash, email, role) VALUES (?, ?, ?, ?, ?)",
            ("u001", "user1", "hash1", "user1@example.com", "Customer")
        )
        test_database.execute_update(
            "INSERT INTO users (user_id, username, password_hash, email, role) VALUES (?, ?, ?, ?, ?)",
            ("u002", "user2", "hash2", "user2@example.com", "Customer")
        )

        result = test_database.execute_query("SELECT * FROM users ORDER BY user_id")
        assert len(result) == 2


class TestExecuteUpdate:
    """Tests for execute_update method (INSERT, UPDATE, DELETE operations)."""

    def test_execute_update_insert_returns_true(self, test_database):
        """Verify successful INSERT returns True."""
        result = test_database.execute_update(
            "INSERT INTO users (user_id, username, password_hash, email, role) VALUES (?, ?, ?, ?, ?)",
            ("u001", "testuser", "hash123", "test@example.com", "Customer")
        )
        assert result is True

    def test_execute_update_data_persists(self, test_database):
        """Verify inserted data can be retrieved."""
        test_database.execute_update(
            "INSERT INTO users (user_id, username, password_hash, email, role) VALUES (?, ?, ?, ?, ?)",
            ("u001", "testuser", "hash123", "test@example.com", "Customer")
        )

        # Verify data exists
        result = test_database.execute_query("SELECT * FROM users WHERE user_id = ?", ("u001",))
        assert len(result) == 1
        assert result[0]["username"] == "testuser"

    def test_execute_update_update_operation(self, test_database):
        """Verify UPDATE operation works correctly."""
        # Insert first
        test_database.execute_update(
            "INSERT INTO users (user_id, username, password_hash, email, role) VALUES (?, ?, ?, ?, ?)",
            ("u001", "oldname", "hash123", "test@example.com", "Customer")
        )

        # Update username
        result = test_database.execute_update(
            "UPDATE users SET username = ? WHERE user_id = ?",
            ("newname", "u001")
        )
        assert result is True

        # Verify update
        user = test_database.execute_query("SELECT * FROM users WHERE user_id = ?", ("u001",))
        assert user[0]["username"] == "newname"

    def test_execute_update_delete_operation(self, test_database):
        """Verify DELETE operation works correctly."""
        # Insert first
        test_database.execute_update(
            "INSERT INTO users (user_id, username, password_hash, email, role) VALUES (?, ?, ?, ?, ?)",
            ("u001", "testuser", "hash123", "test@example.com", "Customer")
        )

        # Delete
        result = test_database.execute_update("DELETE FROM users WHERE user_id = ?", ("u001",))
        assert result is True

        # Verify deletion
        users = test_database.execute_query("SELECT * FROM users WHERE user_id = ?", ("u001",))
        assert len(users) == 0

    def test_execute_update_invalid_sql_returns_false(self, test_database):
        """Verify invalid SQL returns False."""
        result = test_database.execute_update("INSERT INTO nonexistent (col) VALUES (?)", ("val",))
        assert result is False

    def test_execute_update_constraint_violation_returns_false(self, test_database):
        """Verify constraint violation (duplicate key) returns False."""
        # Insert first
        test_database.execute_update(
            "INSERT INTO users (user_id, username, password_hash, email, role) VALUES (?, ?, ?, ?, ?)",
            ("u001", "testuser", "hash123", "test@example.com", "Customer")
        )

        # Try duplicate user_id
        result = test_database.execute_update(
            "INSERT INTO users (user_id, username, password_hash, email, role) VALUES (?, ?, ?, ?, ?)",
            ("u001", "another", "hash456", "another@example.com", "Customer")
        )
        assert result is False


class TestSaveUser:
    """Tests for save_user method."""

    def test_save_customer_returns_true(self, test_database, auth):
        """Verify saving Customer returns True."""
        customer = Customer(
            user_id="cust001",
            username="testcustomer",
            password_hash=auth.hash_password("password123"),
            email="customer@example.com"
        )

        result = test_database.save_user(customer)
        assert result is True

    def test_save_admin_returns_true(self, test_database, auth):
        """Verify saving Admin returns True."""
        admin = Admin(
            user_id="admin001",
            username="testadmin",
            password_hash=auth.hash_password("adminpass"),
            email="admin@example.com"
        )

        result = test_database.save_user(admin)
        assert result is True

    def test_save_user_data_persists(self, test_database, auth):
        """Verify saved user can be retrieved from database."""
        customer = Customer(
            user_id="cust001",
            username="testcustomer",
            password_hash=auth.hash_password("password123"),
            email="customer@example.com"
        )
        test_database.save_user(customer)

        # Retrieve and verify
        result = test_database.get_user("cust001")
        assert result is not None
        assert result["username"] == "testcustomer"
        assert result["email"] == "customer@example.com"
        assert result["role"] == "Customer"

    def test_save_user_duplicate_id_returns_false(self, test_database, auth):
        """Verify saving user with duplicate ID returns False."""
        customer1 = Customer("cust001", "user1", auth.hash_password("pass"), "user1@example.com")
        customer2 = Customer("cust001", "user2", auth.hash_password("pass"), "user2@example.com")

        test_database.save_user(customer1)
        result = test_database.save_user(customer2)
        assert result is False

    def test_save_user_duplicate_username_returns_false(self, test_database, auth):
        """Verify saving user with duplicate username returns False."""
        customer1 = Customer("cust001", "sameuser", auth.hash_password("pass"), "user1@example.com")
        customer2 = Customer("cust002", "sameuser", auth.hash_password("pass"), "user2@example.com")

        test_database.save_user(customer1)
        result = test_database.save_user(customer2)
        assert result is False

    def test_save_user_duplicate_email_returns_false(self, test_database, auth):
        """Verify saving user with duplicate email returns False."""
        customer1 = Customer("cust001", "user1", auth.hash_password("pass"), "same@example.com")
        customer2 = Customer("cust002", "user2", auth.hash_password("pass"), "same@example.com")

        test_database.save_user(customer1)
        result = test_database.save_user(customer2)
        assert result is False


class TestGetUser:
    """Tests for get_user and get_user_by_id methods."""

    def test_get_user_existing_returns_dict(self, test_database, auth):
        """Verify get_user returns dictionary for existing user."""
        customer = Customer("cust001", "testuser", auth.hash_password("pass"), "test@example.com")
        test_database.save_user(customer)

        result = test_database.get_user("cust001")
        assert isinstance(result, dict)
        assert result["user_id"] == "cust001"

    def test_get_user_nonexistent_returns_none(self, test_database):
        """Verify get_user returns None for non-existent user."""
        result = test_database.get_user("nonexistent")
        assert result is None

    def test_get_user_by_id_is_alias(self, test_database, auth):
        """Verify get_user_by_id returns same result as get_user."""
        customer = Customer("cust001", "testuser", auth.hash_password("pass"), "test@example.com")
        test_database.save_user(customer)

        result1 = test_database.get_user("cust001")
        result2 = test_database.get_user_by_id("cust001")
        assert result1 == result2


class TestGetUserByUsername:
    """Tests for get_user_by_username method."""

    def test_get_user_by_username_existing(self, test_database, auth):
        """Verify returns user dictionary for existing username."""
        customer = Customer("cust001", "testuser", auth.hash_password("pass"), "test@example.com")
        test_database.save_user(customer)

        result = test_database.get_user_by_username("testuser")
        assert result is not None
        assert result["username"] == "testuser"

    def test_get_user_by_username_nonexistent(self, test_database):
        """Verify returns None for non-existent username."""
        result = test_database.get_user_by_username("nonexistent")
        assert result is None

    def test_get_user_by_username_case_sensitive(self, test_database, auth):
        """Verify username lookup is case-sensitive."""
        customer = Customer("cust001", "TestUser", auth.hash_password("pass"), "test@example.com")
        test_database.save_user(customer)

        # Exact match should work
        assert test_database.get_user_by_username("TestUser") is not None
        # Different case should not match
        assert test_database.get_user_by_username("testuser") is None

    def test_get_user_by_username_empty_string(self, test_database):
        """Verify empty username returns None."""
        result = test_database.get_user_by_username("")
        assert result is None


class TestGetUserByEmail:
    """Tests for get_user_by_email method."""

    def test_get_user_by_email_existing(self, test_database, auth):
        """Verify returns user dictionary for existing email."""
        customer = Customer("cust001", "testuser", auth.hash_password("pass"), "test@example.com")
        test_database.save_user(customer)

        result = test_database.get_user_by_email("test@example.com")
        assert result is not None
        assert result["email"] == "test@example.com"

    def test_get_user_by_email_nonexistent(self, test_database):
        """Verify returns None for non-existent email."""
        result = test_database.get_user_by_email("nonexistent@example.com")
        assert result is None

    def test_get_user_by_email_empty_string(self, test_database):
        """Verify empty email returns None."""
        result = test_database.get_user_by_email("")
        assert result is None


class TestCloseConnection:
    """Tests for close method."""

    def test_close_succeeds(self, test_database):
        """Verify close method executes without error."""
        # Insert some data to ensure connection is active
        test_database.execute_update(
            "INSERT INTO users (user_id, username, password_hash, email, role) VALUES (?, ?, ?, ?, ?)",
            ("u001", "testuser", "hash", "test@example.com", "Customer")
        )

        # Close should not raise exception
        test_database.close()

    def test_close_allows_reconnect(self, test_database):
        """Verify database can reconnect after close."""
        test_database.close()

        # Should be able to query again (auto-reconnects)
        result = test_database.execute_query("SELECT 1 as value")
        assert result[0]["value"] == 1
