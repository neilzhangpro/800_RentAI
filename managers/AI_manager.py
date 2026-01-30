"""
AI Manager for Car Rental System.
Handles AI chatbot functionality using LangGraph best practices.
Provides tools for viewing cars, viewing bookings, and creating bookings.
"""

import os
from datetime import date, datetime
from typing import Generator, Optional
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langchain_core.messages import AIMessage, HumanMessage
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver

load_dotenv()

from managers.car_manager import CarManager
from managers.booking_manager import BookingManager
from managers.user_manager import UserManager
from models.customer import Customer


# System prompt for car rental assistant
CAR_RENTAL_SYSTEM_PROMPT = """You are RentAI, a friendly and helpful AI assistant for a car rental system.

Your role is to:
- Help customers view available cars and their details
- Help customers check their booking history and status
- Help customers make new car bookings
- Help customers cancel their pending bookings
- Provide general information about the rental process
- Be polite, professional, and concise in your responses

Available tools:
1. view_available_cars - View all available cars for rental with details
2. view_my_bookings - View the customer's booking records and status
3. book_car - Create a new car booking (requires car identifier and rental dates)
4. cancel_booking - Cancel a pending booking (requires booking ID)

Booking Guidelines:
- When a user wants to book a car, first use view_available_cars to show options
- Ask the user which car they want and for what dates (start_date and end_date)
- Date format should be YYYY-MM-DD (e.g., 2025-01-20)
- After booking, the status will be "Pending" until admin approval
- GST (15%) is automatically included in the total price

Cancellation Guidelines:
- Only pending bookings can be cancelled
- When a user wants to cancel, first use view_my_bookings to show their bookings
- Ask for the booking ID to cancel
- Confirm before cancelling

Important notes:
- Always confirm booking details before creating a booking
- If booking or cancellation fails, explain the error to the user clearly

If users ask about topics unrelated to car rental, politely redirect them to car rental topics."""


