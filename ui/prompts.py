"""
User prompts module for Car Rental System.
Uses questionary library for interactive command-line prompts.
"""

import questionary
from typing import Optional, List, Dict, Any, TYPE_CHECKING
from datetime import date

if TYPE_CHECKING:
    from models.car import Car

from models.car import Car
from utils.validator import ValidationHelper


def prompt_login() -> Optional[Dict[str, str]]:
    """
    Prompt user for login credentials.
    Handles user cancellation (Ctrl+C or empty input).

    Returns:
        Dictionary containing 'username' and 'password', or None if cancelled
    """
    # Get username from user input
    username = questionary.text("Enter username:").ask()

    # Check if user cancelled the operation (Ctrl+C returns None)
    if username is None:
        return None

    # Get password from user input (masked)
    password = questionary.password("Enter password:").ask()

    # Check if user cancelled during password input
    if password is None:
        return None

    return {
        'username': username,
        'password': password
    }


def prompt_register() -> Optional[Dict[str, str]]:
    """
    Prompt user for registration information.
    Only Customer registration is allowed.
    Handles user cancellation at any step.

    Returns:
        Dictionary containing registration details, or None if cancelled:
        - username
        - password
        - email
        - role: Always "Customer"
    """
    validator = ValidationHelper()

    # Get username with validation loop
    while True:
        username = questionary.text("Enter username (3-20 alphanumeric characters):").ask()

        # Check if user cancelled the operation
        if username is None:
            return None

        # Validate username format
        if validator.validate_username(username):
            break
        print("Invalid username format. Please try again.")

    # Get password with validation loop
    while True:
        password = questionary.password("Enter password (min 6 characters):").ask()

        # Check if user cancelled the operation
        if password is None:
            return None

        # Validate password strength
        if validator.validate_password(password):
            confirm_password = questionary.password("Confirm password:").ask()

            # Check if user cancelled during confirmation
            if confirm_password is None:
                return None

            # Verify passwords match
            if password == confirm_password:
                break
            else:
                print("Passwords do not match. Please try again.")
        else:
            print("Password must be at least 6 characters. Please try again.")

    # Get email with validation loop
    while True:
        email = questionary.text("Enter email address:").ask()

        # Check if user cancelled the operation
        if email is None:
            return None

        # Validate email format
        if validator.validate_email(email):
            break
        print("Invalid email format. Please try again.")

    return {
        'username': username,
        'password': password,
        'email': email,
        'role': 'Customer'  # Fixed to Customer for public registration
    }

def prompt_create_admin() -> Optional[Dict[str, str]]:
    """
    Prompt admin for creating a new admin account.
    Only accessible by logged-in admins.
    Handles user cancellation at any step.

    Returns:
        Dictionary containing new admin details, or None if cancelled:
        - username
        - password
        - email
    """
    validator = ValidationHelper()

    # Get new admin username with validation
    while True:
        username = questionary.text("Enter new admin username (3-20 alphanumeric characters):").ask()

        # Check if user cancelled the operation
        if username is None:
            return None

        # Validate username format
        if validator.validate_username(username):
            break
        print("Invalid username format. Please try again.")

    # Get new admin password with validation
    while True:
        password = questionary.password("Enter new admin password (min 6 characters):").ask()

        # Check if user cancelled the operation
        if password is None:
            return None

        # Validate password strength
        if validator.validate_password(password):
            confirm_password = questionary.password("Confirm password:").ask()

            # Check if user cancelled during confirmation
            if confirm_password is None:
                return None

            # Verify passwords match
            if password == confirm_password:
                break
            else:
                print("Passwords do not match. Please try again.")
        else:
            print("Password must be at least 6 characters. Please try again.")

    # Get new admin email with validation
    while True:
        email = questionary.text("Enter new admin email address:").ask()

        # Check if user cancelled the operation
        if email is None:
            return None

        # Validate email format
        if validator.validate_email(email):
            break
        print("Invalid email format. Please try again.")

    return {
        'username': username,
        'password': password,
        'email': email
    }

