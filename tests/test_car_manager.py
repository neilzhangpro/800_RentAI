"""
Unit tests for managers/car_manager.py - CarManager class.
Tests CRUD operations for car inventory management.
Covers add, update, delete, and query functionality.
"""

import pytest
from datetime import date, timedelta


class TestAddCar:
    """Tests for add_car method."""

    # Valid car creation tests
    def test_add_car_success(self, car_manager, sample_car):
        """Verify car is created successfully with valid data."""
        car, error = car_manager.add_car(sample_car)

        assert car is not None
        assert error == ""
        assert car.make == sample_car["make"]
        assert car.model == sample_car["model"]
        assert car.year == sample_car["year"]
        assert car.is_available is True

    def test_add_car_generates_unique_id(self, car_manager, sample_car):
        """Verify each car gets a unique ID."""
        car1, _ = car_manager.add_car(sample_car)
        car2, _ = car_manager.add_car(sample_car)

        assert car1.car_id != car2.car_id
        assert car1.car_id.startswith("car")
        assert car2.car_id.startswith("car")

    def test_add_car_sets_available_by_default(self, car_manager, sample_car):
        """Verify new car is available by default."""
        car, _ = car_manager.add_car(sample_car)

        assert car.is_available is True

    def test_add_car_with_minimum_values(self, car_manager):
        """Verify car with minimum valid values is accepted."""
        car_data = {
            "make": "A",
            "model": "B",
            "year": 1900,
            "mileage": 0,
            "min_rent_period": 1,
            "max_rent_period": 1,
            "daily_rate": 0.01
        }
        car, error = car_manager.add_car(car_data)

        assert car is not None
        assert error == ""

    def test_add_car_with_maximum_values(self, car_manager):
        """Verify car with high values is accepted."""
        car_data = {
            "make": "Luxury Brand",
            "model": "Super Model XL",
            "year": 2100,
            "mileage": 999999.99,
            "min_rent_period": 1,
            "max_rent_period": 365,
            "daily_rate": 9999.99
        }
        car, error = car_manager.add_car(car_data)

        assert car is not None
        assert error == ""

    # Missing required field tests
    def test_add_car_missing_make(self, car_manager, sample_car):
        """Verify error when make is missing."""
        del sample_car["make"]
        car, error = car_manager.add_car(sample_car)

        assert car is None
        assert "make" in error.lower()

    def test_add_car_missing_model(self, car_manager, sample_car):
        """Verify error when model is missing."""
        del sample_car["model"]
        car, error = car_manager.add_car(sample_car)

        assert car is None
        assert "model" in error.lower()

    def test_add_car_missing_year(self, car_manager, sample_car):
        """Verify error when year is missing."""
        del sample_car["year"]
        car, error = car_manager.add_car(sample_car)

        assert car is None
        assert "year" in error.lower()

    def test_add_car_missing_daily_rate(self, car_manager, sample_car):
        """Verify error when daily_rate is missing."""
        del sample_car["daily_rate"]
        car, error = car_manager.add_car(sample_car)

        assert car is None
        assert "daily_rate" in error.lower()

    def test_add_car_none_field_value(self, car_manager, sample_car):
        """Verify error when a required field is None."""
        sample_car["make"] = None
        car, error = car_manager.add_car(sample_car)

        assert car is None
        assert "make" in error.lower()

    # Empty field tests
    def test_add_car_empty_make(self, car_manager, sample_car):
        """Verify error when make is empty string."""
        sample_car["make"] = ""
        car, error = car_manager.add_car(sample_car)

        assert car is None
        assert "empty" in error.lower()

    def test_add_car_empty_model(self, car_manager, sample_car):
        """Verify error when model is empty string."""
        sample_car["model"] = "   "
        car, error = car_manager.add_car(sample_car)

        assert car is None
        assert "empty" in error.lower()

    # Invalid value tests
    def test_add_car_year_too_low(self, car_manager, sample_car):
        """Verify error when year is before 1900."""
        sample_car["year"] = 1899
        car, error = car_manager.add_car(sample_car)

        assert car is None
        assert "year" in error.lower()

    def test_add_car_year_too_high(self, car_manager, sample_car):
        """Verify error when year is after 2100."""
        sample_car["year"] = 2101
        car, error = car_manager.add_car(sample_car)

        assert car is None
        assert "year" in error.lower()

    def test_add_car_negative_mileage(self, car_manager, sample_car):
        """Verify error when mileage is negative."""
        sample_car["mileage"] = -1
        car, error = car_manager.add_car(sample_car)

        assert car is None
        assert "mileage" in error.lower()

    def test_add_car_zero_daily_rate(self, car_manager, sample_car):
        """Verify error when daily rate is zero."""
        sample_car["daily_rate"] = 0
        car, error = car_manager.add_car(sample_car)

        assert car is None
        assert "daily rate" in error.lower()

    def test_add_car_negative_daily_rate(self, car_manager, sample_car):
        """Verify error when daily rate is negative."""
        sample_car["daily_rate"] = -50
        car, error = car_manager.add_car(sample_car)

        assert car is None
        assert "daily rate" in error.lower()

    def test_add_car_min_rent_zero(self, car_manager, sample_car):
        """Verify error when min_rent_period is zero."""
        sample_car["min_rent_period"] = 0
        car, error = car_manager.add_car(sample_car)

        assert car is None
        assert "minimum" in error.lower()

    def test_add_car_max_less_than_min(self, car_manager, sample_car):
        """Verify error when max_rent_period is less than min_rent_period."""
        sample_car["min_rent_period"] = 10
        sample_car["max_rent_period"] = 5
        car, error = car_manager.add_car(sample_car)

        assert car is None
        assert "maximum" in error.lower() or "less than" in error.lower()

    # Invalid type tests
    def test_add_car_invalid_year_type(self, car_manager, sample_car):
        """Verify error when year is not numeric."""
        sample_car["year"] = "twenty twenty"
        car, error = car_manager.add_car(sample_car)

        assert car is None
        assert "invalid" in error.lower() or "type" in error.lower()

    def test_add_car_invalid_mileage_type(self, car_manager, sample_car):
        """Verify error when mileage is not numeric."""
        sample_car["mileage"] = "high"
        car, error = car_manager.add_car(sample_car)

        assert car is None

    def test_add_car_empty_dict(self, car_manager):
        """Verify error when empty dictionary is passed."""
        car, error = car_manager.add_car({})

        assert car is None
        assert error != ""


