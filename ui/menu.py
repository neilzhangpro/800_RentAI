"""
Menu display module for Car Rental System.
Uses Rich library for beautiful terminal output and tables.
"""

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich.columns import Columns
from rich.align import Align
from rich import box
from typing import List, TYPE_CHECKING

if TYPE_CHECKING:
    from models.car import Car
    from models.booking import Booking
    from models.user import User

from models.car import Car
from models.booking import Booking
from models.user import User
from managers.booking_manager import BookingManager


# Initialize Rich console
console = Console()


def display_cars_table(cars: List['Car'], show_booking_periods: bool = True) -> None:
    """
    Display a table of cars using Rich library.
    Shows all car information in a formatted table with optional booking periods.

    Args:
        cars: List of Car objects to display
        show_booking_periods: Whether to show booked periods for each car (default: True)
    """
    # Check if there are cars to display
    if not cars:
        console.print("\n[yellow]No cars found in the system.[/yellow]\n")
        return

    # Create Rich Table with styling - consistent width
    table = Table(
        title="Car Inventory",
        show_header=True,
        header_style="bold cyan",
        border_style="blue",
        show_lines=True,
        width=100
    )

    # Add columns with left alignment (default)
    table.add_column("ID", style="dim", width=12)
    table.add_column("Make", style="bright_white", width=10)
    table.add_column("Model", style="bright_white", width=12)
    table.add_column("Year", width=6)
    table.add_column("Mileage", width=10)
    table.add_column("Min", width=5)
    table.add_column("Max", width=5)
    table.add_column("Daily Rate", style="green", width=10)
    table.add_column("Available", width=10)

    # Add rows for each car
    for car in cars:
        # Format availability status with color
        if car.is_available:
            availability = "[bold green]Yes[/bold green]"
        else:
            availability = "[bold red]No[/bold red]"

        # Format mileage with comma separator
        mileage_str = f"{car.mileage:,.0f} km"

        # Format daily rate as currency
        rate_str = f"${car.daily_rate:.2f}"

        # Add row to table
        table.add_row(
            car.car_id,
            car.make,
            car.model,
            str(car.year),
            mileage_str,
            str(car.min_rent_period),
            str(car.max_rent_period),
            rate_str,
            availability
        )

    # Print table with some padding
    console.print()
    console.print(table)

    # Display booking periods if requested
    if show_booking_periods:
        booking_manager = BookingManager()
        has_any_bookings = False

        # Create booking periods table
        booking_table = Table(
            title="Existing Booking Periods",
            show_header=True,
            header_style="bold yellow",
            border_style="yellow",
            show_lines=True,
            width=100
        )
        booking_table.add_column("Car ID", style="dim", width=15)
        booking_table.add_column("Car", style="bright_white", width=25)
        booking_table.add_column("Booked Periods", style="cyan", width=55)

        for car in cars:
            booked_periods = booking_manager.get_car_booked_periods(car.car_id)
            if booked_periods:
                has_any_bookings = True
                # Format booking periods
                periods = []
                for p in booked_periods:
                    status_color = "green" if p['status'] == 'Approved' else "yellow"
                    periods.append(f"{p['start_date']} ~ {p['end_date']} ([{status_color}]{p['status']}[/{status_color}])")
                periods_str = "\n".join(periods)
                booking_table.add_row(
                    car.car_id,
                    f"{car.make} {car.model}",
                    periods_str
                )

        if has_any_bookings:
            console.print()
            console.print(booking_table)
        else:
            console.print("\n[dim]No existing bookings for any cars.[/dim]")

    console.print()


