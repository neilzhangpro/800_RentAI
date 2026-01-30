"""
Main entry point for Car Rental System.
Command-line interface application with menu navigation system.
Uses Rich for beautiful output and questionary for interactive prompts.
"""

from rich.console import Console
import questionary

from managers.user_manager import UserManager
from managers.car_manager import CarManager
from managers.booking_manager import BookingManager
from ui.menu import (
    display_cars_table, display_bookings_table, display_users_table,
    display_welcome_message, display_error_message, display_success_message, display_info_message
)
from ui.prompts import (
    prompt_login, prompt_register, prompt_car_selection,
    prompt_booking_dates, prompt_confirmation,
    prompt_car_details, prompt_update_car_field, prompt_booking_action,
    prompt_select_car, prompt_select_car_field, prompt_select_booking,
    prompt_select_user
)
from utils.auth import Authentication
from config import ROLE_CUSTOMER, ROLE_ADMIN
from managers.AI_manager import AI_Manager
import os
import sqlite3
from config import DB_PATH
from dotenv import load_dotenv
load_dotenv()


# Initialize console and managers
console = Console()
user_manager = UserManager()
car_manager = CarManager()
booking_manager = BookingManager()
auth = Authentication()


def check_api_key() -> bool:
    """
    Check if API key is set in environment variables.
    api_key and api_base must be set
    use AI API proxy platform to get the API key and base URL
    """
    api_key = os.getenv("OPENAI_API_KEY")
    api_base = os.getenv("OPENAI_BASE_URL")
    if api_key is None or api_base is None:
        console.print("[bold red]Error: API key or base URL is not set.[/bold red]")
        console.print("[bold red]Please set the API key and base URL in the environment variables.[/bold red]")
        return False
    return True

def check_and_initialize_database() -> bool:
    """
    Check if database needs initialization and initialize if necessary.
    This function checks for database existence and table integrity before
    deciding whether to run the initialization script.

    Returns:
        True if database is ready, False otherwise
    """
    # Check if database file exists
    db_exists = os.path.exists(DB_PATH)
    # Check if tables exist (even if file exists, tables might be missing)
    tables_exist = check_database_tables()

    # If database file exists and tables exist, no initialization needed
    if db_exists and tables_exist:
        return True

    # If database file exists but tables don't, warn user
    if db_exists and not tables_exist:
        console.print("[yellow]Warning: Database file exists but tables are missing.[/yellow]")
        console.print("[yellow]Reinitializing database...[/yellow]\n")

    # Run the actual database initialization
    return initialize_database()


def initialize_database() -> bool:
    """
    Initialize database by executing SQL script.
    Creates all required tables and inserts sample data.

    Returns:
        True if initialization successful, False otherwise
    """
    console.print("[cyan]Initializing database...[/cyan]")
    
    try:
        sql_script_path = os.path.join(os.path.dirname(__file__), 'init_database.sql')
        
        if not os.path.exists(sql_script_path):
            console.print(f"[bold red]Error: SQL script not found at {sql_script_path}[/bold red]")
            return False
        
        # Read SQL file
        with open(sql_script_path, 'r', encoding='utf-8') as f:
            sql_script = f.read()
        
        # Connect to database
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Execute SQL script
        cursor.executescript(sql_script)
        
        conn.commit()
        conn.close()
        
        console.print("[bold green]✓ Database initialized successfully![/bold green]\n")
        return True
        
    except sqlite3.Error as e:
        console.print(f"[bold red]Database initialization error: {e}[/bold red]")
        if 'conn' in locals():
            conn.close()
        return False
    except Exception as e:
        console.print(f"[bold red]Error during database initialization: {e}[/bold red]")
        return False

def check_database_tables() -> bool:
    """
    Check if database has all required tables.
    
    Returns:
        True if all required tables exist, False otherwise
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Get all table names
        cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name IN ('users', 'cars', 'bookings')
        """)
        
        tables = [row[0] for row in cursor.fetchall()]
        conn.close()
        
        required_tables = {'users', 'cars', 'bookings'}
        existing_tables = set(tables)
        
        return required_tables.issubset(existing_tables)
        
    except sqlite3.Error:
        return False

def main():
    """
    Main application entry point.
    Handles menu navigation and user interaction flow.
    """
    # Initialize database if needed (check first, then init if necessary)
    if not check_and_initialize_database():
        console.print("\n[bold red]Failed to initialize database. Exiting...[/bold red]")
        exit(1)
    # Display welcome message
    display_welcome_message()
    
    # Main application loop
    while True:
        # Check if user is logged in
        current_user = auth.get_current_user()
        
        if current_user is None:
            # Show main menu (login/register)
            handle_main_menu()
        else:
            # Show role-specific menu
            if current_user.get_role() == ROLE_CUSTOMER:
                handle_customer_menu()
            elif current_user.get_role() == ROLE_ADMIN:
                handle_admin_menu()


