"""
Car model class for Car Rental System.
Represents a vehicle in the rental inventory.
"""

from datetime import date
from typing import Dict, Optional


class Car:
    """
    Car entity class representing a vehicle in the rental system.
    Demonstrates encapsulation with private attributes.
    """
    
    def __init__(self, car_id: str, make: str, model: str, year: int, 
                 mileage: float, is_available: bool, min_rent_period: int, 
                 max_rent_period: int, daily_rate: float):
        """
        Initialize a Car object.
        
        Args:
            car_id: Unique identifier for the car
            make: Car manufacturer (e.g., Toyota, Honda)
            model: Car model name
            year: Manufacturing year
            mileage: Current mileage
            is_available: Availability status (True if available, False if rented)
            min_rent_period: Minimum rental period in days
            max_rent_period: Maximum rental period in days
            daily_rate: Daily rental rate in dollars
        """
        self._car_id = car_id
        self._make = make
        self._model = model
        self._year = year
        self._mileage = mileage
        self._is_available = is_available
        self._min_rent_period = min_rent_period
        self._max_rent_period = max_rent_period
        self._daily_rate = daily_rate
    
    @property
    def car_id(self) -> str:
        """Get car ID."""
        return self._car_id
    
    @property
    def make(self) -> str:
        """Get car make."""
        return self._make
    
    @property
    def model(self) -> str:
        """Get car model."""
        return self._model
    
    @property
    def year(self) -> int:
        """Get manufacturing year."""
        return self._year
    
    @property
    def mileage(self) -> float:
        """Get current mileage."""
        return self._mileage
    
    @property
    def is_available(self) -> bool:
        """Get availability status."""
        return self._is_available
    
    @property
    def min_rent_period(self) -> int:
        """Get minimum rent period in days."""
        return self._min_rent_period
    
    @property
    def max_rent_period(self) -> int:
        """Get maximum rent period in days."""
        return self._max_rent_period
    
    @property
    def daily_rate(self) -> float:
        """Get daily rental rate."""
        return self._daily_rate
    
    def get_details(self) -> Dict:
        """
        Get all car details as a dictionary.

        Returns:
            Dictionary containing all car attributes
        """
        # Return all car attributes as a dictionary for easy serialization
        return {
            "car_id": self._car_id,
            "make": self._make,
            "model": self._model,
            "year": self._year,
            "mileage": self._mileage,
            "is_available": self._is_available,
            "min_rent_period": self._min_rent_period,
            "max_rent_period": self._max_rent_period,
            "daily_rate": self._daily_rate
        }

    def is_available_for_dates(self, start_date: date, end_date: date) -> bool:
        """
        Check if car is available for the specified date range.

        Args:
            start_date: Rental start date
            end_date: Rental end date

        Returns:
            True if car is available for the dates, False otherwise
        """
        # First check if car is marked as available
        if not self._is_available:
            return False

        # Calculate rental duration in days
        rental_days = (end_date - start_date).days

        # Check if rental period is within allowed range
        if rental_days < self._min_rent_period:
            return False
        if rental_days > self._max_rent_period:
            return False

        return True

    def set_availability(self, status: bool) -> None:
        """
        Set car availability status.

        Args:
            status: True if available, False if rented
        """
        self._is_available = status

    def get_display_name(self) -> str:
        """
        Get a formatted display name for the car.

        Returns:
            Formatted string like "Toyota Camry (2022)"
        """
        return f"{self._make} {self._model} ({self._year})"

    def __repr__(self) -> str:
        """
        Return string representation of Car object.

        Returns:
            String representation for debugging
        """
        return f"Car(id={self._car_id}, {self._make} {self._model}, ${self._daily_rate}/day)"