def prompt_car_selection(cars: List['Car']) -> Optional['Car']:
    """
    Prompt user to select a car from available cars.
    Displays car details and allows selection via arrow keys.

    Args:
        cars: List of available Car objects

    Returns:
        Selected Car object, or None if cancelled
    """
    # Check if there are cars to select from
    if not cars:
        print("No cars available for selection.")
        return None

    # Create choices from car list with detailed display
    choices = []
    for car in cars:
        # Format: "Make Model (Year) - $rate/day - Min: X days, Max: Y days"
        display = (f"{car.make} {car.model} ({car.year}) - "
                   f"${car.daily_rate:.2f}/day - "
                   f"Min: {car.min_rent_period} days, Max: {car.max_rent_period} days")
        choices.append(questionary.Choice(title=display, value=car))

    # Add cancel option
    choices.append(questionary.Choice(title="Cancel", value=None))

    # Show selection prompt
    selected = questionary.select(
        "Select a car to rent:",
        choices=choices
    ).ask()

    return selected


def prompt_booking_dates() -> Optional[Dict[str, date]]:
    """
    Prompt user for rental start and end dates.
    Validates date format and ensures dates are valid.

    Returns:
        Dictionary containing 'start_date' and 'end_date' as date objects,
        or None if cancelled
    """
    # Get start date with validation loop
    while True:
        start_str = questionary.text(
            "Enter start date (YYYY-MM-DD):",
            instruction="(e.g., 2024-01-15)"
        ).ask()

        # Check if user cancelled
        if start_str is None:
            return None

        # Validate and parse start date
        try:
            start_date = date.fromisoformat(start_str.strip())

            # Check if start date is not in the past
            if start_date < date.today():
                print("Start date cannot be in the past. Please try again.")
                continue

            break
        except ValueError:
            print("Invalid date format. Please use YYYY-MM-DD format.")

    # Get end date with validation loop
    while True:
        end_str = questionary.text(
            "Enter end date (YYYY-MM-DD):",
            instruction=f"(must be after {start_date})"
        ).ask()

        # Check if user cancelled
        if end_str is None:
            return None

        # Validate and parse end date
        try:
            end_date = date.fromisoformat(end_str.strip())

            # Check if end date is after start date
            if end_date <= start_date:
                print("End date must be after start date. Please try again.")
                continue

            break
        except ValueError:
            print("Invalid date format. Please use YYYY-MM-DD format.")

    return {
        "start_date": start_date,
        "end_date": end_date
    }


def prompt_confirmation(message: str) -> bool:
    """
    Prompt user for yes/no confirmation.
    Handles user cancellation by returning False.

    Args:
        message: Confirmation message to display

    Returns:
        True if confirmed, False if declined or cancelled
    """
    # Use questionary.confirm() for yes/no prompt
    result = questionary.confirm(message, default=False).ask()

    # If user cancelled (Ctrl+C), result is None, treat as False
    if result is None:
        return False

    return result