def handle_main_menu():
    """
    Handle main menu navigation (before login).
    Options: Login, Register, Exit
    """
    choice = questionary.select(
        "Welcome to Car Rental System",
        choices=[
            "Login",
            "Register",
            "Exit"
        ]
    ).ask()
    
    if choice == "Login":
        handle_login()
    elif choice == "Register":
        handle_register()
    elif choice == "Exit":
        console.print("\n[bold blue]Thank you for using Car Rental System![/bold blue]")
        exit(0)


def handle_login():
    """
    Handle user login process.
    Prompts for credentials and authenticates user.
    """
    try:
        # Step 1: Get login credentials from user
        login_data = prompt_login()

        # Check if user cancelled the login process
        if not login_data:
            console.print("\n[yellow]Login cancelled.[/yellow]\n")
            return

        # Step 2: Attempt to authenticate user
        user = user_manager.login(
            username=login_data['username'],
            password=login_data['password']
        )

        # Step 3: Display result based on login outcome
        if user:
            # Login successful
            console.print(f"\n[bold green]✓ Login successful![/bold green]")
            console.print(f"Welcome back, {user.username} ({user.get_role()})!\n")
        else:
            # Login failed
            console.print("\n[bold red]✗ Login failed![/bold red]")
            console.print("[red]Invalid username or password.[/red]\n")

    except Exception as e:
        console.print(f"\n[bold red]Error during login: {str(e)}[/bold red]\n")


def handle_register():
    """
    Handle user registration process.
    Collects user input and creates a new customer account.
    """
    try:
        # Step 1: Get registration details from user prompts
        reg_data = prompt_register()

        # Check if user cancelled the registration process
        if not reg_data:
            console.print("\n[yellow]Registration cancelled.[/yellow]\n")
            return

        # Step 2: Attempt to register user (returns tuple of user and error message)
        user, error_message = user_manager.register_user(
            username=reg_data['username'],
            password=reg_data['password'],
            email=reg_data['email']
        )

        # Step 3: Display result based on registration outcome
        if user:
            # Registration successful
            console.print(f"\n[bold green]✓ Registration successful![/bold green]")
            console.print(f"Welcome, {user.username}! Your user ID is: {user.user_id}\n")

            # Ask if user wants to login immediately
            login_now = questionary.confirm("Would you like to login now?").ask()
            if login_now:
                handle_login()
        else:
            # Registration failed - show specific error message
            console.print("\n[bold red]✗ Registration failed![/bold red]")
            console.print(f"[red]Reason: {error_message}[/red]\n")

    except Exception as e:
        console.print(f"\n[bold red]Error during registration: {str(e)}[/bold red]\n")


def handle_customer_menu():
    """
    Handle customer menu navigation.
    Options: View Cars, Make Booking, View Bookings, Cancel Booking, Logout
    """
    choices_without_AI = [
        "View Available Cars",
        "Make a Booking",
        "View My Bookings",
        "Cancel Booking",
        "Logout"
    ]
    choices_with_AI = [
        "View Available Cars",
        "Make a Booking",
        "View My Bookings",
        "Cancel Booking",
        "Using ChatBot to Assist",
        "Logout"
    ]
    choice = questionary.select(
        "Customer Menu",
        choices_with_AI if check_api_key() else choices_without_AI,
    ).ask()
    
    if choice == "View Available Cars":
        handle_view_available_cars()
    elif choice == "Make a Booking":
        handle_make_booking()
    elif choice == "View My Bookings":
        handle_view_my_bookings()
    elif choice == "Cancel Booking":
        handle_cancel_booking()
    elif choice == "Using ChatBot to Assist":
        handle_chatbot_assistance()
    elif choice == "Logout":
        handle_logout()

def typewriter_print(text: str, delay: float = 0.02, color: str = "green"):
    """
    Print text with typewriter effect.

    Args:
        text: Text to print
        delay: Delay between characters in seconds
        color: Color for the text
    """
    import time
    import sys
    for char in text:
        sys.stdout.write(f"\033[92m{char}\033[0m" if color == "green" else char)
        sys.stdout.flush()
        time.sleep(delay)


