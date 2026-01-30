"""
Configuration module for Car Rental System.
Contains database path and application configuration constants.
"""

import os

# Database configuration
DB_PATH = os.path.join(os.path.dirname(__file__), 'car_rental.db')

# Application constants
DATE_FORMAT = "%Y-%m-%d"
DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"

# User roles
ROLE_CUSTOMER = "Customer"
ROLE_ADMIN = "Admin"

# Booking statuses
STATUS_PENDING = "Pending"
STATUS_APPROVED = "Approved"
STATUS_REJECTED = "Rejected"
STATUS_CANCELLED = "Cancelled"

# Tax configuration (New Zealand GST)
GST_RATE = 0.15  # 15% GST
