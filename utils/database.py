"""
Database utility class for Car Rental System.
Implements Singleton design pattern to ensure only one database connection instance.
"""

import sqlite3
from typing import Optional, List, Dict, Any
from config import DB_PATH


class Database:
    """
    Singleton class for database operations.
    Ensures only one database connection instance exists in the application.
    """
    
    _instance: Optional['Database'] = None
    
    def __new__(cls):
        """
        Create or return existing Database instance (Singleton pattern).
        
        Returns:
            Database instance
        """
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """
        Initialize database connection.
        This method is called once when the instance is first created.
        """
        if self._initialized:
            return
        
        self._connection: Optional[sqlite3.Connection] = None
        self._initialized = True
    
    @classmethod
    def get_instance(cls) -> 'Database':
        """
        Get the singleton Database instance.
        
        Returns:
            Database instance
        """
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance
    
    def _get_connection(self) -> sqlite3.Connection:
        """
        Get or create database connection.
        
        Returns:
            SQLite connection object
        """
        if self._connection is None:
            # check_same_thread=False 允许跨线程使用连接（LangChain agent 工具调用需要）
            self._connection = sqlite3.connect(DB_PATH, check_same_thread=False)
            self._connection.row_factory = sqlite3.Row
        return self._connection
    
    def execute_query(self, query: str, params: tuple = ()) -> List[Dict[str, Any]]:
        """
        Execute a SELECT query and return results.
        
        Args:
            query: SQL SELECT query string
            params: Query parameters tuple
            
        Returns:
            List of dictionaries containing query results
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute(query,params)
            rows = cursor.fetchall()
            # covert row objects to dict
            return [dict(row) for row in rows]
        except sqlite3.Error as e:
            print(f"Error executing query: {e}")
            return []
    
    def execute_update(self, query: str, params: tuple = ()) -> bool:
        """
        Execute an INSERT, UPDATE, or DELETE query.
        
        Args:
            query: SQL query string
            params: Query parameters tuple
            
        Returns:
            True if successful, False otherwise
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute(query,params)
            conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Error executing update: {e}")
            # rollback the transaction
            if conn:
                conn.rollback()
            return False
    
    def save_user(self, user) -> bool:
        """
        Save user to database.
        
        Args:
            user: User object to save
            
        Returns:
            True if save successful, False otherwise
        """
        query = """INSERT INTO users (user_id, username, password_hash, email, role, is_active)
               VALUES (?, ?, ?, ?, ?, ?)"""
        params = (
            user.user_id,
            user.username,
            user._password_hash,  # Access private attribute
            user.email,
            user.role,
            1  # is_active = True
        )
        return self.execute_update(query, params)
    
    def get_user(self, user_id: str) -> Optional[Dict[str, Any]]:
        """
        Get user by ID from database.

        Args:
            user_id: User ID to search for

        Returns:
            User dictionary if found, None otherwise
        """
        query = "SELECT * FROM users WHERE user_id = ?"
        results = self.execute_query(query, (user_id,))
        return results[0] if results else None

    def get_user_by_id(self, user_id: str) -> Optional[Dict[str, Any]]:
        """
        Alias for get_user() method to maintain consistent naming convention.
        Get user by ID from database.

        Args:
            user_id: User ID to search for

        Returns:
            User dictionary if found, None otherwise
        """
        # Delegate to get_user() for actual implementation
        return self.get_user(user_id)
    
    def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        """
        Get user by username from database.
        
        Args:
            username: Username to search for
            
        Returns:
            User dictionary if found, None otherwise
        """
        query = "SELECT * FROM users WHERE username = ?"
        results = self.execute_query(query, (username,))
        return results[0] if results else None
    
    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """
        Get user by email from database.
        
        Args:
            email: Email to search for
            
        Returns:
            User dictionary if found, None otherwise
        """
        query = "SELECT * FROM users WHERE email = ?"
        results = self.execute_query(query, (email,))
        return results[0] if results else None
    
    def save_car(self, car) -> bool:
        """
        Save car to database.

        Args:
            car: Car object to save

        Returns:
            True if save successful, False otherwise
        """
        # SQL query to insert a new car record
        query = """INSERT INTO cars (car_id, make, model, year, mileage, is_available,
                   min_rent_period, max_rent_period, daily_rate)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)"""
        # Extract car attributes for insertion
        params = (
            car.car_id,
            car.make,
            car.model,
            car.year,
            car.mileage,
            1 if car.is_available else 0,  # Convert boolean to integer for SQLite
            car.min_rent_period,
            car.max_rent_period,
            car.daily_rate
        )
        return self.execute_update(query, params)

    def get_car(self, car_id: str) -> Optional[Dict[str, Any]]:
        """
        Get car by ID from database.

        Args:
            car_id: Car ID to search for

        Returns:
            Car dictionary if found, None otherwise
        """
        query = "SELECT * FROM cars WHERE car_id = ?"
        results = self.execute_query(query, (car_id,))
        return results[0] if results else None

    def get_all_cars(self) -> List[Dict[str, Any]]:
        """
        Get all cars from database.

        Returns:
            List of car dictionaries
        """
        query = "SELECT * FROM cars ORDER BY created_at DESC"
        return self.execute_query(query)

    def get_available_cars(self) -> List[Dict[str, Any]]:
        """
        Get all available cars from database.

        Returns:
            List of available car dictionaries
        """
        # Only return cars where is_available = 1 (True)
        query = "SELECT * FROM cars WHERE is_available = 1 ORDER BY daily_rate ASC"
        return self.execute_query(query)

    def update_car(self, car_id: str, car_details: Dict[str, Any]) -> bool:
        """
        Update car information in database.

        Args:
            car_id: ID of the car to update
            car_details: Dictionary containing fields to update

        Returns:
            True if update successful, False otherwise
        """
        # Build dynamic UPDATE query based on provided fields
        if not car_details:
            return False

        # Build SET clause with provided fields
        set_clauses = []
        params = []
        for key, value in car_details.items():
            # Convert is_available boolean to integer for SQLite
            if key == "is_available":
                value = 1 if value else 0
            set_clauses.append(f"{key} = ?")
            params.append(value)

        # Add car_id to params for WHERE clause
        params.append(car_id)

        query = f"UPDATE cars SET {', '.join(set_clauses)} WHERE car_id = ?"
        return self.execute_update(query, tuple(params))

    def delete_car(self, car_id: str) -> bool:
        """
        Delete car from database.

        Args:
            car_id: ID of the car to delete

        Returns:
            True if deletion successful, False otherwise
        """
        query = "DELETE FROM cars WHERE car_id = ?"
        return self.execute_update(query, (car_id,))

    def has_active_bookings(self, car_id: str) -> bool:
        """
        Check if car has any active (pending or approved) bookings.

        Args:
            car_id: ID of the car to check

        Returns:
            True if car has active bookings, False otherwise
        """
        # Check for bookings that are pending or approved
        query = """SELECT COUNT(*) as count FROM bookings
                   WHERE car_id = ? AND status IN ('Pending', 'Approved')"""
        results = self.execute_query(query, (car_id,))
        if results:
            return results[0].get('count', 0) > 0
        return False
    
    def save_booking(self, booking) -> bool:
        """
        Save booking to database.
        Inserts a new booking record with all required fields.

        Args:
            booking: Booking object to save

        Returns:
            True if save successful, False otherwise
        """
        # SQL query to insert a new booking record
        query = """INSERT INTO bookings
                   (booking_id, customer_id, car_id, start_date, end_date, total_fee, status)
                   VALUES (?, ?, ?, ?, ?, ?, ?)"""

        # Extract booking attributes for insertion
        params = (
            booking.booking_id,
            booking.customer.user_id,
            booking.car.car_id,
            booking.start_date.isoformat(),
            booking.end_date.isoformat(),
            booking.total_fee,
            booking.status
        )

        return self.execute_update(query, params)

    def get_booking(self, booking_id: str) -> Optional[Dict[str, Any]]:
        """
        Get booking by ID from database.

        Args:
            booking_id: Booking ID to search for

        Returns:
            Booking dictionary if found, None otherwise
        """
        query = "SELECT * FROM bookings WHERE booking_id = ?"
        results = self.execute_query(query, (booking_id,))
        return results[0] if results else None

    def get_bookings(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Get bookings from database with optional filters.
        Supports filtering by customer_id, car_id, and status.

        Args:
            filters: Dictionary of filter criteria (e.g., {'customer_id': 'xxx', 'status': 'Pending'})

        Returns:
            List of booking dictionaries
        """
        # Base query
        query = "SELECT * FROM bookings"
        params = []

        # Build WHERE clause if filters provided
        if filters:
            conditions = []
            for key, value in filters.items():
                if key in ('customer_id', 'car_id', 'status'):
                    conditions.append(f"{key} = ?")
                    params.append(value)

            if conditions:
                query += " WHERE " + " AND ".join(conditions)

        # Order by created_at descending (newest first)
        query += " ORDER BY created_at DESC"

        return self.execute_query(query, tuple(params))

    def get_all_bookings(self) -> List[Dict[str, Any]]:
        """
        Get all bookings from database.

        Returns:
            List of all booking dictionaries
        """
        query = "SELECT * FROM bookings ORDER BY created_at DESC"
        return self.execute_query(query)

    def update_booking_status(self, booking_id: str, status: str, approved_by: Optional[str] = None) -> bool:
        """
        Update booking status and optionally set approved_by.
        Also updates the updated_at timestamp.

        Args:
            booking_id: ID of booking to update
            status: New status (Pending, Approved, Rejected)
            approved_by: Admin user ID who approved/rejected (optional)

        Returns:
            True if update successful, False otherwise
        """
        # Build query based on whether approved_by is provided
        if approved_by:
            query = """UPDATE bookings
                       SET status = ?, approved_by = ?, updated_at = CURRENT_TIMESTAMP
                       WHERE booking_id = ?"""
            params = (status, approved_by, booking_id)
        else:
            query = """UPDATE bookings
                       SET status = ?, updated_at = CURRENT_TIMESTAMP
                       WHERE booking_id = ?"""
            params = (status, booking_id)

        return self.execute_update(query, params)

    def cancel_booking(self, booking_id: str) -> bool:
        """
        Cancel booking by updating status to Cancelled.
        Updates the updated_at timestamp.

        Args:
            booking_id: ID of the booking to cancel

        Returns:
            True if cancellation successful, False otherwise
        """
        query = """UPDATE bookings
                   SET status = 'Cancelled', updated_at = CURRENT_TIMESTAMP
                   WHERE booking_id = ?"""
        return self.execute_update(query, (booking_id,))

    def get_all_users(self) -> List[Dict[str, Any]]:
        """
        Get all users from database.

        Returns:
            List of user dictionaries
        """
        query = "SELECT * FROM users ORDER BY created_at DESC"
        return self.execute_query(query)

    def delete_user(self, user_id: str) -> bool:
        """
        Delete user from database.

        Args:
            user_id: ID of the user to delete

        Returns:
            True if deletion successful, False otherwise
        """
        query = "DELETE FROM users WHERE user_id = ?"
        return self.execute_update(query, (user_id,))

    def has_active_bookings_for_user(self, user_id: str) -> bool:
        """
        Check if user has any active (pending or approved) bookings.

        Args:
            user_id: ID of the user to check

        Returns:
            True if user has active bookings, False otherwise
        """
        # Check for bookings that are pending or approved
        query = """SELECT COUNT(*) as count FROM bookings
                   WHERE customer_id = ? AND status IN ('Pending', 'Approved')"""
        results = self.execute_query(query, (user_id,))
        if results:
            return results[0].get('count', 0) > 0
        return False

    def has_conflicting_bookings(self, car_id: str, start_date: str, end_date: str,
                                  exclude_booking_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Check if there are any conflicting bookings for a car in the given date range.
        A conflict exists when: existing.start_date < new.end_date AND existing.end_date > new.start_date
        
        Args:
            car_id: ID of the car to check
            start_date: Start date of the new booking (ISO format string)
            end_date: End date of the new booking (ISO format string)
            exclude_booking_id: Optional booking ID to exclude (useful when checking for approve)

        Returns:
            List of conflicting booking records (empty if no conflicts)
        """
        # Query for overlapping bookings with Pending or Approved status
        if exclude_booking_id:
            query = """SELECT * FROM bookings
                       WHERE car_id = ? 
                         AND status IN ('Pending', 'Approved')
                         AND booking_id != ?
                         AND start_date < ?
                         AND end_date > ?
                       ORDER BY start_date"""
            params = (car_id, exclude_booking_id, end_date, start_date)
        else:
            query = """SELECT * FROM bookings
                       WHERE car_id = ? 
                         AND status IN ('Pending', 'Approved')
                         AND start_date < ?
                         AND end_date > ?
                       ORDER BY start_date"""
            params = (car_id, end_date, start_date)
        
        return self.execute_query(query, params)

    def get_car_booking_periods(self, car_id: str) -> List[Dict[str, Any]]:
        """
        Get all booked periods for a specific car.
        Returns booking periods with Pending or Approved status, ordered by start date.

        Args:
            car_id: ID of the car to get booking periods for

        Returns:
            List of booking period dictionaries containing start_date, end_date, and status
        """
        query = """SELECT start_date, end_date, status FROM bookings
                   WHERE car_id = ? AND status IN ('Pending', 'Approved')
                   ORDER BY start_date"""
        return self.execute_query(query, (car_id,))

    def close(self) -> None:
        """
        Close database connection.
        """
        if self._connection:
            self._connection.close()
            self._connection = None