def handle_chatbot_assistance():
    """
    Handle chatbot assistance using AI.
    Provides an interactive conversation with the AI assistant.
    Uses different colors for user and AI messages with typewriter effect.
    """
    import time
    import sys

    console.print("\n[bold cyan]═══ ChatBot Assistance ═══[/bold cyan]")
    console.print("[dim]Tips: Ask me anything about the car rental system![/dim]")
    console.print("[dim]Type 'exit' to end the conversation.[/dim]\n")

    # Welcome message with typewriter effect
    console.print("[bold magenta]RentAI:[/bold magenta] ", end="")
    welcome_msg = "Hi! I'm RentAI, your AI assistant for the car rental system. How can I help you today?"
    for char in welcome_msg:
        sys.stdout.write(f"\033[95m{char}\033[0m")  # Magenta color
        sys.stdout.flush()
        time.sleep(0.02)
    print("\n")

    # Initialize AI manager
    current_user = auth.get_current_user()
    if not current_user:
        console.print("[bold red]Error: You must be logged in to use the chatbot.[/bold red]\n")
        return
    ai_manager = AI_Manager(current_user.user_id)

    while True:
        # Get user input with cyan color prompt
        console.print("[bold cyan]You:[/bold cyan] ", end="")
        user_input = input()

        # Check if user wants to exit
        if not user_input or user_input.lower() == "exit":
            console.print("[bold magenta]RentAI:[/bold magenta] ", end="")
            goodbye_msg = "Goodbye! Feel free to come back if you have more questions."
            for char in goodbye_msg:
                sys.stdout.write(f"\033[95m{char}\033[0m")
                sys.stdout.flush()
                time.sleep(0.02)
            print("\n")
            break

        try:
            # Display AI response with typewriter effect
            console.print("[bold magenta]RentAI:[/bold magenta] ", end="")
            last_content = ""

            for content in ai_manager.generate_response_stream(user_input):
                # Only output new content (avoid duplicates)
                if content and content != last_content:
                    # Calculate incremental content
                    if content.startswith(last_content):
                        new_text = content[len(last_content):]
                    else:
                        new_text = content

                    # Typewriter effect for each new character
                    for char in new_text:
                        sys.stdout.write(f"\033[95m{char}\033[0m")  # Magenta color
                        sys.stdout.flush()
                        time.sleep(0.015)  # Typewriter delay

                    last_content = content
            print("\n")
        except Exception as e:
            console.print(f"\n[bold red]Error: Unable to get response. {str(e)}[/bold red]\n")

def handle_view_available_cars():
    """
    Display all available cars to customer.
    Shows only cars that are currently available for rental.
    """
    try:
        console.print("\n[bold cyan]═══ Available Cars for Rental ═══[/bold cyan]")

        # Step 1: Get available cars from database
        cars = car_manager.get_available_cars()

        # Step 2: Display cars in a formatted table
        display_cars_table(cars)

        # Step 3: Show count
        if cars:
            console.print(f"[dim]{len(cars)} car(s) available for rental[/dim]\n")

        # Step 4: Wait for user to press Enter to continue
        questionary.press_any_key_to_continue(
            message="Press any key to continue..."
        ).ask()

    except Exception as e:
        console.print(f"\n[bold red]Error viewing available cars: {str(e)}[/bold red]\n")


def handle_make_booking():
    """
    Handle customer booking creation process.
    Guides customer through car selection, date entry, and booking confirmation.
    """
    try:
        console.print("\n[bold cyan]═══ Make a Booking ═══[/bold cyan]\n")

        # Step 1: Get current user (customer)
        current_user = auth.get_current_user()
        if not current_user:
            console.print("[bold red]Error: You must be logged in to make a booking.[/bold red]\n")
            return

        # Step 2: Get available cars
        available_cars = car_manager.get_available_cars()
        if not available_cars:
            console.print("[yellow]No cars are currently available for booking.[/yellow]\n")
            return

        # Step 3: Display available cars
        display_cars_table(available_cars)

        # Step 4: Let customer select a car
        selected_car = prompt_car_selection(available_cars)
        if not selected_car:
            console.print("\n[yellow]Booking cancelled.[/yellow]\n")
            return

        # Step 5: Get rental dates
        console.print(f"\n[cyan]Selected: {selected_car.get_display_name()}[/cyan]")
        console.print(f"[dim]Rental period: {selected_car.min_rent_period} - {selected_car.max_rent_period} days[/dim]\n")

        dates = prompt_booking_dates()
        if not dates:
            console.print("\n[yellow]Booking cancelled.[/yellow]\n")
            return

        # Step 6: Calculate rental fee breakdown with GST
        fee_breakdown = booking_manager.calculate_fee_breakdown(
            selected_car.daily_rate,
            dates["start_date"],
            dates["end_date"]
        )

        # Step 7: Show booking summary with fee breakdown
        console.print("\n[bold]Booking Summary:[/bold]")
        console.print(f"  Car: {selected_car.get_display_name()}")
        console.print(f"  Start Date: {dates['start_date']}")
        console.print(f"  End Date: {dates['end_date']}")
        console.print(f"  Duration: {fee_breakdown['rental_days']} day(s)")

        # Display fee breakdown
        console.print("\n[bold]Fee Breakdown:[/bold]")
        console.print(f"  Daily Rate:    ${fee_breakdown['daily_rate']:.2f}")
        console.print(f"  × {fee_breakdown['rental_days']} day(s)")
        console.print(f"  ─────────────────────")
        console.print(f"  Subtotal:      ${fee_breakdown['subtotal']:.2f}")
        console.print(f"  GST ({int(fee_breakdown['gst_rate'] * 100)}%):       ${fee_breakdown['gst']:.2f}")
        console.print(f"  ─────────────────────")
        console.print(f"  [bold green]Total:         ${fee_breakdown['total']:.2f}[/bold green]\n")

        # Step 8: Confirm booking
        if not prompt_confirmation("Confirm this booking?"):
            console.print("\n[yellow]Booking cancelled.[/yellow]\n")
            return

        # Step 9: Create booking
        booking, error = booking_manager.create_booking(
            customer=current_user,
            car=selected_car,
            start_date=dates["start_date"],
            end_date=dates["end_date"]
        )

        # Step 10: Display result
        if booking:
            console.print(f"\n[bold green]✓ Booking created successfully![/bold green]")
            console.print(f"Booking ID: {booking.booking_id}")
            console.print(f"Status: {booking.status}")
            console.print("[dim]Your booking is pending admin approval.[/dim]\n")
        else:
            console.print(f"\n[bold red]✗ Failed to create booking![/bold red]")
            console.print(f"[red]Reason: {error}[/red]\n")

    except Exception as e:
        console.print(f"\n[bold red]Error creating booking: {str(e)}[/bold red]\n")


