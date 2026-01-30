"""
Unit tests for managers/booking_manager.py - BookingManager class.
Tests booking creation, approval, rejection, and query functionality.
Follows Test-Driven Development (TDD) approach.
"""

import pytest
from datetime import date, timedelta

from config import STATUS_PENDING, STATUS_APPROVED, STATUS_REJECTED, STATUS_CANCELLED, GST_RATE


class TestCalculateRentalFee:
    """Tests for calculate_rental_fee method."""

    def test_calculate_fee_single_day(self, booking_manager):
        """Verify fee calculation for single day rental."""
        start_date = date.today()
        end_date = start_date + timedelta(days=1)
        daily_rate = 50.0

        fee = booking_manager.calculate_rental_fee(daily_rate, start_date, end_date)

        assert fee == 50.0

    def test_calculate_fee_multiple_days(self, booking_manager):
        """Verify fee calculation for 5 day rental."""
        start_date = date.today()
        end_date = start_date + timedelta(days=5)
        daily_rate = 75.0

        fee = booking_manager.calculate_rental_fee(daily_rate, start_date, end_date)

        assert fee == 375.0  # 5 days * $75

    def test_calculate_fee_week_rental(self, booking_manager):
        """Verify fee calculation for 7 day rental."""
        start_date = date.today()
        end_date = start_date + timedelta(days=7)
        daily_rate = 100.0

        fee = booking_manager.calculate_rental_fee(daily_rate, start_date, end_date)

        assert fee == 700.0

    def test_calculate_fee_decimal_rate(self, booking_manager):
        """Verify fee calculation with decimal daily rate."""
        start_date = date.today()
        end_date = start_date + timedelta(days=3)
        daily_rate = 49.99

        fee = booking_manager.calculate_rental_fee(daily_rate, start_date, end_date)

        assert abs(fee - 149.97) < 0.01  # 3 * 49.99