def create_tools(customer_id: str):
    """
    Create tools with customer context bound.

    Args:
        customer_id: Current customer's ID

    Returns:
        List of tools with customer context
    """

    @tool
    def view_available_cars() -> str:
        """View all available cars for rental. Use this when user asks about available cars,
        wants to see car information, or before making a booking to show options.

        Returns:
            Formatted string with available cars information including make, model, year,
            daily rate, rental period constraints, and existing booking periods.
        """
        car_manager = CarManager()
        booking_manager = BookingManager()
        cars = car_manager.get_available_cars()
        if not cars:
            return "No cars are currently available for rental."

        car_list = []
        for car in cars:
            # 基本车辆信息
            car_info = (
                f"- ID: {car.car_id} | {car.make} {car.model} ({car.year}) | "
                f"${car.daily_rate:.2f}/day | Rental period: {car.min_rent_period}-{car.max_rent_period} days"
            )

            # 获取已预订时间段
            booked_periods = booking_manager.get_car_booked_periods(car.car_id)
            if booked_periods:
                periods = [f"{p['start_date']}~{p['end_date']}({p['status']})" for p in booked_periods]
                car_info += f"\n  Booked periods: {', '.join(periods)}"
            else:
                car_info += "\n  Booked periods: None"

            car_list.append(car_info)

        return "Available cars for rental:\n" + "\n".join(car_list)

    @tool
    def view_my_bookings() -> str:
        """View customer's booking records. Use this when user asks about their bookings,
        order status, or rental history.

        Returns:
            Formatted string with all bookings including car details, dates, status, and total fee.
        """
        booking_manager = BookingManager()
        bookings = booking_manager.get_bookings_by_customer(customer_id)
        if not bookings:
            return "You have no booking records."

        booking_list = []
        for booking in bookings:
            booking_info = (
                f"- Booking #{booking.booking_id[:8]} | "
                f"{booking.car.make} {booking.car.model} | "
                f"{booking.start_date} to {booking.end_date} | "
                f"Status: {booking.status} | Total: ${booking.total_fee:.2f}"
            )
            booking_list.append(booking_info)

        return "Your bookings:\n" + "\n".join(booking_list)

    @tool
    def book_car(car_identifier: str, start_date: str, end_date: str) -> str:
        """Create a new car booking for the customer. Use this when user wants to rent/book a car.

        Args:
            car_identifier: Car ID (e.g., 'car001') or partial car name (e.g., 'Toyota', 'Camry')
            start_date: Rental start date in YYYY-MM-DD format (e.g., '2025-01-20')
            end_date: Rental end date in YYYY-MM-DD format (e.g., '2025-01-25')

        Returns:
            Success message with booking details and fee breakdown, or error message if booking fails.
        """
        car_manager = CarManager()
        booking_manager = BookingManager()
        user_manager = UserManager()

        # Step 1: Find the car by ID or name
        car = None

        # Try to find by exact car_id first
        car = car_manager.get_car_by_id(car_identifier)

        # If not found, search by make/model in available cars
        if not car:
            available_cars = car_manager.get_available_cars()
            search_term = car_identifier.lower()
            for c in available_cars:
                if (search_term in c.car_id.lower() or
                    search_term in c.make.lower() or
                    search_term in c.model.lower() or
                    search_term in f"{c.make} {c.model}".lower()):
                    car = c
                    break

        if not car:
            return f"Car not found: '{car_identifier}'. Please use view_available_cars to see available options."

        if not car.is_available:
            return f"Sorry, {car.make} {car.model} is not available for booking at the moment."

        # Step 2: Parse dates
        try:
            parsed_start_date = datetime.strptime(start_date, "%Y-%m-%d").date()
        except ValueError:
            return f"Invalid start date format: '{start_date}'. Please use YYYY-MM-DD format (e.g., 2025-01-20)."

        try:
            parsed_end_date = datetime.strptime(end_date, "%Y-%m-%d").date()
        except ValueError:
            return f"Invalid end date format: '{end_date}'. Please use YYYY-MM-DD format (e.g., 2025-01-25)."

        # Step 3: Get customer object
        user_data = user_manager.get_user_by_id(customer_id)
        if not user_data:
            return "Error: Unable to retrieve your account information."

        customer = Customer(
            user_id=user_data['user_id'],
            username=user_data['username'],
            password_hash=user_data['password_hash'],
            email=user_data['email']
        )

        # Step 4: Calculate fee breakdown for display
        fee_breakdown = booking_manager.calculate_fee_breakdown(
            car.daily_rate, parsed_start_date, parsed_end_date
        )

        # Step 5: Create booking
        booking, error = booking_manager.create_booking(
            customer=customer,
            car=car,
            start_date=parsed_start_date,
            end_date=parsed_end_date
        )

        if booking:
            return (
                f"Booking created successfully!\n\n"
                f"Booking Details:\n"
                f"- Booking ID: {booking.booking_id}\n"
                f"- Car: {car.make} {car.model} ({car.year})\n"
                f"- Rental Period: {parsed_start_date} to {parsed_end_date} ({fee_breakdown['rental_days']} days)\n\n"
                f"Fee Breakdown:\n"
                f"- Daily Rate: ${fee_breakdown['daily_rate']:.2f}\n"
                f"- Subtotal: ${fee_breakdown['subtotal']:.2f}\n"
                f"- GST ({int(fee_breakdown['gst_rate'] * 100)}%): ${fee_breakdown['gst']:.2f}\n"
                f"- Total: ${fee_breakdown['total']:.2f}\n\n"
                f"Status: {booking.status} (awaiting admin approval)"
            )
        else:
            return f"Booking failed: {error}"

    @tool
    def cancel_booking(booking_identifier: str) -> str:
        """Cancel a pending booking. Use this when user wants to cancel a booking.
        Only pending bookings can be cancelled.

        Args:
            booking_identifier: Booking ID (e.g., 'book12345678') or partial booking ID

        Returns:
            Success message if cancelled, or error message if cancellation fails.
        """
        booking_manager = BookingManager()

        # Step 1: Get customer's bookings to find the matching one
        bookings = booking_manager.get_bookings_by_customer(customer_id)
        if not bookings:
            return "You have no bookings to cancel."

        # Step 2: Find matching booking
        target_booking = None
        search_term = booking_identifier.lower()

        # Try exact match first
        for booking in bookings:
            if booking.booking_id.lower() == search_term:
                target_booking = booking
                break

        # Try partial match if no exact match
        if not target_booking:
            for booking in bookings:
                if search_term in booking.booking_id.lower():
                    target_booking = booking
                    break

        if not target_booking:
            # List available bookings for user
            pending_bookings = [b for b in bookings if b.status == "Pending"]
            if pending_bookings:
                booking_list = "\n".join([
                    f"- {b.booking_id} | {b.car.make} {b.car.model} | {b.start_date} to {b.end_date}"
                    for b in pending_bookings
                ])
                return f"Booking not found: '{booking_identifier}'.\n\nYour pending bookings:\n{booking_list}"
            else:
                return f"Booking not found: '{booking_identifier}'. You have no pending bookings to cancel."

        # Step 3: Check if booking is pending
        if target_booking.status != "Pending":
            return (
                f"Cannot cancel booking {target_booking.booking_id}. "
                f"Only pending bookings can be cancelled. "
                f"Current status: {target_booking.status}"
            )

        # Step 4: Cancel the booking
        success, error = booking_manager.cancel_booking(
            booking_id=target_booking.booking_id,
            user_id=customer_id,
            is_admin=False
        )

        if success:
            return (
                f"Booking cancelled successfully!\n\n"
                f"Cancelled Booking Details:\n"
                f"- Booking ID: {target_booking.booking_id}\n"
                f"- Car: {target_booking.car.make} {target_booking.car.model}\n"
                f"- Dates: {target_booking.start_date} to {target_booking.end_date}\n"
                f"- Total Fee: ${target_booking.total_fee:.2f} (refund will be processed)"
            )
        else:
            return f"Cancellation failed: {error}"

    return [view_available_cars, view_my_bookings, book_car, cancel_booking]


