"""
UI package for Car Rental System.
Contains user interface modules for menu display and user prompts.
"""

from .menu import (
    display_cars_table,
    display_bookings_table,
    display_users_table,
    display_welcome_message,
    display_error_message,
    display_success_message,
    display_info_message
)
from .prompts import (
    prompt_login,
    prompt_register,
    prompt_car_selection,
    prompt_booking_dates,
    prompt_confirmation,
    prompt_car_details,
    prompt_update_car_field,
    prompt_booking_action,
    prompt_select_car,
    prompt_select_car_field,
    prompt_select_booking,
    prompt_select_user,
    prompt_create_admin
)

__all__ = [
    # Menu display functions
    'display_cars_table',
    'display_bookings_table',
    'display_users_table',
    'display_welcome_message',
    'display_error_message',
    'display_success_message',
    'display_info_message',
    # Prompt functions
    'prompt_login',
    'prompt_register',
    'prompt_car_selection',
    'prompt_booking_dates',
    'prompt_confirmation',
    'prompt_car_details',
    'prompt_update_car_field',
    'prompt_booking_action',
    'prompt_select_car',
    'prompt_select_car_field',
    'prompt_select_booking',
    'prompt_select_user',
    'prompt_create_admin'
]