class TestCalculateFeeBreakdown:
    """Tests for calculate_fee_breakdown method with GST."""

    def test_fee_breakdown_returns_dict(self, booking_manager):
        """Verify fee breakdown returns dictionary with required keys."""
        start_date = date.today()
        end_date = start_date + timedelta(days=3)
        daily_rate = 100.0

        breakdown = booking_manager.calculate_fee_breakdown(daily_rate, start_date, end_date)

        assert isinstance(breakdown, dict)
        assert "subtotal" in breakdown
        assert "gst" in breakdown
        assert "total" in breakdown
        assert "rental_days" in breakdown
        assert "daily_rate" in breakdown

    def test_fee_breakdown_subtotal_calculation(self, booking_manager):
        """Verify subtotal is calculated correctly (daily_rate * days)."""
        start_date = date.today()
        end_date = start_date + timedelta(days=5)
        daily_rate = 80.0

        breakdown = booking_manager.calculate_fee_breakdown(daily_rate, start_date, end_date)

        assert breakdown["subtotal"] == 400.0  # 5 * 80

    def test_fee_breakdown_gst_calculation(self, booking_manager):
        """Verify GST is calculated at 15% of subtotal."""
        start_date = date.today()
        end_date = start_date + timedelta(days=4)
        daily_rate = 100.0

        breakdown = booking_manager.calculate_fee_breakdown(daily_rate, start_date, end_date)

        expected_subtotal = 400.0  # 4 * 100
        expected_gst = expected_subtotal * GST_RATE  # 400 * 0.15 = 60

        assert breakdown["gst"] == expected_gst

    def test_fee_breakdown_total_includes_gst(self, booking_manager):
        """Verify total equals subtotal plus GST."""
        start_date = date.today()
        end_date = start_date + timedelta(days=3)
        daily_rate = 200.0

        breakdown = booking_manager.calculate_fee_breakdown(daily_rate, start_date, end_date)

        expected_subtotal = 600.0  # 3 * 200
        expected_gst = 90.0  # 600 * 0.15
        expected_total = 690.0  # 600 + 90

        assert breakdown["total"] == expected_total

    def test_fee_breakdown_single_day(self, booking_manager):
        """Verify fee breakdown for single day rental."""
        start_date = date.today()
        end_date = start_date + timedelta(days=1)
        daily_rate = 50.0

        breakdown = booking_manager.calculate_fee_breakdown(daily_rate, start_date, end_date)

        assert breakdown["rental_days"] == 1
        assert breakdown["subtotal"] == 50.0
        assert breakdown["gst"] == 7.5  # 50 * 0.15
        assert breakdown["total"] == 57.5  # 50 + 7.5

    def test_fee_breakdown_decimal_values(self, booking_manager):
        """Verify fee breakdown handles decimal rates correctly."""
        start_date = date.today()
        end_date = start_date + timedelta(days=2)
        daily_rate = 49.99

        breakdown = booking_manager.calculate_fee_breakdown(daily_rate, start_date, end_date)

        expected_subtotal = 99.98  # 2 * 49.99
        expected_gst = round(expected_subtotal * GST_RATE, 2)  # 14.997 -> 15.00
        expected_total = round(expected_subtotal + expected_gst, 2)

        assert abs(breakdown["subtotal"] - expected_subtotal) < 0.01
        assert abs(breakdown["gst"] - expected_gst) < 0.01
        assert abs(breakdown["total"] - expected_total) < 0.01

    def test_fee_breakdown_week_rental(self, booking_manager):
        """Verify fee breakdown for 7 day rental."""
        start_date = date.today()
        end_date = start_date + timedelta(days=7)
        daily_rate = 120.0

        breakdown = booking_manager.calculate_fee_breakdown(daily_rate, start_date, end_date)

        assert breakdown["rental_days"] == 7
        assert breakdown["subtotal"] == 840.0  # 7 * 120
        assert breakdown["gst"] == 126.0  # 840 * 0.15
        assert breakdown["total"] == 966.0  # 840 + 126

    def test_fee_breakdown_gst_rate_value(self, booking_manager):
        """Verify GST rate is returned in breakdown."""
        start_date = date.today()
        end_date = start_date + timedelta(days=1)
        daily_rate = 100.0

        breakdown = booking_manager.calculate_fee_breakdown(daily_rate, start_date, end_date)

        assert "gst_rate" in breakdown
        assert breakdown["gst_rate"] == GST_RATE


