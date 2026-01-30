"""
Car Manager class for Car Rental System.
Handles car inventory management operations (CRUD).
"""

import uuid
from typing import List, Optional, Dict, Any, Tuple, TYPE_CHECKING

if TYPE_CHECKING:
    from models.car import Car

from models.car import Car
from utils.database import Database
from utils.validator import ValidationHelper


class CarManager:
    """
    Manages car-related operations including add, update, delete, and query.
    """

    def __init__(self):
        """Initialize CarManager with database connection."""
        self._db = Database.get_instance()
        self._validator = ValidationHelper()

    def add_car(self, car_details: Dict[str, Any]) -> Tuple[Optional[Car], str]:
        """
        Add a new car to the inventory.

        Args:
            car_details: Dictionary containing car information:
                - make: Car manufacturer (required)
                - model: Car model (required)
                - year: Manufacturing year (required)
                - mileage: Current mileage (required)
                - min_rent_period: Minimum rental period in days (required)
                - max_rent_period: Maximum rental period in days (required)
                - daily_rate: Daily rental rate (required)

        Returns:
            Tuple of (Car object, error_message):
            - (Car, "") if successful
            - (None, error_message) if failed
        """
        # Step 1: Validate required fields are present
        required_fields = ['make', 'model', 'year', 'mileage',
                          'min_rent_period', 'max_rent_period', 'daily_rate']
        for field in required_fields:
            if field not in car_details or car_details[field] is None:
                return None, f"Missing required field: {field}"

        # Step 2: Validate data types and values
        try:
            make = str(car_details['make']).strip()
            model = str(car_details['model']).strip()
            year = int(car_details['year'])
            mileage = float(car_details['mileage'])
            min_rent_period = int(car_details['min_rent_period'])
            max_rent_period = int(car_details['max_rent_period'])
            daily_rate = float(car_details['daily_rate'])
        except (ValueError, TypeError) as e:
            return None, f"Invalid data type: {str(e)}"

        # Step 3: Validate business rules
        if not make:
            return None, "Car make cannot be empty."
        if not model:
            return None, "Car model cannot be empty."
        if year < 1900 or year > 2100:
            return None, "Invalid year. Must be between 1900 and 2100."
        if mileage < 0:
            return None, "Mileage cannot be negative."
        if min_rent_period < 1:
            return None, "Minimum rent period must be at least 1 day."
        if max_rent_period < min_rent_period:
            return None, "Maximum rent period cannot be less than minimum."
        if daily_rate <= 0:
            return None, "Daily rate must be greater than 0."

        # Step 4: Generate unique car_id
        car_id = f"car{str(uuid.uuid4())[:8]}"

        # Step 5: Create Car object (default to available)
        car = Car(
            car_id=car_id,
            make=make,
            model=model,
            year=year,
            mileage=mileage,
            is_available=True,
            min_rent_period=min_rent_period,
            max_rent_period=max_rent_period,
            daily_rate=daily_rate
        )

        # Step 6: Save to database
        if self._db.save_car(car):
            return car, ""

        return None, "Failed to save car to database."

    def update_car(self, car_id: str, car_details: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Update an existing car's information.

        Args:
            car_id: ID of the car to update
            car_details: Dictionary containing fields to update

        Returns:
            Tuple of (success, error_message):
            - (True, "") if successful
            - (False, error_message) if failed
        """
        # Step 1: Check if car exists
        existing_car = self._db.get_car(car_id)
        if not existing_car:
            return False, "Car not found."

        # Step 2: Validate and filter provided fields
        valid_fields = ['make', 'model', 'year', 'mileage', 'is_available',
                        'min_rent_period', 'max_rent_period', 'daily_rate']
        update_data = {}

        for field, value in car_details.items():
            if field not in valid_fields:
                continue

            # Validate each field
            try:
                if field == 'make':
                    value = str(value).strip()
                    if not value:
                        return False, "Car make cannot be empty."
                elif field == 'model':
                    value = str(value).strip()
                    if not value:
                        return False, "Car model cannot be empty."
                elif field == 'year':
                    value = int(value)
                    if value < 1900 or value > 2100:
                        return False, "Invalid year. Must be between 1900 and 2100."
                elif field == 'mileage':
                    value = float(value)
                    if value < 0:
                        return False, "Mileage cannot be negative."
                elif field == 'min_rent_period':
                    value = int(value)
                    if value < 1:
                        return False, "Minimum rent period must be at least 1 day."
                elif field == 'max_rent_period':
                    value = int(value)
                    # Will validate against min_rent_period later
                elif field == 'daily_rate':
                    value = float(value)
                    if value <= 0:
                        return False, "Daily rate must be greater than 0."
                elif field == 'is_available':
                    value = bool(value)

                update_data[field] = value
            except (ValueError, TypeError):
                return False, f"Invalid value for field: {field}"

        # Step 3: Validate min/max rent period relationship
        min_period = update_data.get('min_rent_period', existing_car['min_rent_period'])
        max_period = update_data.get('max_rent_period', existing_car['max_rent_period'])
        if max_period < min_period:
            return False, "Maximum rent period cannot be less than minimum."

        # Step 4: Update in database
        if not update_data:
            return False, "No valid fields to update."

        if self._db.update_car(car_id, update_data):
            return True, ""

        return False, "Failed to update car in database."

    def delete_car(self, car_id: str) -> Tuple[bool, str]:
        """
        Delete a car from the inventory.
        Only deletes if car has no active bookings.

        Args:
            car_id: ID of the car to delete

        Returns:
            Tuple of (success, error_message):
            - (True, "") if successful
            - (False, error_message) if failed
        """
        # Step 1: Check if car exists
        existing_car = self._db.get_car(car_id)
        if not existing_car:
            return False, "Car not found."

        # Step 2: Check for active bookings
        if self._db.has_active_bookings(car_id):
            return False, "Cannot delete car with active bookings."

        # Step 3: Delete from database
        if self._db.delete_car(car_id):
            return True, ""

        return False, "Failed to delete car from database."

    def get_all_cars(self) -> List[Car]:
        """
        Get all cars in the inventory.

        Returns:
            List of Car objects
        """
        # Query database for all cars
        car_records = self._db.get_all_cars()

        # Convert database records to Car objects
        cars = []
        for record in car_records:
            car = self._create_car_object(record)
            if car:
                cars.append(car)

        return cars

    def get_available_cars(self) -> List[Car]:
        """
        Get all available cars (not currently rented).

        Returns:
            List of available Car objects
        """
        # Query database for available cars only
        car_records = self._db.get_available_cars()

        # Convert database records to Car objects
        cars = []
        for record in car_records:
            car = self._create_car_object(record)
            if car:
                cars.append(car)

        return cars

    def get_car_by_id(self, car_id: str) -> Optional[Car]:
        """
        Get a car by its ID.

        Args:
            car_id: Car ID to search for

        Returns:
            Car object if found, None otherwise
        """
        # Query database for specific car
        car_record = self._db.get_car(car_id)

        if car_record:
            return self._create_car_object(car_record)

        return None

    def update_car_availability(self, car_id: str, is_available: bool) -> bool:
        """
        Update car availability status.

        Args:
            car_id: ID of the car to update
            is_available: New availability status

        Returns:
            True if update successful, False otherwise
        """
        # Update only the is_available field
        return self._db.update_car(car_id, {'is_available': is_available})

    def _create_car_object(self, car_data: Dict[str, Any]) -> Optional[Car]:
        """
        Create Car object from database record.

        Args:
            car_data: Dictionary containing car data from database

        Returns:
            Car object if successful, None otherwise
        """
        if not car_data:
            return None

        try:
            # Extract fields with safe defaults
            return Car(
                car_id=car_data.get('car_id', ''),
                make=car_data.get('make', ''),
                model=car_data.get('model', ''),
                year=int(car_data.get('year', 0)),
                mileage=float(car_data.get('mileage', 0)),
                is_available=bool(car_data.get('is_available', True)),
                min_rent_period=int(car_data.get('min_rent_period', 1)),
                max_rent_period=int(car_data.get('max_rent_period', 30)),
                daily_rate=float(car_data.get('daily_rate', 0))
            )
        except (ValueError, TypeError):
            return None