def prompt_car_details() -> Optional[Dict[str, Any]]:
    """
    Prompt admin for new car details.
    Validates all inputs and handles user cancellation.

    Returns:
        Dictionary containing car details, or None if cancelled:
        - make
        - model
        - year
        - mileage
        - min_rent_period
        - max_rent_period
        - daily_rate
    """
    # Get car make (manufacturer)
    make = questionary.text("Enter car make (e.g., Toyota, Honda):").ask()
    if make is None:
        return None
    make = make.strip()
    if not make:
        print("Car make cannot be empty.")
        return None

    # Get car model
    model = questionary.text("Enter car model (e.g., Camry, Civic):").ask()
    if model is None:
        return None
    model = model.strip()
    if not model:
        print("Car model cannot be empty.")
        return None

    # Get manufacturing year with validation
    while True:
        year_str = questionary.text("Enter manufacturing year (1900-2100):").ask()
        if year_str is None:
            return None
        try:
            year = int(year_str)
            if 1900 <= year <= 2100:
                break
            print("Year must be between 1900 and 2100.")
        except ValueError:
            print("Please enter a valid year number.")

    # Get current mileage with validation
    while True:
        mileage_str = questionary.text("Enter current mileage (km):").ask()
        if mileage_str is None:
            return None
        try:
            mileage = float(mileage_str)
            if mileage >= 0:
                break
            print("Mileage cannot be negative.")
        except ValueError:
            print("Please enter a valid number.")

    # Get minimum rent period with validation
    while True:
        min_rent_str = questionary.text("Enter minimum rent period (days, min 1):").ask()
        if min_rent_str is None:
            return None
        try:
            min_rent_period = int(min_rent_str)
            if min_rent_period >= 1:
                break
            print("Minimum rent period must be at least 1 day.")
        except ValueError:
            print("Please enter a valid number.")

    # Get maximum rent period with validation
    while True:
        max_rent_str = questionary.text(f"Enter maximum rent period (days, min {min_rent_period}):").ask()
        if max_rent_str is None:
            return None
        try:
            max_rent_period = int(max_rent_str)
            if max_rent_period >= min_rent_period:
                break
            print(f"Maximum rent period cannot be less than minimum ({min_rent_period}).")
        except ValueError:
            print("Please enter a valid number.")

    # Get daily rental rate with validation
    while True:
        rate_str = questionary.text("Enter daily rental rate ($):").ask()
        if rate_str is None:
            return None
        try:
            daily_rate = float(rate_str)
            if daily_rate > 0:
                break
            print("Daily rate must be greater than 0.")
        except ValueError:
            print("Please enter a valid number.")

    return {
        'make': make,
        'model': model,
        'year': year,
        'mileage': mileage,
        'min_rent_period': min_rent_period,
        'max_rent_period': max_rent_period,
        'daily_rate': daily_rate
    }


def prompt_update_car_field(field_name: str, current_value: Any) -> Optional[Any]:
    """
    Prompt admin to update a specific car field.
    Validates input based on field type and handles user cancellation.

    Args:
        field_name: Name of the field to update
        current_value: Current value of the field

    Returns:
        New value for the field, or None if skipped/cancelled
    """
    # Display current value and prompt for new value
    print(f"Current {field_name}: {current_value}")
    new_value = questionary.text(
        f"Enter new {field_name} (press Enter to keep current):"
    ).ask()

    # Check if user cancelled
    if new_value is None:
        return None

    # If empty input, keep current value (skip update)
    if not new_value.strip():
        return None

    new_value = new_value.strip()

    # Validate based on field type
    try:
        if field_name == 'make':
            if not new_value:
                print("Car make cannot be empty.")
                return None
            return new_value

        elif field_name == 'model':
            if not new_value:
                print("Car model cannot be empty.")
                return None
            return new_value

        elif field_name == 'year':
            year = int(new_value)
            if year < 1900 or year > 2100:
                print("Year must be between 1900 and 2100.")
                return None
            return year

        elif field_name == 'mileage':
            mileage = float(new_value)
            if mileage < 0:
                print("Mileage cannot be negative.")
                return None
            return mileage

        elif field_name == 'min_rent_period':
            min_period = int(new_value)
            if min_period < 1:
                print("Minimum rent period must be at least 1 day.")
                return None
            return min_period

        elif field_name == 'max_rent_period':
            max_period = int(new_value)
            if max_period < 1:
                print("Maximum rent period must be at least 1 day.")
                return None
            return max_period

        elif field_name == 'daily_rate':
            rate = float(new_value)
            if rate <= 0:
                print("Daily rate must be greater than 0.")
                return None
            return rate

        elif field_name == 'is_available':
            # Accept yes/no, true/false, 1/0
            lower_val = new_value.lower()
            if lower_val in ('yes', 'true', '1', 'y'):
                return True
            elif lower_val in ('no', 'false', '0', 'n'):
                return False
            else:
                print("Please enter yes/no or true/false.")
                return None

        else:
            # Unknown field, return as-is
            return new_value

    except ValueError:
        print(f"Invalid value for {field_name}. Please enter a valid number.")
        return None