class TestCreateBooking:
    """Tests for create_booking method."""

    # Successful booking creation tests
    def test_create_booking_success(self, booking_manager, registered_customer, registered_car, sample_booking_dates):
        """Verify booking is created successfully with valid data."""
        booking, error = booking_manager.create_booking(
            customer=registered_customer,
            car=registered_car,
            start_date=sample_booking_dates["start_date"],
            end_date=sample_booking_dates["end_date"]
        )

        assert booking is not None
        assert error == ""
        assert booking.customer.user_id == registered_customer.user_id
        assert booking.car.car_id == registered_car.car_id
        assert booking.status == STATUS_PENDING

    def test_create_booking_generates_unique_id(self, booking_manager, registered_customer, registered_car, sample_booking_dates):
        """Verify each booking gets a unique ID."""
        booking1, _ = booking_manager.create_booking(
            customer=registered_customer,
            car=registered_car,
            start_date=sample_booking_dates["start_date"],
            end_date=sample_booking_dates["end_date"]
        )

        # Create second booking with different dates
        new_start = sample_booking_dates["end_date"] + timedelta(days=1)
        new_end = new_start + timedelta(days=3)
        booking2, _ = booking_manager.create_booking(
            customer=registered_customer,
            car=registered_car,
            start_date=new_start,
            end_date=new_end
        )

        assert booking1.booking_id != booking2.booking_id
        assert booking1.booking_id.startswith("book")
        assert booking2.booking_id.startswith("book")

    def test_create_booking_calculates_fee(self, booking_manager, registered_customer, registered_car, sample_booking_dates):
        """Verify booking fee is calculated correctly including GST."""
        booking, _ = booking_manager.create_booking(
            customer=registered_customer,
            car=registered_car,
            start_date=sample_booking_dates["start_date"],
            end_date=sample_booking_dates["end_date"]
        )

        # 5 days * daily_rate (75.00 from sample_car fixture) + 15% GST
        subtotal = 5 * registered_car.daily_rate  # 375.00
        gst = round(subtotal * GST_RATE, 2)  # 56.25
        expected_fee = round(subtotal + gst, 2)  # 431.25
        assert booking.total_fee == expected_fee

    def test_create_booking_status_pending(self, booking_manager, registered_customer, registered_car, sample_booking_dates):
        """Verify new booking has Pending status."""
        booking, _ = booking_manager.create_booking(
            customer=registered_customer,
            car=registered_car,
            start_date=sample_booking_dates["start_date"],
            end_date=sample_booking_dates["end_date"]
        )

        assert booking.status == STATUS_PENDING

    # Date validation tests
    def test_create_booking_end_before_start(self, booking_manager, registered_customer, registered_car):
        """Verify error when end date is before start date."""
        start_date = date.today() + timedelta(days=5)
        end_date = date.today() + timedelta(days=2)

        booking, error = booking_manager.create_booking(
            customer=registered_customer,
            car=registered_car,
            start_date=start_date,
            end_date=end_date
        )

        assert booking is None
        assert "date" in error.lower()

    def test_create_booking_same_day(self, booking_manager, registered_customer, registered_car):
        """Verify error when start and end date are the same."""
        same_date = date.today() + timedelta(days=1)

        booking, error = booking_manager.create_booking(
            customer=registered_customer,
            car=registered_car,
            start_date=same_date,
            end_date=same_date
        )

        assert booking is None
        assert "date" in error.lower() or "period" in error.lower()

    def test_create_booking_start_in_past(self, booking_manager, registered_customer, registered_car):
        """Verify error when start date is in the past."""
        start_date = date.today() - timedelta(days=1)
        end_date = date.today() + timedelta(days=3)

        booking, error = booking_manager.create_booking(
            customer=registered_customer,
            car=registered_car,
            start_date=start_date,
            end_date=end_date
        )

        assert booking is None
        assert "past" in error.lower() or "date" in error.lower()

    # Rental period validation tests
    def test_create_booking_below_min_period(self, booking_manager, registered_customer, car_manager):
        """Verify error when rental period is below car's minimum."""
        # Create car with min_rent_period = 5
        car_data = {
            "make": "Test",
            "model": "MinPeriod",
            "year": 2022,
            "mileage": 0,
            "min_rent_period": 5,
            "max_rent_period": 30,
            "daily_rate": 50.00
        }
        car, _ = car_manager.add_car(car_data)

        # Try to book for only 2 days
        start_date = date.today() + timedelta(days=1)
        end_date = start_date + timedelta(days=2)

        booking, error = booking_manager.create_booking(
            customer=registered_customer,
            car=car,
            start_date=start_date,
            end_date=end_date
        )

        assert booking is None
        assert "minimum" in error.lower() or "period" in error.lower()

    def test_create_booking_above_max_period(self, booking_manager, registered_customer, car_manager):
        """Verify error when rental period exceeds car's maximum."""
        # Create car with max_rent_period = 7
        car_data = {
            "make": "Test",
            "model": "MaxPeriod",
            "year": 2022,
            "mileage": 0,
            "min_rent_period": 1,
            "max_rent_period": 7,
            "daily_rate": 50.00
        }
        car, _ = car_manager.add_car(car_data)

        # Try to book for 14 days
        start_date = date.today() + timedelta(days=1)
        end_date = start_date + timedelta(days=14)

        booking, error = booking_manager.create_booking(
            customer=registered_customer,
            car=car,
            start_date=start_date,
            end_date=end_date
        )

        assert booking is None
        assert "maximum" in error.lower() or "period" in error.lower()

    # Car availability tests
    def test_create_booking_car_unavailable(self, booking_manager, registered_customer, registered_car, car_manager, sample_booking_dates):
        """Verify error when car is marked as unavailable."""
        # Mark car as unavailable in database
        car_manager.update_car_availability(registered_car.car_id, False)

        # Get refreshed car object with updated availability status
        unavailable_car = car_manager.get_car_by_id(registered_car.car_id)

        booking, error = booking_manager.create_booking(
            customer=registered_customer,
            car=unavailable_car,
            start_date=sample_booking_dates["start_date"],
            end_date=sample_booking_dates["end_date"]
        )

        assert booking is None
        assert "available" in error.lower()