def handle_view_my_bookings():
    """
    Display current customer's booking history.
    Shows all bookings made by the logged-in customer.
    """
    try:
        console.print("\n[bold cyan]═══ My Bookings ═══[/bold cyan]")

        # Step 1: Get current user
        current_user = auth.get_current_user()
        if not current_user:
            console.print("[bold red]Error: You must be logged in.[/bold red]\n")
            return

        # Step 2: Get customer's bookings
        bookings = booking_manager.get_bookings_by_customer(current_user.user_id)

        # Step 3: Display bookings table
        display_bookings_table(bookings)

        # Step 4: Show summary
        if bookings:
            pending = sum(1 for b in bookings if b.status == "Pending")
            approved = sum(1 for b in bookings if b.status == "Approved")
            rejected = sum(1 for b in bookings if b.status == "Rejected")
            cancelled = sum(1 for b in bookings if b.status == "Cancelled")

            console.print(f"[dim]Total: {len(bookings)} booking(s) | "
                         f"Pending: {pending} | Approved: {approved} | "
                         f"Rejected: {rejected} | Cancelled: {cancelled}[/dim]\n")

        # Step 5: Wait for user input
        questionary.press_any_key_to_continue(
            message="Press any key to continue..."
        ).ask()

    except Exception as e:
        console.print(f"\n[bold red]Error viewing bookings: {str(e)}[/bold red]\n")


def handle_cancel_booking():
    """
    Handle customer booking cancellation.
    Allows customers to cancel their pending bookings.
    """
    try:
        console.print("\n[bold cyan]═══ Cancel Booking ═══[/bold cyan]")

        # Step 1: Get current user
        current_user = auth.get_current_user()
        if not current_user:
            console.print("[bold red]Error: You must be logged in.[/bold red]\n")
            return

        # Step 2: Get customer's pending bookings only
        all_bookings = booking_manager.get_bookings_by_customer(current_user.user_id)
        pending_bookings = [b for b in all_bookings if b.status == "Pending"]

        if not pending_bookings:
            console.print("\n[yellow]You have no pending bookings to cancel.[/yellow]")
            console.print("[dim]Only pending bookings can be cancelled.[/dim]\n")
            questionary.press_any_key_to_continue(
                message="Press any key to continue..."
            ).ask()
            return

        # Step 3: Display pending bookings
        console.print("\n[bold]Your Pending Bookings:[/bold]\n")
        display_bookings_table(pending_bookings)

        # Step 4: Let customer select a booking to cancel
        selected_booking_id = prompt_select_booking(pending_bookings)
        if not selected_booking_id:
            console.print("\n[yellow]Cancellation aborted.[/yellow]\n")
            return

        # Step 5: Get the selected booking object
        selected_booking = booking_manager.get_booking_by_id(selected_booking_id)
        if not selected_booking:
            console.print("\n[bold red]Error: Booking not found.[/bold red]\n")
            return

        # Step 6: Show booking details
        console.print(f"\n[bold yellow]Booking to cancel:[/bold yellow]")
        console.print(f"  Booking ID: {selected_booking.booking_id}")
        console.print(f"  Car: {selected_booking.car.get_display_name()}")
        console.print(f"  Dates: {selected_booking.start_date} to {selected_booking.end_date}")
        console.print(f"  Total Fee: ${selected_booking.total_fee:.2f}")

        # Step 7: Confirm cancellation
        if not prompt_confirmation("\nAre you sure you want to cancel this booking?"):
            console.print("\n[yellow]Cancellation aborted.[/yellow]\n")
            return

        # Step 8: Cancel the booking
        success, error = booking_manager.cancel_booking(
            booking_id=selected_booking.booking_id,
            user_id=current_user.user_id,
            is_admin=False
        )

        # Step 9: Display result
        if success:
            console.print(f"\n[bold green]✓ Booking cancelled successfully![/bold green]\n")
        else:
            console.print(f"\n[bold red]✗ Failed to cancel booking![/bold red]")
            console.print(f"[red]Reason: {error}[/red]\n")

    except Exception as e:
        console.print(f"\n[bold red]Error cancelling booking: {str(e)}[/bold red]\n")