def prompt_select_car_field() -> Optional[str]:
    """
    Prompt admin to select which car field to update.

    Returns:
        Selected field name, or None if cancelled
    """
    # Define updateable fields with display names
    field_choices = [
        {"name": "Make (manufacturer)", "value": "make"},
        {"name": "Model", "value": "model"},
        {"name": "Year", "value": "year"},
        {"name": "Mileage", "value": "mileage"},
        {"name": "Minimum Rent Period (days)", "value": "min_rent_period"},
        {"name": "Maximum Rent Period (days)", "value": "max_rent_period"},
        {"name": "Daily Rate ($)", "value": "daily_rate"},
        {"name": "Availability", "value": "is_available"},
        {"name": "Done - Save Changes", "value": "done"},
        {"name": "Cancel - Discard Changes", "value": "cancel"}
    ]

    # Create choices list for questionary
    choices = [questionary.Choice(title=f["name"], value=f["value"]) for f in field_choices]

    selected = questionary.select(
        "Select field to update:",
        choices=choices
    ).ask()

    return selected


def prompt_select_car(cars: list) -> Optional[str]:
    """
    Prompt admin to select a car from the list.

    Args:
        cars: List of Car objects

    Returns:
        Selected car_id, or None if cancelled
    """
    if not cars:
        print("No cars available.")
        return None

    # Create choices from car list
    choices = []
    for car in cars:
        # Format: "car_id - Make Model (Year) - $rate/day"
        display = f"{car.car_id} - {car.make} {car.model} ({car.year}) - ${car.daily_rate}/day"
        choices.append(questionary.Choice(title=display, value=car.car_id))

    # Add cancel option
    choices.append(questionary.Choice(title="Cancel", value=None))

    selected = questionary.select(
        "Select a car:",
        choices=choices
    ).ask()

    return selected


def prompt_booking_action(booking_id: str) -> Optional[str]:
    """
    Prompt admin to approve or reject a booking.
    Displays options and returns selected action.

    Args:
        booking_id: ID of the booking

    Returns:
        'approve', 'reject', or None if cancelled
    """
    # Create action choices
    choices = [
        questionary.Choice(title="Approve - Confirm this booking", value="approve"),
        questionary.Choice(title="Reject - Decline this booking", value="reject"),
        questionary.Choice(title="Cancel - Go back", value=None)
    ]

    # Show selection prompt
    action = questionary.select(
        f"Select action for booking {booking_id}:",
        choices=choices
    ).ask()

    return action


def prompt_select_booking(bookings: list) -> Optional[str]:
    """
    Prompt admin to select a booking from the list.
    Displays booking details for selection.

    Args:
        bookings: List of Booking objects

    Returns:
        Selected booking_id, or None if cancelled
    """
    if not bookings:
        print("No bookings available.")
        return None

    # Create choices from booking list
    choices = []
    for booking in bookings:
        # Format: "booking_id - Customer | Car | Start - End | $fee | Status"
        display = (f"{booking.booking_id} - "
                   f"{booking.customer.username} | "
                   f"{booking.car.make} {booking.car.model} | "
                   f"{booking.start_date} to {booking.end_date} | "
                   f"${booking.total_fee:.2f} | "
                   f"{booking.status}")
        choices.append(questionary.Choice(title=display, value=booking.booking_id))

    # Add cancel option
    choices.append(questionary.Choice(title="Cancel", value=None))

    # Show selection prompt
    selected = questionary.select(
        "Select a booking:",
        choices=choices
    ).ask()

    return selected


def prompt_select_user(users: list) -> Optional[str]:
    """
    Prompt admin to select a user from the list.
    Displays user details for selection.

    Args:
        users: List of User objects

    Returns:
        Selected user_id, or None if cancelled
    """
    if not users:
        print("No users available.")
        return None

    # Create choices from user list
    choices = []
    for user in users:
        # Format: "user_id - Username | Email | Role"
        display = (f"{user.user_id} - "
                   f"{user.username} | "
                   f"{user.email} | "
                   f"{user.get_role()}")
        choices.append(questionary.Choice(title=display, value=user.user_id))

    # Add cancel option
    choices.append(questionary.Choice(title="Cancel", value=None))

    # Show selection prompt
    selected = questionary.select(
        "Select a user:",
        choices=choices
    ).ask()

    return selected