class TestApproveBooking:
    """Tests for approve_booking method."""

    def test_approve_booking_success(self, booking_manager, created_booking, registered_admin):
        """Verify pending booking can be approved."""
        success, error = booking_manager.approve_booking(
            booking_id=created_booking.booking_id,
            admin_user_id=registered_admin.user_id
        )

        assert success is True
        assert error == ""

        # Verify booking status changed
        booking = booking_manager.get_booking_by_id(created_booking.booking_id)
        assert booking.status == STATUS_APPROVED

    def test_approve_booking_car_remains_available(self, booking_manager, created_booking, registered_admin, car_manager):
        """Verify car remains available after booking approval (supports multiple bookings)."""
        car_id = created_booking.car.car_id

        booking_manager.approve_booking(
            booking_id=created_booking.booking_id,
            admin_user_id=registered_admin.user_id
        )

        # Car should remain available for other time periods
        # Only the specific booked period is reserved
        car = car_manager.get_car_by_id(car_id)
        assert car.is_available is True

    def test_approve_booking_not_found(self, booking_manager, registered_admin):
        """Verify error when booking ID does not exist."""
        success, error = booking_manager.approve_booking(
            booking_id="nonexistent_booking",
            admin_user_id=registered_admin.user_id
        )

        assert success is False
        assert "not found" in error.lower()

    def test_approve_booking_already_approved(self, booking_manager, created_booking, registered_admin):
        """Verify error when trying to approve already approved booking."""
        # First approval
        booking_manager.approve_booking(
            booking_id=created_booking.booking_id,
            admin_user_id=registered_admin.user_id
        )

        # Second approval attempt
        success, error = booking_manager.approve_booking(
            booking_id=created_booking.booking_id,
            admin_user_id=registered_admin.user_id
        )

        assert success is False
        assert "pending" in error.lower() or "already" in error.lower()

    def test_approve_booking_already_rejected(self, booking_manager, created_booking, registered_admin):
        """Verify error when trying to approve rejected booking."""
        # First reject
        booking_manager.reject_booking(
            booking_id=created_booking.booking_id,
            admin_user_id=registered_admin.user_id
        )

        # Then try to approve
        success, error = booking_manager.approve_booking(
            booking_id=created_booking.booking_id,
            admin_user_id=registered_admin.user_id
        )

        assert success is False
        assert "pending" in error.lower() or "rejected" in error.lower()


