"""
Pytest configuration and shared fixtures for Car Rental System tests.
Provides database setup, authentication fixtures, and sample data.
"""

import pytest
import sqlite3
import os
import sys
import tempfile
import shutil

# Add project root to Python path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture(scope="function")
def temp_db_path():
    """
    Create a temporary database file path for testing.
    Each test function gets a fresh, isolated database.

    Yields:
        str: Path to the temporary database file
    """
    # Create temporary directory
    temp_dir = tempfile.mkdtemp()
    db_path = os.path.join(temp_dir, "test_car_rental.db")

    yield db_path

    # Cleanup after test completes
    shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture(scope="function")
def test_database(temp_db_path, monkeypatch):
    """
    Initialize a test database with users table schema.
    Patches DB_PATH to use temporary database for isolation.

    Args:
        temp_db_path: Path to temporary database file
        monkeypatch: Pytest fixture for patching

    Yields:
        Database: Configured database instance for testing
    """
    from utils.database import Database

    # Reset singleton before patching to ensure clean state
    Database._instance = None

    # Patch DB_PATH in both config and database modules
    import config
    from utils import database as db_module
    monkeypatch.setattr(config, "DB_PATH", temp_db_path)
    monkeypatch.setattr(db_module, "DB_PATH", temp_db_path)

    # Create database schema
    conn = sqlite3.connect(temp_db_path)
    cursor = conn.cursor()

    # Create users table with all required columns
    cursor.execute("""
        CREATE TABLE users (
            user_id VARCHAR(50) PRIMARY KEY,
            username VARCHAR(100) NOT NULL UNIQUE,
            password_hash VARCHAR(255) NOT NULL,
            email VARCHAR(100) NOT NULL UNIQUE,
            role VARCHAR(20) NOT NULL CHECK(role IN ('Customer', 'Admin')),
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            is_active BOOLEAN DEFAULT 1
        )
    """)

    # Create cars table for car management testing
    cursor.execute("""
        CREATE TABLE cars (
            car_id VARCHAR(50) PRIMARY KEY,
            make VARCHAR(100) NOT NULL,
            model VARCHAR(100) NOT NULL,
            year INTEGER NOT NULL,
            mileage REAL NOT NULL DEFAULT 0,
            is_available BOOLEAN NOT NULL DEFAULT 1,
            min_rent_period INTEGER NOT NULL DEFAULT 1,
            max_rent_period INTEGER NOT NULL DEFAULT 30,
            daily_rate REAL NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Create bookings table for booking management
    cursor.execute("""
        CREATE TABLE bookings (
            booking_id VARCHAR(50) PRIMARY KEY,
            customer_id VARCHAR(50) NOT NULL,
            car_id VARCHAR(50) NOT NULL,
            start_date DATE NOT NULL,
            end_date DATE NOT NULL,
            total_fee REAL NOT NULL,
            status VARCHAR(20) NOT NULL DEFAULT 'Pending',
            approved_by VARCHAR(50),
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (customer_id) REFERENCES users(user_id),
            FOREIGN KEY (car_id) REFERENCES cars(car_id),
            FOREIGN KEY (approved_by) REFERENCES users(user_id)
        )
    """)

    # Create indexes for query optimization
    cursor.execute("CREATE INDEX idx_users_username ON users(username)")
    cursor.execute("CREATE INDEX idx_users_email ON users(email)")
    cursor.execute("CREATE INDEX idx_cars_available ON cars(is_available)")
    cursor.execute("CREATE INDEX idx_bookings_car ON bookings(car_id)")
    cursor.execute("CREATE INDEX idx_bookings_status ON bookings(status)")

    conn.commit()
    conn.close()

    # Get database singleton instance
    db = Database.get_instance()

    yield db

    # Cleanup: close connection and reset singleton
    db.close()
    Database._instance = None


@pytest.fixture(scope="function")
def auth():
    """
    Provide a clean Authentication instance for testing.
    Resets session state before each test.

    Returns:
        Authentication: Fresh authentication instance
    """
    from utils.auth import Authentication

    # Clear any existing session
    Authentication._current_user = None

    return Authentication()


@pytest.fixture(scope="function")
def validator():
    """
    Provide a ValidationHelper instance for testing.

    Returns:
        ValidationHelper: Validation helper instance
    """
    from utils.validator import ValidationHelper
    return ValidationHelper()


@pytest.fixture(scope="function")
def user_manager(test_database):
    """
    Provide a UserManager instance connected to test database.

    Args:
        test_database: Test database fixture

    Returns:
        UserManager: User manager instance for testing
    """
    from managers.user_manager import UserManager
    return UserManager()


@pytest.fixture
def sample_customer():
    """
    Provide sample customer data for testing.

    Returns:
        dict: Valid customer registration data
    """
    return {
        "username": "testcustomer",
        "password": "password123",
        "email": "customer@example.com"
    }


@pytest.fixture
def sample_admin():
    """
    Provide sample admin data for testing.

    Returns:
        dict: Valid admin registration data
    """
    return {
        "username": "testadmin",
        "password": "adminpass123",
        "email": "admin@example.com"
    }


@pytest.fixture
def registered_customer(user_manager, sample_customer):
    """
    Create and return a registered customer in the test database.

    Args:
        user_manager: UserManager fixture
        sample_customer: Sample customer data

    Returns:
        Customer: Registered customer object
    """
    user, _ = user_manager.register_user(
        username=sample_customer["username"],
        password=sample_customer["password"],
        email=sample_customer["email"]
    )
    return user


@pytest.fixture
def registered_admin(test_database, auth):
    """
    Create and return a registered admin directly in database.
    Bypasses create_admin_user authorization for testing purposes.

    Args:
        test_database: Test database fixture
        auth: Authentication fixture

    Returns:
        Admin: Registered admin object
    """
    from models.admin import Admin

    # Hash password
    password_hash = auth.hash_password("adminpass123")

    # Create admin object
    admin = Admin(
        user_id="admin_test001",
        username="existingadmin",
        password_hash=password_hash,
        email="existingadmin@example.com"
    )

    # Save to database
    test_database.save_user(admin)

    return admin


@pytest.fixture(scope="function")
def car_manager(test_database):
    """
    Provide a CarManager instance connected to test database.

    Args:
        test_database: Test database fixture

    Returns:
        CarManager: Car manager instance for testing
    """
    from managers.car_manager import CarManager
    return CarManager()


@pytest.fixture
def sample_car():
    """
    Provide sample car data for testing.

    Returns:
        dict: Valid car details for adding a new car
    """
    return {
        "make": "Toyota",
        "model": "Camry",
        "year": 2022,
        "mileage": 15000.0,
        "min_rent_period": 1,
        "max_rent_period": 30,
        "daily_rate": 75.00
    }


@pytest.fixture
def sample_car_luxury():
    """
    Provide sample luxury car data for testing.

    Returns:
        dict: Valid luxury car details
    """
    return {
        "make": "BMW",
        "model": "X5",
        "year": 2023,
        "mileage": 5000.0,
        "min_rent_period": 3,
        "max_rent_period": 14,
        "daily_rate": 150.00
    }


@pytest.fixture
def registered_car(car_manager, sample_car):
    """
    Create and return a registered car in the test database.

    Args:
        car_manager: CarManager fixture
        sample_car: Sample car data

    Returns:
        Car: Registered car object
    """
    car, _ = car_manager.add_car(sample_car)
    return car


@pytest.fixture
def multiple_cars(car_manager, sample_car, sample_car_luxury):
    """
    Create multiple cars in the test database for list testing.

    Args:
        car_manager: CarManager fixture
        sample_car: Sample car data
        sample_car_luxury: Sample luxury car data

    Returns:
        list: List of registered Car objects
    """
    cars = []

    # Add first car
    car1, _ = car_manager.add_car(sample_car)
    cars.append(car1)

    # Add second car (different make/model)
    car2, _ = car_manager.add_car(sample_car_luxury)
    cars.append(car2)

    # Add third car with different details
    car3_data = {
        "make": "Honda",
        "model": "Civic",
        "year": 2021,
        "mileage": 25000.0,
        "min_rent_period": 1,
        "max_rent_period": 60,
        "daily_rate": 55.00
    }
    car3, _ = car_manager.add_car(car3_data)
    cars.append(car3)

    return cars


@pytest.fixture(scope="function")
def booking_manager(test_database):
    """
    Provide a BookingManager instance connected to test database.

    Args:
        test_database: Test database fixture

    Returns:
        BookingManager: Booking manager instance for testing
    """
    from managers.booking_manager import BookingManager
    return BookingManager()


@pytest.fixture
def sample_booking_dates():
    """
    Provide sample booking dates for testing.

    Returns:
        dict: Valid booking date range (5 days from today)
    """
    from datetime import date, timedelta
    start_date = date.today() + timedelta(days=1)
    end_date = start_date + timedelta(days=5)
    return {
        "start_date": start_date,
        "end_date": end_date
    }


@pytest.fixture
def created_booking(booking_manager, registered_customer, registered_car, sample_booking_dates):
    """
    Create and return a booking in the test database.

    Args:
        booking_manager: BookingManager fixture
        registered_customer: Customer fixture
        registered_car: Car fixture
        sample_booking_dates: Date range fixture

    Returns:
        Booking: Created booking object with Pending status
    """
    booking, _ = booking_manager.create_booking(
        customer=registered_customer,
        car=registered_car,
        start_date=sample_booking_dates["start_date"],
        end_date=sample_booking_dates["end_date"]
    )
    return booking