def handle_create_admin():
    """
    Handle creating a new admin account by current admin.
    Only accessible when logged in as an administrator.
    """
    try:
        # Step 1: Verify current user is logged in and is an admin
        current_user = auth.get_current_user()
        if not current_user:
            console.print("\n[bold red]Error: You must be logged in to create an admin account.[/bold red]\n")
            return

        # Check if current user has admin privileges
        if current_user.get_role() != ROLE_ADMIN:
            console.print("\n[bold red]Error: Only administrators can create admin accounts.[/bold red]\n")
            return

        # Step 2: Get new admin details from prompts
        from ui.prompts import prompt_create_admin
        admin_data = prompt_create_admin()

        # Check if user cancelled the operation
        if not admin_data:
            console.print("\n[yellow]Admin creation cancelled.[/yellow]\n")
            return

        # Step 3: Create the new admin account
        new_admin, error_message = user_manager.create_admin_user(
            username=admin_data['username'],
            password=admin_data['password'],
            email=admin_data['email'],
            created_by_admin_id=current_user.user_id
        )

        # Step 4: Display result based on creation outcome
        if new_admin:
            # Admin creation successful
            console.print(f"\n[bold green]✓ Admin account created successfully![/bold green]")
            console.print(f"New admin username: {new_admin.username}")
            console.print(f"New admin ID: {new_admin.user_id}\n")
        else:
            # Admin creation failed - show specific error message
            console.print("\n[bold red]✗ Failed to create admin account![/bold red]")
            console.print(f"[red]Reason: {error_message}[/red]\n")

    except Exception as e:
        console.print(f"\n[bold red]Error during admin creation: {str(e)}[/bold red]\n")

def handle_admin_menu():
    """
    Handle admin menu navigation.
    Options: Car Management, Booking Management, User Management, Logout
    """
    choice = questionary.select(
        "Admin Menu",
        choices=[
            "Add Car",
            "Update Car",
            "Delete Car",
            "View All Cars",
            "View All Bookings",
            "Manage Bookings (Approve/Reject)",
            "View All Users",
            "Delete User",
            "Create New Admin Account",
            "Logout"
        ]
    ).ask()

    if choice == "Add Car":
        handle_add_car()
    elif choice == "Update Car":
        handle_update_car()
    elif choice == "Delete Car":
        handle_delete_car()
    elif choice == "View All Cars":
        handle_view_all_cars()
    elif choice == "View All Bookings":
        handle_view_all_bookings()
    elif choice == "Manage Bookings (Approve/Reject)":
        handle_manage_bookings()
    elif choice == "View All Users":
        handle_view_all_users()
    elif choice == "Delete User":
        handle_delete_user()
    elif choice == "Create New Admin Account":
        handle_create_admin()
    elif choice == "Logout":
        handle_logout()


def handle_add_car():
    """
    Handle adding a new car to inventory.
    Prompts admin for car details and creates new car record.
    """
    try:
        console.print("\n[bold cyan]═══ Add New Car ═══[/bold cyan]\n")

        # Step 1: Get car details from admin input
        car_details = prompt_car_details()

        # Check if admin cancelled the operation
        if not car_details:
            console.print("\n[yellow]Add car cancelled.[/yellow]\n")
            return

        # Step 2: Attempt to add the car using CarManager
        car, error_message = car_manager.add_car(car_details)

        # Step 3: Display result based on outcome
        if car:
            # Car added successfully
            console.print(f"\n[bold green]✓ Car added successfully![/bold green]")
            console.print(f"Car ID: {car.car_id}")
            console.print(f"Details: {car.make} {car.model} ({car.year})")
            console.print(f"Daily Rate: ${car.daily_rate:.2f}\n")
        else:
            # Failed to add car - show error message
            console.print(f"\n[bold red]✗ Failed to add car![/bold red]")
            console.print(f"[red]Reason: {error_message}[/red]\n")

    except Exception as e:
        console.print(f"\n[bold red]Error adding car: {str(e)}[/bold red]\n")