class TestRejectBooking:
    """Tests for reject_booking method."""

    def test_reject_booking_success(self, booking_manager, created_booking, registered_admin):
        """Verify pending booking can be rejected."""
        success, error = booking_manager.reject_booking(
            booking_id=created_booking.booking_id,
            admin_user_id=registered_admin.user_id
        )

        assert success is True
        assert error == ""

        # Verify booking status changed
        booking = booking_manager.get_booking_by_id(created_booking.booking_id)
        assert booking.status == STATUS_REJECTED

    def test_reject_booking_car_remains_available(self, booking_manager, created_booking, registered_admin, car_manager):
        """Verify car remains available after booking rejection."""
        car_id = created_booking.car.car_id

        booking_manager.reject_booking(
            booking_id=created_booking.booking_id,
            admin_user_id=registered_admin.user_id
        )

        # Check car is still available
        car = car_manager.get_car_by_id(car_id)
        assert car.is_available is True

    def test_reject_booking_not_found(self, booking_manager, registered_admin):
        """Verify error when booking ID does not exist."""
        success, error = booking_manager.reject_booking(
            booking_id="nonexistent_booking",
            admin_user_id=registered_admin.user_id
        )

        assert success is False
        assert "not found" in error.lower()

    def test_reject_booking_already_approved(self, booking_manager, created_booking, registered_admin):
        """Verify error when trying to reject approved booking."""
        # First approve
        booking_manager.approve_booking(
            booking_id=created_booking.booking_id,
            admin_user_id=registered_admin.user_id
        )

        # Then try to reject
        success, error = booking_manager.reject_booking(
            booking_id=created_booking.booking_id,
            admin_user_id=registered_admin.user_id
        )

        assert success is False
        assert "pending" in error.lower() or "approved" in error.lower()

    def test_reject_booking_already_rejected(self, booking_manager, created_booking, registered_admin):
        """Verify error when trying to reject already rejected booking."""
        # First rejection
        booking_manager.reject_booking(
            booking_id=created_booking.booking_id,
            admin_user_id=registered_admin.user_id
        )

        # Second rejection attempt
        success, error = booking_manager.reject_booking(
            booking_id=created_booking.booking_id,
            admin_user_id=registered_admin.user_id
        )

        assert success is False
        assert "pending" in error.lower() or "already" in error.lower()


class TestCancelBooking:
    """Tests for cancel_booking method."""

    def test_cancel_booking_success(self, booking_manager, created_booking, registered_customer):
        """Verify pending booking can be cancelled by owner."""
        success, error = booking_manager.cancel_booking(
            booking_id=created_booking.booking_id,
            user_id=registered_customer.user_id,
            is_admin=False
        )

        assert success is True
        assert error == ""

        # Verify booking status changed to Cancelled
        booking = booking_manager.get_booking_by_id(created_booking.booking_id)
        assert booking.status == STATUS_CANCELLED

    def test_cancel_booking_as_admin(self, booking_manager, created_booking, registered_admin):
        """Verify admin can cancel any pending booking."""
        success, error = booking_manager.cancel_booking(
            booking_id=created_booking.booking_id,
            user_id=registered_admin.user_id,
            is_admin=True
        )

        assert success is True
        assert error == ""

        # Verify booking status changed
        booking = booking_manager.get_booking_by_id(created_booking.booking_id)
        assert booking.status == STATUS_CANCELLED

    def test_cancel_booking_not_owner(self, booking_manager, created_booking, registered_admin):
        """Verify non-owner customer cannot cancel booking."""
        success, error = booking_manager.cancel_booking(
            booking_id=created_booking.booking_id,
            user_id="different_user_id",
            is_admin=False
        )

        assert success is False
        assert "own" in error.lower()

    def test_cancel_booking_not_found(self, booking_manager, registered_customer):
        """Verify error when booking ID does not exist."""
        success, error = booking_manager.cancel_booking(
            booking_id="nonexistent_booking",
            user_id=registered_customer.user_id,
            is_admin=False
        )

        assert success is False
        assert "not found" in error.lower()

    def test_cancel_booking_already_approved(self, booking_manager, created_booking, registered_customer, registered_admin):
        """Verify error when trying to cancel approved booking."""
        # First approve the booking
        booking_manager.approve_booking(
            booking_id=created_booking.booking_id,
            admin_user_id=registered_admin.user_id
        )

        # Then try to cancel
        success, error = booking_manager.cancel_booking(
            booking_id=created_booking.booking_id,
            user_id=registered_customer.user_id,
            is_admin=False
        )

        assert success is False
        assert "pending" in error.lower() or "approved" in error.lower()

    def test_cancel_booking_already_rejected(self, booking_manager, created_booking, registered_customer, registered_admin):
        """Verify error when trying to cancel rejected booking."""
        # First reject the booking
        booking_manager.reject_booking(
            booking_id=created_booking.booking_id,
            admin_user_id=registered_admin.user_id
        )

        # Then try to cancel
        success, error = booking_manager.cancel_booking(
            booking_id=created_booking.booking_id,
            user_id=registered_customer.user_id,
            is_admin=False
        )

        assert success is False
        assert "pending" in error.lower() or "rejected" in error.lower()

    def test_cancel_booking_already_cancelled(self, booking_manager, created_booking, registered_customer):
        """Verify error when trying to cancel already cancelled booking."""
        # First cancel
        booking_manager.cancel_booking(
            booking_id=created_booking.booking_id,
            user_id=registered_customer.user_id,
            is_admin=False
        )

        # Try to cancel again
        success, error = booking_manager.cancel_booking(
            booking_id=created_booking.booking_id,
            user_id=registered_customer.user_id,
            is_admin=False
        )

        assert success is False
        assert "pending" in error.lower() or "cancelled" in error.lower()