class AI_Manager:
    """
    Manages AI chatbot operations using LangGraph.
    Supports both normal and streaming response generation with conversation memory.
    Provides tools for viewing cars, viewing bookings, and creating bookings.
    """

    def __init__(self, customer_id: str):
        """
        Initialize AI_Manager with ChatOpenAI and LangGraph ReAct agent.

        Args:
            customer_id: Current customer's ID for context-aware operations
        """
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            api_key=os.getenv("OPENAI_API_KEY"),
            base_url=os.getenv("OPENAI_BASE_URL"),
            temperature=0.7
        )

        self.customer_id = customer_id

        # Create tools with customer context bound
        self.tools = create_tools(customer_id)

        # Create memory checkpointer for conversation history persistence
        self.memory = MemorySaver()

        # Create ReAct agent using LangGraph prebuilt function
        self.agent = create_react_agent(
            model=self.llm,
            tools=self.tools,
            prompt=CAR_RENTAL_SYSTEM_PROMPT,
            checkpointer=self.memory
        )

        # Thread ID for conversation continuity across messages
        self.thread_id = f"customer_{customer_id}"

    def generate_response(self, user_input: str) -> str:
        """
        Generate AI response (non-streaming mode).

        Args:
            user_input: User's input message

        Returns:
            AI response string
        """
        config = {"configurable": {"thread_id": self.thread_id}}
        response = self.agent.invoke(
            {"messages": [HumanMessage(content=user_input)]},
            config=config
        )
        # Get the last AI message content
        last_message = response['messages'][-1]
        return last_message.content

    def generate_response_stream(self, user_input: str) -> Generator[str, None, None]:
        """
        Generate AI response with streaming output for real-time display.

        Args:
            user_input: User's input message

        Yields:
            AI response text fragments as they are generated
        """
        config = {"configurable": {"thread_id": self.thread_id}}

        for chunk in self.agent.stream(
            {"messages": [HumanMessage(content=user_input)]},
            config=config,
            stream_mode="values"
        ):
            latest_message = chunk["messages"][-1]
            # Only output AIMessage content, skip HumanMessage and ToolMessage
            if isinstance(latest_message, AIMessage) and latest_message.content:
                yield latest_message.content

    def clear_history(self):
        """
        Clear conversation history by creating a new thread ID.
        Useful for starting a fresh conversation session.
        """
        import uuid
        self.thread_id = f"customer_{self.customer_id}_{uuid.uuid4().hex[:8]}"
