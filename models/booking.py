"""
Booking model class for Car Rental System.
Represents a rental booking/transaction.
"""

from datetime import date
from typing import Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from .user import Customer
    from .car import Car


class Booking:
    """
    Booking entity class representing a rental transaction.
    Links Customer and Car entities.
    """
    
    def __init__(self, booking_id: str, customer: 'Customer', car: 'Car', 
                 start_date: date, end_date: date, total_fee: float, 
                 status: str = "Pending"):
        """
        Initialize a Booking object.
        
        Args:
            booking_id: Unique identifier for the booking
            customer: Customer object who made the booking
            car: Car object being rented
            start_date: Rental start date
            end_date: Rental end date
            total_fee: Total rental fee
            status: Booking status (Pending, Approved, Rejected, Cancelled)
        """
        self._booking_id = booking_id
        self._customer = customer
        self._car = car
        self._start_date = start_date
        self._end_date = end_date
        self._total_fee = total_fee
        self._status = status
    
    @property
    def booking_id(self) -> str:
        """Get booking ID."""
        return self._booking_id
    
    @property
    def customer(self) -> 'Customer':
        """Get customer who made the booking."""
        return self._customer
    
    @property
    def car(self) -> 'Car':
        """Get car being rented."""
        return self._car
    
    @property
    def start_date(self) -> date:
        """Get rental start date."""
        return self._start_date
    
    @property
    def end_date(self) -> date:
        """Get rental end date."""
        return self._end_date
    
    @property
    def total_fee(self) -> float:
        """Get total rental fee."""
        return self._total_fee
    
    @property
    def status(self) -> str:
        """Get booking status."""
        return self._status
    
    def calculate_fee(self, daily_rate: float, start_date: date, end_date: date) -> float:
        """
        Calculate total rental fee based on daily rate and duration.
        Multiplies daily rate by the number of rental days.

        Args:
            daily_rate: Daily rental rate in dollars
            start_date: Rental start date
            end_date: Rental end date

        Returns:
            Calculated total fee (daily_rate * number_of_days)
        """
        # Calculate number of days between start and end date
        rental_days = (end_date - start_date).days

        # Calculate total fee
        total_fee = daily_rate * rental_days

        return total_fee

    def get_status(self) -> str:
        """
        Get current booking status.

        Returns:
            Booking status string (Pending, Approved, Rejected, or Cancelled)
        """
        return self._status

    def set_status(self, status: str) -> None:
        """
        Update booking status.
        Validates status value before setting.

        Args:
            status: New status (Pending, Approved, Rejected, Cancelled)
        """
        # Valid status values
        valid_statuses = ["Pending", "Approved", "Rejected", "Cancelled"]

        if status in valid_statuses:
            self._status = status

    def approve(self) -> None:
        """
        Approve the booking.
        Sets status to "Approved".
        """
        self._status = "Approved"

    def reject(self) -> None:
        """
        Reject the booking.
        Sets status to "Rejected".
        """
        self._status = "Rejected"

    def cancel(self) -> None:
        """
        Cancel the booking.
        Sets status to "Cancelled".
        """
        self._status = "Cancelled"

    def get_details(self) -> dict:
        """
        Get all booking details as a dictionary.

        Returns:
            Dictionary containing all booking attributes
        """
        return {
            "booking_id": self._booking_id,
            "customer_id": self._customer.user_id if self._customer else None,
            "car_id": self._car.car_id if self._car else None,
            "start_date": self._start_date,
            "end_date": self._end_date,
            "total_fee": self._total_fee,
            "status": self._status
        }

    def __repr__(self) -> str:
        """
        Return string representation of Booking object.

        Returns:
            String representation for debugging
        """
        return f"Booking(id={self._booking_id}, status={self._status}, fee=${self._total_fee:.2f})"