def display_bookings_table(bookings: List['Booking']) -> None:
    """
    Display a table of bookings using Rich library.
    Shows all booking information in a formatted table with status colors.

    Args:
        bookings: List of Booking objects to display
    """
    # Check if there are bookings to display
    if not bookings:
        console.print("\n[yellow]No bookings found.[/yellow]\n")
        return

    # Create Rich Table with styling - use expand to fit terminal width
    table = Table(
        title="Booking Records",
        show_header=True,
        header_style="bold cyan",
        border_style="blue",
        show_lines=True,
        expand=True
    )

    # Add columns - optimized widths to fit all columns including Status
    table.add_column("Booking ID", style="dim", width=10, no_wrap=True)
    table.add_column("Customer", style="bright_white", width=9)
    table.add_column("Car", style="bright_white", width=13)
    table.add_column("Start", width=10)
    table.add_column("End", width=10)
    table.add_column("Fee", style="green", width=7)
    table.add_column("Status", width=12)

    # Add rows for each booking
    for booking in bookings:
        # Format status with color based on value
        status = booking.status
        if status == "Approved":
            status_display = "[bold green]Approved[/bold green]"
        elif status == "Rejected":
            status_display = "[bold red]Rejected[/bold red]"
        elif status == "Cancelled":
            status_display = "[bold magenta]Cancelled[/bold magenta]"
        else:  # Pending
            status_display = "[bold yellow]Pending[/bold yellow]"

        # Format car display
        car_display = f"{booking.car.make} {booking.car.model}"

        # Format fee as currency
        fee_str = f"${booking.total_fee:.2f}"

        # Format dates
        start_str = booking.start_date.strftime("%Y-%m-%d")
        end_str = booking.end_date.strftime("%Y-%m-%d")

        # Add row to table (truncate booking_id to first 8 chars for display)
        table.add_row(
            booking.booking_id[:10],
            booking.customer.username,
            car_display,
            start_str,
            end_str,
            fee_str,
            status_display
        )

    # Print table with some padding
    console.print()
    console.print(table)
    console.print()


def display_users_table(users: List['User']) -> None:
    """
    Display a table of users using Rich library.
    Shows all user information in a formatted table.

    Args:
        users: List of User objects to display
    """
    # Check if there are users to display
    if not users:
        console.print("\n[yellow]No users found in the system.[/yellow]\n")
        return

    # Create Rich Table with styling - consistent width
    table = Table(
        title="User Accounts",
        show_header=True,
        header_style="bold cyan",
        border_style="blue",
        show_lines=True,
        width=100
    )

    # Add columns with left alignment (default)
    table.add_column("User ID", style="dim", width=16)
    table.add_column("Username", style="bright_white", width=20)
    table.add_column("Email", style="bright_white", width=30)
    table.add_column("Role", width=12)

    # Add rows for each user
    for user in users:
        # Format role with color based on value
        role = user.get_role()
        if role == "Admin":
            role_display = "[bold magenta]Admin[/bold magenta]"
        else:
            role_display = "[bold cyan]Customer[/bold cyan]"

        # Add row to table
        table.add_row(
            user.user_id,
            user.username,
            user.email,
            role_display
        )

    # Print table with some padding
    console.print()
    console.print(table)
    console.print()