def handle_update_car():
    """
    Handle updating an existing car's information.
    Allows admin to select a car and update individual fields.
    """
    try:
        console.print("\n[bold cyan]═══ Update Car ═══[/bold cyan]\n")

        # Step 1: Get all cars and display them
        cars = car_manager.get_all_cars()
        if not cars:
            console.print("[yellow]No cars in the system to update.[/yellow]\n")
            return

        display_cars_table(cars)

        # Step 2: Prompt admin to select a car
        selected_car_id = prompt_select_car(cars)
        if not selected_car_id:
            console.print("\n[yellow]Update cancelled.[/yellow]\n")
            return

        # Step 3: Get the selected car details
        selected_car = car_manager.get_car_by_id(selected_car_id)
        if not selected_car:
            console.print("\n[bold red]Car not found.[/bold red]\n")
            return

        # Step 4: Collect updates for multiple fields
        updates = {}
        car_details = selected_car.get_details()

        console.print(f"\n[cyan]Updating: {selected_car.get_display_name()}[/cyan]")
        console.print("[dim]Select fields to update. Choose 'Done' when finished.[/dim]\n")

        while True:
            # Show field selection menu
            field = prompt_select_car_field()

            if field is None or field == 'cancel':
                # User cancelled
                console.print("\n[yellow]Update cancelled. No changes saved.[/yellow]\n")
                return

            if field == 'done':
                # User finished selecting fields
                break

            # Get current value for the selected field
            current_value = car_details.get(field)

            # Prompt for new value
            new_value = prompt_update_car_field(field, current_value)

            if new_value is not None:
                updates[field] = new_value
                console.print(f"[green]✓ {field} will be updated to: {new_value}[/green]")

        # Step 5: Apply updates if any were made
        if not updates:
            console.print("\n[yellow]No changes to save.[/yellow]\n")
            return

        # Show summary of changes
        console.print("\n[bold]Changes to be applied:[/bold]")
        for field, value in updates.items():
            console.print(f"  • {field}: {value}")

        # Confirm before saving
        if not prompt_confirmation("\nSave these changes?"):
            console.print("\n[yellow]Update cancelled.[/yellow]\n")
            return

        # Step 6: Update the car in database
        success, error_message = car_manager.update_car(selected_car_id, updates)

        if success:
            console.print(f"\n[bold green]✓ Car updated successfully![/bold green]\n")
        else:
            console.print(f"\n[bold red]✗ Failed to update car![/bold red]")
            console.print(f"[red]Reason: {error_message}[/red]\n")

    except Exception as e:
        console.print(f"\n[bold red]Error updating car: {str(e)}[/bold red]\n")


def handle_delete_car():
    """
    Handle deleting a car from inventory.
    Shows confirmation before deletion and checks for active bookings.
    """
    try:
        console.print("\n[bold cyan]═══ Delete Car ═══[/bold cyan]\n")

        # Step 1: Get all cars and display them
        cars = car_manager.get_all_cars()
        if not cars:
            console.print("[yellow]No cars in the system to delete.[/yellow]\n")
            return

        display_cars_table(cars)

        # Step 2: Prompt admin to select a car
        selected_car_id = prompt_select_car(cars)
        if not selected_car_id:
            console.print("\n[yellow]Delete cancelled.[/yellow]\n")
            return

        # Step 3: Get the selected car for confirmation display
        selected_car = car_manager.get_car_by_id(selected_car_id)
        if not selected_car:
            console.print("\n[bold red]Car not found.[/bold red]\n")
            return

        # Step 4: Show car details and ask for confirmation
        console.print(f"\n[bold yellow]Warning: You are about to delete:[/bold yellow]")
        console.print(f"  Car ID: {selected_car.car_id}")
        console.print(f"  Details: {selected_car.get_display_name()}")
        console.print(f"  Daily Rate: ${selected_car.daily_rate:.2f}")
        console.print(f"\n[red]This action cannot be undone![/red]")

        if not prompt_confirmation("\nAre you sure you want to delete this car?"):
            console.print("\n[yellow]Delete cancelled.[/yellow]\n")
            return

        # Step 5: Attempt to delete the car
        success, error_message = car_manager.delete_car(selected_car_id)

        if success:
            console.print(f"\n[bold green]✓ Car deleted successfully![/bold green]\n")
        else:
            console.print(f"\n[bold red]✗ Failed to delete car![/bold red]")
            console.print(f"[red]Reason: {error_message}[/red]\n")

    except Exception as e:
        console.print(f"\n[bold red]Error deleting car: {str(e)}[/bold red]\n")


