"""
Booking Manager class for Car Rental System.
Handles rental booking operations including creation, approval, and rejection.
"""

import uuid
from typing import List, Optional, Dict, Any, Tuple
from datetime import date

from models.booking import Booking
from models.customer import Customer
from models.car import Car
from managers.car_manager import CarManager
from utils.database import Database
from utils.validator import ValidationHelper
from config import STATUS_PENDING, STATUS_APPROVED, STATUS_REJECTED, STATUS_CANCELLED, GST_RATE


class BookingManager:
    """
    Manages booking-related operations including create, approve, and reject.
    Validates business rules and coordinates between customers, cars, and bookings.
    """

    def __init__(self):
        """Initialize BookingManager with database connection and car manager."""
        self._db = Database.get_instance()
        self._validator = ValidationHelper()
        self._car_manager = CarManager()

    def create_booking(self, customer: Customer, car: Car, start_date: date,
                       end_date: date) -> Tuple[Optional[Booking], str]:
        """
        Create a new rental booking.
        Validates dates, car availability, and rental period constraints.

        Args:
            customer: Customer object making the booking
            car: Car object to be rented
            start_date: Rental start date
            end_date: Rental end date

        Returns:
            Tuple of (Booking object, error_message):
            - (Booking, "") if successful
            - (None, error_message) if failed
        """
        # Step 1: Validate date range - end date must be after start date
        if end_date <= start_date:
            return None, "End date must be after start date."

        # Step 2: Validate start date is not in the past
        if start_date < date.today():
            return None, "Start date cannot be in the past."

        # Step 3: Calculate rental duration in days
        rental_days = (end_date - start_date).days

        # Step 4: Check car's minimum rental period
        if rental_days < car.min_rent_period:
            return None, f"Rental period must be at least {car.min_rent_period} day(s) for this car."

        # Step 5: Check car's maximum rental period
        if rental_days > car.max_rent_period:
            return None, f"Rental period cannot exceed {car.max_rent_period} days for this car."

        # Step 6: Check if car is available (basic availability flag)
        if not car.is_available:
            return None, "This car is not available for booking."

        # Step 7: Check for conflicting bookings in the requested date range
        conflicting_bookings = self._db.has_conflicting_bookings(
            car.car_id,
            start_date.isoformat(),
            end_date.isoformat()
        )
        if conflicting_bookings:
            # Format conflict information for user
            conflicts = []
            for conflict in conflicting_bookings:
                conflicts.append(f"{conflict['start_date']} to {conflict['end_date']} ({conflict['status']})")
            conflict_info = ", ".join(conflicts)
            return None, f"This car already has bookings during the requested period: {conflict_info}"

        # Step 8: Calculate total fee including GST
        fee_breakdown = self.calculate_fee_breakdown(car.daily_rate, start_date, end_date)
        total_fee = fee_breakdown["total"]

        # Step 9: Generate unique booking ID
        booking_id = f"book{str(uuid.uuid4())[:8]}"

        # Step 10: Create Booking object with Pending status
        booking = Booking(
            booking_id=booking_id,
            customer=customer,
            car=car,
            start_date=start_date,
            end_date=end_date,
            total_fee=total_fee,
            status=STATUS_PENDING
        )

        # Step 11: Save to database
        if self._db.save_booking(booking):
            return booking, ""

        return None, "Failed to save booking to database."

    def approve_booking(self, booking_id: str, admin_user_id: str) -> Tuple[bool, str]:
        """
        Approve a pending booking request.
        Checks for conflicts with other approved bookings before approval.
        Note: Car availability is NOT changed - one car can have multiple bookings
        for different time periods.

        Args:
            booking_id: ID of the booking to approve
            admin_user_id: ID of admin user approving the booking

        Returns:
            Tuple of (success, error_message):
            - (True, "") if successful
            - (False, error_message) if failed
        """
        # Step 1: Get booking from database
        booking_record = self._db.get_booking(booking_id)
        if not booking_record:
            return False, "Booking not found."

        # Step 2: Check if booking status is Pending
        if booking_record['status'] != STATUS_PENDING:
            return False, "Only pending bookings can be approved."

        # Step 3: Check for conflicting approved bookings
        # This prevents approving a booking that overlaps with an already approved one
        conflicting_bookings = self._db.has_conflicting_bookings(
            booking_record['car_id'],
            booking_record['start_date'],
            booking_record['end_date'],
            exclude_booking_id=booking_id  # Exclude the current booking from conflict check
        )
        # Only check conflicts with already approved bookings
        approved_conflicts = [b for b in conflicting_bookings if b['status'] == STATUS_APPROVED]
        if approved_conflicts:
            conflicts = []
            for conflict in approved_conflicts:
                conflicts.append(f"{conflict['start_date']} to {conflict['end_date']}")
            conflict_info = ", ".join(conflicts)
            return False, f"Cannot approve: This car has approved bookings that conflict with this period: {conflict_info}"

        # Step 4: Update booking status to Approved in database
        if not self._db.update_booking_status(booking_id, STATUS_APPROVED, admin_user_id):
            return False, "Failed to update booking status."

        # Note: We do NOT mark car as unavailable here
        # One car can have multiple bookings for different time periods

        return True, ""

    def reject_booking(self, booking_id: str, admin_user_id: str) -> Tuple[bool, str]:
        """
        Reject a pending booking request.
        Updates booking status, car remains available.

        Args:
            booking_id: ID of the booking to reject
            admin_user_id: ID of admin user rejecting the booking

        Returns:
            Tuple of (success, error_message):
            - (True, "") if successful
            - (False, error_message) if failed
        """
        # Step 1: Get booking from database
        booking_record = self._db.get_booking(booking_id)
        if not booking_record:
            return False, "Booking not found."

        # Step 2: Check if booking status is Pending
        if booking_record['status'] != STATUS_PENDING:
            return False, "Only pending bookings can be rejected."

        # Step 3: Update booking status to Rejected in database
        if not self._db.update_booking_status(booking_id, STATUS_REJECTED, admin_user_id):
            return False, "Failed to update booking status."

        return True, ""

    def cancel_booking(self, booking_id: str, user_id: str, is_admin: bool = False) -> Tuple[bool, str]:
        """
        Cancel a pending booking.
        Customers can only cancel their own bookings.
        Admins can cancel any pending booking.
        Only pending bookings can be cancelled.

        Args:
            booking_id: ID of the booking to cancel
            user_id: ID of the user requesting cancellation
            is_admin: Whether the user is an admin

        Returns:
            Tuple of (success, error_message):
            - (True, "") if successful
            - (False, error_message) if failed
        """
        # Step 1: Get booking from database
        booking_record = self._db.get_booking(booking_id)
        if not booking_record:
            return False, "Booking not found."

        # Step 2: Check ownership (customers can only cancel their own bookings)
        if not is_admin and booking_record['customer_id'] != user_id:
            return False, "You can only cancel your own bookings."

        # Step 3: Check if booking status is Pending
        if booking_record['status'] != STATUS_PENDING:
            return False, f"Only pending bookings can be cancelled. Current status: {booking_record['status']}"

        # Step 4: Update booking status to Cancelled in database
        if not self._db.cancel_booking(booking_id):
            return False, "Failed to cancel booking."

        return True, ""

    def get_bookings_by_customer(self, customer_id: str) -> List[Booking]:
        """
        Get all bookings made by a specific customer.
        Returns bookings ordered by creation date (newest first).

        Args:
            customer_id: Customer ID to search for

        Returns:
            List of Booking objects
        """
        # Query database for bookings with customer_id filter
        booking_records = self._db.get_bookings({'customer_id': customer_id})

        # Convert database records to Booking objects
        bookings = []
        for record in booking_records:
            booking = self._create_booking_object(record)
            if booking:
                bookings.append(booking)

        return bookings

    def get_all_bookings(self) -> List[Booking]:
        """
        Get all bookings in the system.
        Returns bookings ordered by creation date (newest first).

        Returns:
            List of all Booking objects
        """
        # Query database for all bookings
        booking_records = self._db.get_all_bookings()

        # Convert database records to Booking objects
        bookings = []
        for record in booking_records:
            booking = self._create_booking_object(record)
            if booking:
                bookings.append(booking)

        return bookings

    def get_pending_bookings(self) -> List[Booking]:
        """
        Get all pending bookings awaiting approval.
        Returns only bookings with status "Pending".

        Returns:
            List of pending Booking objects
        """
        # Query database for bookings with Pending status
        booking_records = self._db.get_bookings({'status': STATUS_PENDING})

        # Convert database records to Booking objects
        bookings = []
        for record in booking_records:
            booking = self._create_booking_object(record)
            if booking:
                bookings.append(booking)

        return bookings

    def get_booking_by_id(self, booking_id: str) -> Optional[Booking]:
        """
        Get a booking by its ID.
        Retrieves full booking details including customer and car objects.

        Args:
            booking_id: Booking ID to search for

        Returns:
            Booking object if found, None otherwise
        """
        # Handle empty or None booking_id
        if not booking_id:
            return None

        # Query database for specific booking
        booking_record = self._db.get_booking(booking_id)

        if booking_record:
            return self._create_booking_object(booking_record)

        return None

    def get_car_booked_periods(self, car_id: str) -> List[Dict[str, Any]]:
        """
        Get all booked periods for a specific car.
        Useful for displaying booking availability to users.

        Args:
            car_id: ID of the car to get booking periods for

        Returns:
            List of booking period dictionaries containing:
            - start_date: Booking start date
            - end_date: Booking end date
            - status: Booking status (Pending/Approved)
        """
        return self._db.get_car_booking_periods(car_id)

    def calculate_rental_fee(self, daily_rate: float, start_date: date,
                             end_date: date) -> float:
        """
        Calculate total rental fee based on daily rate and duration.
        Fee = daily_rate * number_of_days

        Args:
            daily_rate: Daily rental rate in dollars
            start_date: Rental start date
            end_date: Rental end date

        Returns:
            Calculated total fee
        """
        # Calculate number of rental days
        rental_days = (end_date - start_date).days

        # Calculate total fee
        return daily_rate * rental_days

    def calculate_fee_breakdown(self, daily_rate: float, start_date: date,
                                 end_date: date) -> Dict[str, Any]:
        """
        Calculate detailed fee breakdown including GST.
        Returns subtotal, GST amount, and total.

        Args:
            daily_rate: Daily rental rate in dollars
            start_date: Rental start date
            end_date: Rental end date

        Returns:
            Dictionary containing:
            - daily_rate: Daily rental rate
            - rental_days: Number of rental days
            - subtotal: Base fee (daily_rate * days)
            - gst_rate: GST rate (e.g., 0.15 for 15%)
            - gst: GST amount (subtotal * gst_rate)
            - total: Total fee including GST (subtotal + gst)
        """
        # Calculate number of rental days
        rental_days = (end_date - start_date).days

        # Calculate subtotal (base fee before GST)
        subtotal = daily_rate * rental_days

        # Calculate GST amount
        gst = round(subtotal * GST_RATE, 2)

        # Calculate total including GST
        total = round(subtotal + gst, 2)

        return {
            "daily_rate": daily_rate,
            "rental_days": rental_days,
            "subtotal": subtotal,
            "gst_rate": GST_RATE,
            "gst": gst,
            "total": total
        }

    def _create_booking_object(self, booking_data: Dict[str, Any]) -> Optional[Booking]:
        """
        Create Booking object from database record.
        Retrieves associated customer and car objects.

        Args:
            booking_data: Dictionary containing booking data from database

        Returns:
            Booking object if successful, None otherwise
        """
        if not booking_data:
            return None

        try:
            # Get customer object
            customer_id = booking_data.get('customer_id')
            customer_record = self._db.get_user(customer_id)

            if not customer_record:
                return None

            # Create Customer object
            customer = Customer(
                user_id=customer_record.get('user_id'),
                username=customer_record.get('username'),
                password_hash=customer_record.get('password_hash'),
                email=customer_record.get('email')
            )

            # Get car object
            car_id = booking_data.get('car_id')
            car = self._car_manager.get_car_by_id(car_id)

            if not car:
                return None

            # Parse dates from string if needed
            start_date = booking_data.get('start_date')
            end_date = booking_data.get('end_date')

            if isinstance(start_date, str):
                start_date = date.fromisoformat(start_date)
            if isinstance(end_date, str):
                end_date = date.fromisoformat(end_date)

            # Create Booking object
            return Booking(
                booking_id=booking_data.get('booking_id', ''),
                customer=customer,
                car=car,
                start_date=start_date,
                end_date=end_date,
                total_fee=float(booking_data.get('total_fee', 0)),
                status=booking_data.get('status', STATUS_PENDING)
            )
        except (ValueError, TypeError):
            return None