def display_welcome_message() -> None:
    """
    Display welcome message when application starts.
    Beautiful CUI welcome interface using Rich library.
    All elements are left-aligned with consistent width (100 chars).
    """

    # Clear screen (optional, creates clean start)
    console.clear()

    # Title panel - left aligned, width 100
    title_panel = Panel(
        Text.from_markup("[bold bright_yellow]🚗  CAR RENTAL SYSTEM  🚗[/bold bright_yellow]"),
        box=box.DOUBLE,
        border_style="cyan",
        title="[bold cyan]Car Rental System[/bold cyan]",
        title_align="left",
        padding=(1, 2),
        width=100
    )

    # Welcome message panel - left aligned, width 100
    welcome_table = Table.grid(padding=(0, 2))
    welcome_table.add_column(style="bright_white", width=20)
    welcome_table.add_column(style="cyan")

    welcome_table.add_row("Application", "Car Rental Management System")
    welcome_table.add_row("Description", "Manage your car rentals with ease")
    welcome_table.add_row("Features", "Professional • Secure • User-Friendly")

    welcome_panel = Panel(
        welcome_table,
        box=box.ROUNDED,
        border_style="bright_cyan",
        title="[bold yellow]Welcome[/bold yellow]",
        title_align="left",
        padding=(1, 2),
        width=100
    )

    # System information panel - left aligned
    info_table = Table.grid(padding=(0, 2))
    info_table.add_column(style="cyan", width=3)
    info_table.add_column(style="dim", width=12)
    info_table.add_column(style="bright_white")

    info_table.add_row("📋", "System", "Command Line Interface")
    info_table.add_row("🔐", "Security", "Password Protected")
    info_table.add_row("👥", "Roles", "Customer | Administrator")
    info_table.add_row("🚙", "Features", "Car Management & Booking")
    info_table.add_row("💰", "Tax", "GST 15% Included")

    info_panel = Panel(
        info_table,
        box=box.ROUNDED,
        border_style="blue",
        title="[bold blue]System Info[/bold blue]",
        title_align="left",
        padding=(1, 2),
        width=48
    )

    # Demo accounts panel - left aligned
    demo_table = Table.grid(padding=(0, 2))
    demo_table.add_column(style="cyan", width=3)
    demo_table.add_column(style="magenta", width=12)
    demo_table.add_column(style="bright_white")

    demo_table.add_row("👤", "Admin", "admin / admin123")
    demo_table.add_row("👤", "Customer 1", "tomie1 / admin123")
    demo_table.add_row("👤", "Customer 2", "tomie2 / admin123")
    demo_table.add_row("👤", "Customer 3", "tomie3 / admin123")
    demo_table.add_row("", "", "")

    demo_panel = Panel(
        demo_table,
        box=box.ROUNDED,
        border_style="magenta",
        title="[bold magenta]Demo Accounts[/bold magenta]",
        title_align="left",
        padding=(1, 2),
        width=48
    )

    # Quick guide panel - left aligned, width 100
    guide_table = Table.grid(padding=(0, 2))
    guide_table.add_column(style="green", width=3)
    guide_table.add_column(style="bright_white", width=15)
    guide_table.add_column(style="dim")

    guide_table.add_row("①", "Register", "Create a new customer account")
    guide_table.add_row("②", "Login", "Access your existing account")
    guide_table.add_row("③", "Browse Cars", "View all available vehicles")
    guide_table.add_row("④", "Make Booking", "Reserve a car for rental")
    guide_table.add_row("⑤", "Exit", "Close the application")

    guide_panel = Panel(
        guide_table,
        box=box.ROUNDED,
        border_style="green",
        title="[bold green]Quick Start Guide[/bold green]",
        title_align="left",
        padding=(1, 2),
        width=100
    )

    # Footer panel - left aligned, width 100
    footer_table = Table.grid(padding=(0, 2))
    footer_table.add_column(style="dim", width=15)
    footer_table.add_column(style="bright_white")

    footer_table.add_row("Version", "1.0.0")
    footer_table.add_row("Developer", "Yaohui Zhang (Tomie)")
    footer_table.add_row("Contact", "tomieweb@gmail.com")
    footer_table.add_row("Technology", "Python & Rich Library")

    footer_panel = Panel(
        footer_table,
        box=box.ROUNDED,
        border_style="dim white",
        title="[dim]About[/dim]",
        title_align="left",
        padding=(1, 2),
        width=100
    )

    # Print all panels - left aligned
    console.print()
    console.print(title_panel)
    console.print()
    console.print(welcome_panel)
    console.print()

    # Two-column layout for info and demo panels
    columns = Columns([info_panel, demo_panel], equal=True, expand=False)
    console.print(columns)
    console.print()

    console.print(guide_panel)
    console.print()
    console.print(footer_panel)
    console.print()


def display_error_message(message: str) -> None:
    """
    Display an error message with red styling.

    Args:
        message: Error message to display
    """
    # Use Rich console.print() with red color and error icon
    console.print(f"\n[bold red]✗ Error:[/bold red] [red]{message}[/red]\n")


def display_success_message(message: str) -> None:
    """
    Display a success message with green styling.

    Args:
        message: Success message to display
    """
    # Use Rich console.print() with green color and success icon
    console.print(f"\n[bold green]✓ Success:[/bold green] [green]{message}[/green]\n")


def display_info_message(message: str) -> None:
    """
    Display an info message with blue styling.

    Args:
        message: Info message to display
    """
    # Use Rich console.print() with blue color and info icon
    console.print(f"\n[bold blue]ℹ Info:[/bold blue] [blue]{message}[/blue]\n")