def handle_view_all_cars():
    """
    Display all cars in inventory (admin view).
    Shows complete car inventory with all details.
    """
    try:
        console.print("\n[bold cyan]═══ All Cars in Inventory ═══[/bold cyan]")

        # Step 1: Get all cars from database
        cars = car_manager.get_all_cars()

        # Step 2: Display cars in a formatted table
        display_cars_table(cars)

        # Step 3: Show summary statistics
        if cars:
            total_cars = len(cars)
            available_cars = sum(1 for car in cars if car.is_available)
            rented_cars = total_cars - available_cars

            console.print(f"[dim]Total: {total_cars} cars | "
                         f"Available: {available_cars} | "
                         f"Rented: {rented_cars}[/dim]\n")

        # Step 4: Wait for user to press Enter to continue
        questionary.press_any_key_to_continue(
            message="Press any key to continue..."
        ).ask()

    except Exception as e:
        console.print(f"\n[bold red]Error viewing cars: {str(e)}[/bold red]\n")


def handle_view_all_bookings():
    """
    Display all bookings in the system (admin view).
    Shows all bookings with status summary.
    """
    try:
        console.print("\n[bold cyan]═══ All Bookings ═══[/bold cyan]")

        # Step 1: Get all bookings from database
        bookings = booking_manager.get_all_bookings()

        # Step 2: Display bookings in a formatted table
        display_bookings_table(bookings)

        # Step 3: Show summary statistics
        if bookings:
            total = len(bookings)
            pending = sum(1 for b in bookings if b.status == "Pending")
            approved = sum(1 for b in bookings if b.status == "Approved")
            rejected = sum(1 for b in bookings if b.status == "Rejected")

            # Calculate total revenue from approved bookings
            total_revenue = sum(b.total_fee for b in bookings if b.status == "Approved")

            console.print(f"[dim]Total: {total} booking(s) | "
                         f"Pending: {pending} | Approved: {approved} | "
                         f"Rejected: {rejected}[/dim]")
            console.print(f"[dim]Total Revenue (Approved): ${total_revenue:.2f}[/dim]\n")

        # Step 4: Wait for user to press Enter to continue
        questionary.press_any_key_to_continue(
            message="Press any key to continue..."
        ).ask()

    except Exception as e:
        console.print(f"\n[bold red]Error viewing bookings: {str(e)}[/bold red]\n")


def handle_manage_bookings():
    """
    Handle approving/rejecting pending bookings.
    Allows admin to approve or reject booking requests.
    """
    try:
        console.print("\n[bold cyan]═══ Manage Bookings ═══[/bold cyan]")

        # Step 1: Get current admin user
        current_user = auth.get_current_user()
        if not current_user:
            console.print("[bold red]Error: You must be logged in.[/bold red]\n")
            return

        # Step 2: Get pending bookings
        pending_bookings = booking_manager.get_pending_bookings()

        # Step 3: Check if there are pending bookings
        if not pending_bookings:
            console.print("\n[yellow]No pending bookings to manage.[/yellow]\n")
            questionary.press_any_key_to_continue(
                message="Press any key to continue..."
            ).ask()
            return

        # Step 4: Display pending bookings
        console.print(f"\n[bold]Pending Bookings ({len(pending_bookings)}):[/bold]")
        display_bookings_table(pending_bookings)

        # Step 5: Prompt admin to select a booking
        selected_booking_id = prompt_select_booking(pending_bookings)
        if not selected_booking_id:
            console.print("\n[yellow]Operation cancelled.[/yellow]\n")
            return

        # Step 6: Get the selected booking details
        selected_booking = booking_manager.get_booking_by_id(selected_booking_id)
        if not selected_booking:
            console.print("\n[bold red]Booking not found.[/bold red]\n")
            return

        # Step 7: Show booking details
        console.print(f"\n[bold]Booking Details:[/bold]")
        console.print(f"  Booking ID: {selected_booking.booking_id}")
        console.print(f"  Customer: {selected_booking.customer.username}")
        console.print(f"  Car: {selected_booking.car.get_display_name()}")
        console.print(f"  Period: {selected_booking.start_date} to {selected_booking.end_date}")
        console.print(f"  Total Fee: ${selected_booking.total_fee:.2f}")
        console.print(f"  Status: {selected_booking.status}\n")

        # Step 8: Prompt for action (approve/reject)
        action = prompt_booking_action(selected_booking_id)
        if not action:
            console.print("\n[yellow]Operation cancelled.[/yellow]\n")
            return

        # Step 9: Execute the action
        if action == "approve":
            # Approve the booking
            success, error = booking_manager.approve_booking(
                selected_booking_id,
                current_user.user_id
            )

            if success:
                console.print(f"\n[bold green]✓ Booking approved successfully![/bold green]")
                console.print(f"Car '{selected_booking.car.get_display_name()}' is now marked as rented.\n")
            else:
                console.print(f"\n[bold red]✗ Failed to approve booking![/bold red]")
                console.print(f"[red]Reason: {error}[/red]\n")

        elif action == "reject":
            # Confirm rejection
            if not prompt_confirmation("Are you sure you want to reject this booking?"):
                console.print("\n[yellow]Rejection cancelled.[/yellow]\n")
                return

            # Reject the booking
            success, error = booking_manager.reject_booking(
                selected_booking_id,
                current_user.user_id
            )

            if success:
                console.print(f"\n[bold green]✓ Booking rejected.[/bold green]")
                console.print(f"The customer will be notified of the rejection.\n")
            else:
                console.print(f"\n[bold red]✗ Failed to reject booking![/bold red]")
                console.print(f"[red]Reason: {error}[/red]\n")

    except Exception as e:
        console.print(f"\n[bold red]Error managing bookings: {str(e)}[/bold red]\n")