class TestGetBookingById:
    """Tests for get_booking_by_id method."""

    def test_get_booking_by_id_success(self, booking_manager, created_booking):
        """Verify booking is returned when ID exists."""
        booking = booking_manager.get_booking_by_id(created_booking.booking_id)

        assert booking is not None
        assert booking.booking_id == created_booking.booking_id
        assert booking.total_fee == created_booking.total_fee

    def test_get_booking_by_id_not_found(self, booking_manager):
        """Verify None returned when ID does not exist."""
        booking = booking_manager.get_booking_by_id("nonexistent_id")

        assert booking is None

    def test_get_booking_by_id_empty_string(self, booking_manager):
        """Verify None returned when ID is empty string."""
        booking = booking_manager.get_booking_by_id("")

        assert booking is None


class TestGetBookingsByCustomer:
    """Tests for get_bookings_by_customer method."""

    def test_get_bookings_by_customer_single(self, booking_manager, created_booking, registered_customer):
        """Verify single booking is returned for customer."""
        bookings = booking_manager.get_bookings_by_customer(registered_customer.user_id)

        assert len(bookings) == 1
        assert bookings[0].booking_id == created_booking.booking_id

    def test_get_bookings_by_customer_multiple(self, booking_manager, registered_customer, registered_car, sample_booking_dates):
        """Verify multiple bookings are returned for customer."""
        # Create first booking
        booking1, _ = booking_manager.create_booking(
            customer=registered_customer,
            car=registered_car,
            start_date=sample_booking_dates["start_date"],
            end_date=sample_booking_dates["end_date"]
        )

        # Create second booking with different dates
        new_start = sample_booking_dates["end_date"] + timedelta(days=10)
        new_end = new_start + timedelta(days=3)
        booking2, _ = booking_manager.create_booking(
            customer=registered_customer,
            car=registered_car,
            start_date=new_start,
            end_date=new_end
        )

        bookings = booking_manager.get_bookings_by_customer(registered_customer.user_id)

        assert len(bookings) == 2

    def test_get_bookings_by_customer_no_bookings(self, booking_manager, registered_customer):
        """Verify empty list returned when customer has no bookings."""
        bookings = booking_manager.get_bookings_by_customer(registered_customer.user_id)

        assert bookings == []

    def test_get_bookings_by_customer_nonexistent(self, booking_manager):
        """Verify empty list returned for nonexistent customer."""
        bookings = booking_manager.get_bookings_by_customer("nonexistent_customer")

        assert bookings == []