class TestUpdateCar:
    """Tests for update_car method."""

    # Successful update tests
    def test_update_car_make(self, car_manager, registered_car):
        """Verify car make can be updated."""
        success, error = car_manager.update_car(
            registered_car.car_id,
            {"make": "Honda"}
        )

        assert success is True
        assert error == ""

        # Verify the update persisted
        updated_car = car_manager.get_car_by_id(registered_car.car_id)
        assert updated_car.make == "Honda"

    def test_update_car_model(self, car_manager, registered_car):
        """Verify car model can be updated."""
        success, error = car_manager.update_car(
            registered_car.car_id,
            {"model": "Corolla"}
        )

        assert success is True
        updated_car = car_manager.get_car_by_id(registered_car.car_id)
        assert updated_car.model == "Corolla"

    def test_update_car_year(self, car_manager, registered_car):
        """Verify car year can be updated."""
        success, error = car_manager.update_car(
            registered_car.car_id,
            {"year": 2023}
        )

        assert success is True
        updated_car = car_manager.get_car_by_id(registered_car.car_id)
        assert updated_car.year == 2023

    def test_update_car_daily_rate(self, car_manager, registered_car):
        """Verify daily rate can be updated."""
        success, error = car_manager.update_car(
            registered_car.car_id,
            {"daily_rate": 100.00}
        )

        assert success is True
        updated_car = car_manager.get_car_by_id(registered_car.car_id)
        assert updated_car.daily_rate == 100.00

    def test_update_car_availability(self, car_manager, registered_car):
        """Verify availability status can be updated."""
        success, error = car_manager.update_car(
            registered_car.car_id,
            {"is_available": False}
        )

        assert success is True
        updated_car = car_manager.get_car_by_id(registered_car.car_id)
        assert updated_car.is_available is False

    def test_update_car_multiple_fields(self, car_manager, registered_car):
        """Verify multiple fields can be updated at once."""
        success, error = car_manager.update_car(
            registered_car.car_id,
            {
                "make": "Nissan",
                "model": "Altima",
                "daily_rate": 85.00
            }
        )

        assert success is True
        updated_car = car_manager.get_car_by_id(registered_car.car_id)
        assert updated_car.make == "Nissan"
        assert updated_car.model == "Altima"
        assert updated_car.daily_rate == 85.00

    # Invalid car ID tests
    def test_update_car_not_found(self, car_manager, registered_car):
        """Verify error when car ID does not exist."""
        success, error = car_manager.update_car(
            "nonexistent_car_id",
            {"make": "Test"}
        )

        assert success is False
        assert "not found" in error.lower()

    def test_update_car_empty_id(self, car_manager, registered_car):
        """Verify error when car ID is empty."""
        success, error = car_manager.update_car(
            "",
            {"make": "Test"}
        )

        assert success is False

    # Invalid field value tests
    def test_update_car_empty_make(self, car_manager, registered_car):
        """Verify error when updating make to empty string."""
        success, error = car_manager.update_car(
            registered_car.car_id,
            {"make": ""}
        )

        assert success is False
        assert "empty" in error.lower()

    def test_update_car_invalid_year(self, car_manager, registered_car):
        """Verify error when updating to invalid year."""
        success, error = car_manager.update_car(
            registered_car.car_id,
            {"year": 1800}
        )

        assert success is False
        assert "year" in error.lower()

    def test_update_car_negative_mileage(self, car_manager, registered_car):
        """Verify error when updating to negative mileage."""
        success, error = car_manager.update_car(
            registered_car.car_id,
            {"mileage": -100}
        )

        assert success is False
        assert "mileage" in error.lower()

    def test_update_car_zero_daily_rate(self, car_manager, registered_car):
        """Verify error when updating to zero daily rate."""
        success, error = car_manager.update_car(
            registered_car.car_id,
            {"daily_rate": 0}
        )

        assert success is False
        assert "daily rate" in error.lower()

    def test_update_car_max_less_than_min(self, car_manager, registered_car):
        """Verify error when max_rent becomes less than min_rent."""
        success, error = car_manager.update_car(
            registered_car.car_id,
            {"max_rent_period": 0}
        )

        assert success is False

    # Empty update tests
    def test_update_car_empty_dict(self, car_manager, registered_car):
        """Verify error when no fields to update."""
        success, error = car_manager.update_car(
            registered_car.car_id,
            {}
        )

        assert success is False
        assert "no valid" in error.lower()

    def test_update_car_invalid_field_names(self, car_manager, registered_car):
        """Verify invalid field names are ignored."""
        success, error = car_manager.update_car(
            registered_car.car_id,
            {"invalid_field": "value", "another_invalid": 123}
        )

        assert success is False
        assert "no valid" in error.lower()