def handle_view_all_users():
    """
    Display all users in the system (admin view).
    Shows all user accounts with role information.
    """
    try:
        console.print("\n[bold cyan]═══ All Users ═══[/bold cyan]")

        # Step 1: Get all users from database
        users = user_manager.get_all_users()

        # Step 2: Display users in a formatted table
        display_users_table(users)

        # Step 3: Show summary statistics
        if users:
            total = len(users)
            admins = sum(1 for u in users if u.get_role() == "Admin")
            customers = sum(1 for u in users if u.get_role() == "Customer")

            console.print(f"[dim]Total: {total} user(s) | "
                         f"Admins: {admins} | Customers: {customers}[/dim]\n")

        # Step 4: Wait for user to press Enter to continue
        questionary.press_any_key_to_continue(
            message="Press any key to continue..."
        ).ask()

    except Exception as e:
        console.print(f"\n[bold red]Error viewing users: {str(e)}[/bold red]\n")


def handle_delete_user():
    """
    Handle deleting a user from the system.
    Shows user list, allows selection, and confirms deletion.
    """
    try:
        console.print("\n[bold cyan]═══ Delete User ═══[/bold cyan]")

        # Step 1: Get current admin user
        current_user = auth.get_current_user()
        if not current_user:
            console.print("[bold red]Error: You must be logged in.[/bold red]\n")
            return

        # Step 2: Get all users
        users = user_manager.get_all_users()

        # Step 3: Filter out admin accounts (can't be deleted) and current user
        deletable_users = [
            u for u in users
            if u.get_role() != "Admin" and u.user_id != current_user.user_id
        ]

        if not deletable_users:
            console.print("\n[yellow]No users available for deletion.[/yellow]")
            console.print("[dim]Note: Admin accounts cannot be deleted.[/dim]\n")
            questionary.press_any_key_to_continue(
                message="Press any key to continue..."
            ).ask()
            return

        # Step 4: Display deletable users
        console.print(f"\n[bold]Customer Accounts ({len(deletable_users)}):[/bold]")
        display_users_table(deletable_users)

        # Step 5: Prompt admin to select a user
        selected_user_id = prompt_select_user(deletable_users)
        if not selected_user_id:
            console.print("\n[yellow]Operation cancelled.[/yellow]\n")
            return

        # Step 6: Get the selected user details
        selected_user_data = user_manager.get_user_by_id(selected_user_id)
        if not selected_user_data:
            console.print("\n[bold red]User not found.[/bold red]\n")
            return

        # Step 7: Show user details and confirmation
        console.print(f"\n[bold yellow]Warning: You are about to delete:[/bold yellow]")
        console.print(f"  User ID: {selected_user_data['user_id']}")
        console.print(f"  Username: {selected_user_data['username']}")
        console.print(f"  Email: {selected_user_data['email']}")
        console.print(f"\n[red]This action cannot be undone![/red]")

        if not prompt_confirmation("\nAre you sure you want to delete this user?"):
            console.print("\n[yellow]Deletion cancelled.[/yellow]\n")
            return

        # Step 8: Delete the user
        success, error = user_manager.delete_user(
            selected_user_id,
            current_user.user_id
        )

        if success:
            console.print(f"\n[bold green]✓ User deleted successfully![/bold green]\n")
        else:
            console.print(f"\n[bold red]✗ Failed to delete user![/bold red]")
            console.print(f"[red]Reason: {error}[/red]\n")

    except Exception as e:
        console.print(f"\n[bold red]Error deleting user: {str(e)}[/bold red]\n")


def handle_logout():
    """
    Handle user logout.
    """
    user_manager.logout()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("\n\n[bold yellow]Application interrupted by user.[/bold yellow]")
        exit(0)
    except Exception as e:
        console.print(f"\n[bold red]An error occurred: {str(e)}[/bold red]")
        exit(1)