class TestGetAllBookings:
    """Tests for get_all_bookings method."""

    def test_get_all_bookings_empty(self, booking_manager):
        """Verify empty list returned when no bookings exist."""
        bookings = booking_manager.get_all_bookings()

        assert bookings == []

    def test_get_all_bookings_single(self, booking_manager, created_booking):
        """Verify single booking is returned."""
        bookings = booking_manager.get_all_bookings()

        assert len(bookings) == 1
        assert bookings[0].booking_id == created_booking.booking_id

    def test_get_all_bookings_multiple(self, booking_manager, registered_customer, registered_car, sample_booking_dates):
        """Verify all bookings are returned."""
        # Create two bookings
        booking_manager.create_booking(
            customer=registered_customer,
            car=registered_car,
            start_date=sample_booking_dates["start_date"],
            end_date=sample_booking_dates["end_date"]
        )

        new_start = sample_booking_dates["end_date"] + timedelta(days=10)
        new_end = new_start + timedelta(days=3)
        booking_manager.create_booking(
            customer=registered_customer,
            car=registered_car,
            start_date=new_start,
            end_date=new_end
        )

        bookings = booking_manager.get_all_bookings()

        assert len(bookings) == 2


class TestGetPendingBookings:
    """Tests for get_pending_bookings method."""

    def test_get_pending_bookings_returns_pending(self, booking_manager, created_booking):
        """Verify only pending bookings are returned."""
        bookings = booking_manager.get_pending_bookings()

        assert len(bookings) == 1
        assert bookings[0].status == STATUS_PENDING

    def test_get_pending_bookings_excludes_approved(self, booking_manager, created_booking, registered_admin):
        """Verify approved bookings are excluded."""
        # Approve the booking
        booking_manager.approve_booking(
            booking_id=created_booking.booking_id,
            admin_user_id=registered_admin.user_id
        )

        bookings = booking_manager.get_pending_bookings()

        assert len(bookings) == 0

    def test_get_pending_bookings_excludes_rejected(self, booking_manager, created_booking, registered_admin):
        """Verify rejected bookings are excluded."""
        # Reject the booking
        booking_manager.reject_booking(
            booking_id=created_booking.booking_id,
            admin_user_id=registered_admin.user_id
        )

        bookings = booking_manager.get_pending_bookings()

        assert len(bookings) == 0

    def test_get_pending_bookings_empty(self, booking_manager):
        """Verify empty list when no pending bookings exist."""
        bookings = booking_manager.get_pending_bookings()

        assert bookings == []


class TestBookingModel:
    """Tests for Booking model methods."""

    def test_booking_get_status(self, created_booking):
        """Verify get_status returns current status."""
        status = created_booking.get_status()

        assert status == STATUS_PENDING

    def test_booking_set_status(self, created_booking):
        """Verify set_status updates status."""
        created_booking.set_status(STATUS_APPROVED)

        assert created_booking.status == STATUS_APPROVED

    def test_booking_approve(self, created_booking):
        """Verify approve sets status to Approved."""
        created_booking.approve()

        assert created_booking.status == STATUS_APPROVED

    def test_booking_reject(self, created_booking):
        """Verify reject sets status to Rejected."""
        created_booking.reject()

        assert created_booking.status == STATUS_REJECTED

    def test_booking_cancel(self, created_booking):
        """Verify cancel sets status to Cancelled."""
        created_booking.cancel()

        assert created_booking.status == STATUS_CANCELLED

    def test_booking_set_status_cancelled(self, created_booking):
        """Verify set_status can set status to Cancelled."""
        created_booking.set_status(STATUS_CANCELLED)

        assert created_booking.status == STATUS_CANCELLED

    def test_booking_calculate_fee(self, created_booking):
        """Verify calculate_fee returns correct amount."""
        daily_rate = 50.0
        start_date = date.today()
        end_date = start_date + timedelta(days=5)

        fee = created_booking.calculate_fee(daily_rate, start_date, end_date)

        assert fee == 250.0

    def test_booking_properties(self, created_booking):
        """Verify all booking properties are accessible."""
        assert created_booking.booking_id is not None
        assert created_booking.customer is not None
        assert created_booking.car is not None
        assert created_booking.start_date is not None
        assert created_booking.end_date is not None
        assert created_booking.total_fee > 0
        assert created_booking.status == STATUS_PENDING