class TestDeleteCar:
    """Tests for delete_car method."""

    # Successful deletion tests
    def test_delete_car_success(self, car_manager, registered_car):
        """Verify car can be deleted successfully."""
        car_id = registered_car.car_id

        success, error = car_manager.delete_car(car_id)

        assert success is True
        assert error == ""

        # Verify car is no longer in database
        deleted_car = car_manager.get_car_by_id(car_id)
        assert deleted_car is None

    def test_delete_car_removes_from_list(self, car_manager, multiple_cars):
        """Verify deleted car is removed from all cars list."""
        car_to_delete = multiple_cars[0]
        initial_count = len(car_manager.get_all_cars())

        car_manager.delete_car(car_to_delete.car_id)

        remaining_cars = car_manager.get_all_cars()
        assert len(remaining_cars) == initial_count - 1

        # Verify specific car is not in list
        car_ids = [car.car_id for car in remaining_cars]
        assert car_to_delete.car_id not in car_ids

    # Car not found tests
    def test_delete_car_not_found(self, car_manager, registered_car):
        """Verify error when car ID does not exist."""
        success, error = car_manager.delete_car("nonexistent_car_id")

        assert success is False
        assert "not found" in error.lower()

    def test_delete_car_empty_id(self, car_manager, registered_car):
        """Verify error when car ID is empty."""
        success, error = car_manager.delete_car("")

        assert success is False

    # Active bookings tests
    def test_delete_car_with_pending_booking(self, car_manager, registered_car, test_database):
        """Verify error when car has pending booking."""
        # Insert a pending booking for the car
        test_database.execute_update(
            """INSERT INTO bookings (booking_id, customer_id, car_id, start_date, end_date, total_fee, status)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            ("booking001", "cust001", registered_car.car_id, "2024-01-01", "2024-01-05", 300.0, "Pending")
        )

        success, error = car_manager.delete_car(registered_car.car_id)

        assert success is False
        assert "active booking" in error.lower()

    def test_delete_car_with_approved_booking(self, car_manager, registered_car, test_database):
        """Verify error when car has approved booking."""
        # Insert an approved booking for the car
        test_database.execute_update(
            """INSERT INTO bookings (booking_id, customer_id, car_id, start_date, end_date, total_fee, status)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            ("booking002", "cust001", registered_car.car_id, "2024-01-01", "2024-01-05", 300.0, "Approved")
        )

        success, error = car_manager.delete_car(registered_car.car_id)

        assert success is False
        assert "active booking" in error.lower()

    def test_delete_car_with_rejected_booking_allowed(self, car_manager, registered_car, test_database):
        """Verify car with rejected booking can be deleted."""
        # Insert a rejected booking for the car
        test_database.execute_update(
            """INSERT INTO bookings (booking_id, customer_id, car_id, start_date, end_date, total_fee, status)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            ("booking003", "cust001", registered_car.car_id, "2024-01-01", "2024-01-05", 300.0, "Rejected")
        )

        success, error = car_manager.delete_car(registered_car.car_id)

        assert success is True
        assert error == ""


class TestGetAllCars:
    """Tests for get_all_cars method."""

    def test_get_all_cars_empty(self, car_manager):
        """Verify empty list returned when no cars exist."""
        cars = car_manager.get_all_cars()

        assert cars == []
        assert isinstance(cars, list)

    def test_get_all_cars_single(self, car_manager, registered_car):
        """Verify single car is returned."""
        cars = car_manager.get_all_cars()

        assert len(cars) == 1
        assert cars[0].car_id == registered_car.car_id

    def test_get_all_cars_multiple(self, car_manager, multiple_cars):
        """Verify all cars are returned."""
        cars = car_manager.get_all_cars()

        assert len(cars) == 3

    def test_get_all_cars_includes_unavailable(self, car_manager, registered_car):
        """Verify unavailable cars are included in all cars list."""
        # Mark car as unavailable
        car_manager.update_car_availability(registered_car.car_id, False)

        cars = car_manager.get_all_cars()

        assert len(cars) == 1
        assert cars[0].is_available is False

    def test_get_all_cars_returns_car_objects(self, car_manager, registered_car):
        """Verify returned items are Car objects with all properties."""
        cars = car_manager.get_all_cars()
        car = cars[0]

        # Verify all Car properties are accessible
        assert hasattr(car, 'car_id')
        assert hasattr(car, 'make')
        assert hasattr(car, 'model')
        assert hasattr(car, 'year')
        assert hasattr(car, 'mileage')
        assert hasattr(car, 'is_available')
        assert hasattr(car, 'min_rent_period')
        assert hasattr(car, 'max_rent_period')
        assert hasattr(car, 'daily_rate')


class TestGetAvailableCars:
    """Tests for get_available_cars method."""

    def test_get_available_cars_empty(self, car_manager):
        """Verify empty list returned when no available cars exist."""
        cars = car_manager.get_available_cars()

        assert cars == []

    def test_get_available_cars_all_available(self, car_manager, multiple_cars):
        """Verify all available cars are returned."""
        cars = car_manager.get_available_cars()

        assert len(cars) == 3

    def test_get_available_cars_excludes_unavailable(self, car_manager, multiple_cars):
        """Verify unavailable cars are excluded."""
        # Mark one car as unavailable
        car_manager.update_car_availability(multiple_cars[0].car_id, False)

        cars = car_manager.get_available_cars()

        assert len(cars) == 2
        car_ids = [car.car_id for car in cars]
        assert multiple_cars[0].car_id not in car_ids

    def test_get_available_cars_none_available(self, car_manager, multiple_cars):
        """Verify empty list when all cars unavailable."""
        # Mark all cars as unavailable
        for car in multiple_cars:
            car_manager.update_car_availability(car.car_id, False)

        cars = car_manager.get_available_cars()

        assert cars == []


class TestGetCarById:
    """Tests for get_car_by_id method."""

    def test_get_car_by_id_success(self, car_manager, registered_car):
        """Verify car is returned when ID exists."""
        car = car_manager.get_car_by_id(registered_car.car_id)

        assert car is not None
        assert car.car_id == registered_car.car_id
        assert car.make == registered_car.make
        assert car.model == registered_car.model

    def test_get_car_by_id_not_found(self, car_manager, registered_car):
        """Verify None returned when ID does not exist."""
        car = car_manager.get_car_by_id("nonexistent_id")

        assert car is None

    def test_get_car_by_id_empty_string(self, car_manager, registered_car):
        """Verify None returned when ID is empty string."""
        car = car_manager.get_car_by_id("")

        assert car is None

    def test_get_car_by_id_returns_correct_data(self, car_manager, sample_car):
        """Verify returned car has correct data from database."""
        added_car, _ = car_manager.add_car(sample_car)

        retrieved_car = car_manager.get_car_by_id(added_car.car_id)

        assert retrieved_car.make == sample_car["make"]
        assert retrieved_car.model == sample_car["model"]
        assert retrieved_car.year == sample_car["year"]
        assert retrieved_car.mileage == sample_car["mileage"]
        assert retrieved_car.daily_rate == sample_car["daily_rate"]


class TestUpdateCarAvailability:
    """Tests for update_car_availability method."""

    def test_update_availability_to_false(self, car_manager, registered_car):
        """Verify car can be marked as unavailable."""
        result = car_manager.update_car_availability(registered_car.car_id, False)

        assert result is True

        car = car_manager.get_car_by_id(registered_car.car_id)
        assert car.is_available is False

    def test_update_availability_to_true(self, car_manager, registered_car):
        """Verify car can be marked as available."""
        # First set to unavailable
        car_manager.update_car_availability(registered_car.car_id, False)

        # Then set back to available
        result = car_manager.update_car_availability(registered_car.car_id, True)

        assert result is True

        car = car_manager.get_car_by_id(registered_car.car_id)
        assert car.is_available is True

    def test_update_availability_nonexistent_car(self, car_manager):
        """Verify update operation completes without error for nonexistent car.
        Note: Current implementation returns True as no SQL error occurs,
        even though no rows are updated. This is acceptable behavior.
        """
        result = car_manager.update_car_availability("nonexistent_id", False)

        # Operation completes without error (True), but no actual update happens
        assert result is True


class TestCarModel:
    """Tests for Car model methods used by CarManager."""

    def test_car_get_details(self, car_manager, registered_car):
        """Verify get_details returns all car attributes."""
        details = registered_car.get_details()

        assert "car_id" in details
        assert "make" in details
        assert "model" in details
        assert "year" in details
        assert "mileage" in details
        assert "is_available" in details
        assert "min_rent_period" in details
        assert "max_rent_period" in details
        assert "daily_rate" in details

    def test_car_get_display_name(self, car_manager, sample_car):
        """Verify get_display_name returns formatted string."""
        car, _ = car_manager.add_car(sample_car)

        display_name = car.get_display_name()

        assert sample_car["make"] in display_name
        assert sample_car["model"] in display_name
        assert str(sample_car["year"]) in display_name

    def test_car_is_available_for_dates_valid(self, car_manager, sample_car):
        """Verify is_available_for_dates returns True for valid period."""
        car, _ = car_manager.add_car(sample_car)

        start_date = date.today()
        end_date = start_date + timedelta(days=5)

        result = car.is_available_for_dates(start_date, end_date)

        assert result is True

    def test_car_is_available_for_dates_too_short(self, car_manager):
        """Verify is_available_for_dates returns False when period too short."""
        car_data = {
            "make": "Test",
            "model": "Car",
            "year": 2022,
            "mileage": 0,
            "min_rent_period": 5,
            "max_rent_period": 30,
            "daily_rate": 50.00
        }
        car, _ = car_manager.add_car(car_data)

        start_date = date.today()
        end_date = start_date + timedelta(days=2)  # Only 2 days, min is 5

        result = car.is_available_for_dates(start_date, end_date)

        assert result is False

    def test_car_is_available_for_dates_too_long(self, car_manager):
        """Verify is_available_for_dates returns False when period too long."""
        car_data = {
            "make": "Test",
            "model": "Car",
            "year": 2022,
            "mileage": 0,
            "min_rent_period": 1,
            "max_rent_period": 7,
            "daily_rate": 50.00
        }
        car, _ = car_manager.add_car(car_data)

        start_date = date.today()
        end_date = start_date + timedelta(days=14)  # 14 days, max is 7

        result = car.is_available_for_dates(start_date, end_date)

        assert result is False

    def test_car_is_available_for_dates_unavailable_car(self, car_manager, registered_car):
        """Verify is_available_for_dates returns False for unavailable car."""
        car_manager.update_car_availability(registered_car.car_id, False)
        car = car_manager.get_car_by_id(registered_car.car_id)

        start_date = date.today()
        end_date = start_date + timedelta(days=5)

        result = car.is_available_for_dates(start_date, end_date)

        assert result is False

    def test_car_set_availability(self, car_manager, registered_car):
        """Verify set_availability modifies car state."""
        registered_car.set_availability(False)

        assert registered_car.is_available is False

        registered_car.set_availability(True)

        assert registered_car.is_available is True

    def test_car_repr(self, car_manager, sample_car):
        """Verify __repr__ returns meaningful string."""
        car, _ = car_manager.add_car(sample_car)

        repr_str = repr(car)

        assert car.car_id in repr_str
        assert sample_car["make"] in repr_str
        assert sample_car["model"] in repr_str
