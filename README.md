# Car Rental System

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?style=flat-square&logo=langchain&logoColor=white)
![OpenAI](https://img.shields.io/badge/OpenAI-412991?style=flat-square&logo=openai&logoColor=white)
![Rich](https://img.shields.io/badge/Rich-Terminal_UI-4B8BBE?style=flat-square)
![Pytest](https://img.shields.io/badge/Pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

A command-line based car rental management system developed for MSE800 Professional Software Engineering course. This system automates the traditional paper-based car rental process, providing efficient user management, vehicle inventory control, and booking workflows.

---

## Demo Video

> 🎬 **Quick 5-Minute Overview** - Watch the demo video to understand system features and implementation details

<div align="center">

### 📺 [Watch Full Demo Video (showcase.mp4)](docs/showcase.mp4)
<video width="100%" controls>
  <source src="docs/showcase.mp4" type="video/mp4">
  Your browser does not support the video tag.
</video>

**Duration: ~5 minutes**

</div>


## Documentation

> 📖 **Technical Documentation** - Deep dive into system design, architecture, and maintenance plans

| Document | Description | Link |
|----------|-------------|------|
| **Design & Architecture** | System architecture, design patterns, UML diagrams, database design | [📐 DESIGN_AND_ARCHITECTURE.md](docs/DESIGN_AND_ARCHITECTURE.md) |
| **Maintenance & Support** | Version management, backward compatibility, maintenance plan | [🔧 MAINTENANCE_AND_SUPPORT.md](docs/MAINTENANCE_AND_SUPPORT.md) |

---

## Table of Contents

- [Demo Video](#demo-video)
- [Documentation](#documentation)
- [Features](#features)
- [System Requirements](#system-requirements)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [User Guide](#user-guide)
- [Project Structure](#project-structure)
- [Design Patterns](#design-patterns)
- [Testing](#testing)
- [Innovation Feature](#innovation-feature)
- [UML Diagrams](#uml-diagrams)
- [Known Issues and Limitations](#known-issues-and-limitations)
- [License](#license)
- [Credits](#credits)

---

## Features

### Core Functionality

- **User Management**: Registration and login with role-based access control (Customer/Admin)
- **Vehicle Management**: Full CRUD operations for car inventory (Admin only)
- **Rental Booking**: View available cars, create bookings, automatic fee calculation with 15% GST
- **Booking Management**: Admin approval/rejection workflow for customer booking requests
- **Booking Cancellation**: Customers can cancel their pending bookings before admin approval

### Innovation Feature

- **AI Chatbot (RentAI)**: LangChain-powered natural language interface for car browsing, booking, and cancellation

---

## System Requirements

| Requirement | Specification |
|-------------|---------------|
| Python | 3.10 or higher |
| Operating System | Windows / macOS / Linux |
| Database | SQLite 3 (bundled with Python) |
| Terminal | Supports ANSI colors (recommended) |

---

## Installation

### Step 1: Clone or Download the Project

```bash
# If using git
git clone [<repository-url>](https://github.com/neilzhangpro/800_RentAI.git)
cd Car_Rental_System

# Or extract the source code folder to your preferred location
```

### Step 2: Create Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On macOS/Linux:
source .venv/bin/activate

# On Windows:
.venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Configuration

### Database Configuration

The system uses SQLite database which is **automatically initialized on first run**. No manual configuration required.

- **Database File**: `car_rental.db`
- **Schema Script**: `init_database.sql`

### AI Chatbot Configuration

To enable the AI assistant feature:

1. Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_BASE_URL=your_openai_base_url_here
```

2. Obtain an API key from [openrouter Platform](https://openrouter.ai/)

---

## Running the Application

### Start the Application

```bash
python main.py
```

### Demo Accounts

The system comes with pre-configured demo accounts for testing:

| Role | Username | Password |
|------|----------|----------|
| Admin | `admin` | `admin123` |
| Customer | `tomie1` | `admin123` |

### Reset Database

To reset the database to its initial state:

```bash
rm car_rental.db
python main.py
```

---

## User Guide

### For Customers

1. **Register/Login**: Create a new account or login with existing credentials
2. **Browse Cars**: View all available vehicles with details and daily rental rates
3. **Book a Car**: Select a car, specify rental dates, and confirm booking
4. **View Bookings**: Check booking history and status (Pending/Approved/Rejected/Cancelled)
5. **Cancel Booking**: Cancel pending bookings before admin approval
6. **AI Assistant**: Use natural language to browse, book, and cancel reservations (if enabled)

### For Administrators

1. **Manage Cars**: Add, update, or remove vehicles from inventory
2. **Manage Bookings**: Approve or reject customer booking requests
3. **Manage Users**: View and manage registered user accounts

### Navigation

- Use arrow keys or number keys to navigate menus
- Follow on-screen prompts for input
- Press `Ctrl+C` to exit at any time

---

## Project Structure

```
Car_Rental_System/
├── main.py                 # Application entry point and CLI interface
├── config.py               # Configuration constants and settings
├── requirements.txt        # Python dependencies
├── init_database.sql       # Database schema and initial data
├── car_rental.db           # SQLite database file (auto-generated)
│
├── models/                 # Entity layer - Data models
│   ├── __init__.py
│   ├── user.py             # Abstract base User class
│   ├── customer.py         # Customer class (inherits User)
│   ├── admin.py            # Admin class (inherits User)
│   ├── car.py              # Car entity with encapsulated attributes
│   └── booking.py          # Booking entity with rental details
│
├── managers/               # Business logic layer
│   ├── __init__.py
│   ├── user_manager.py     # User registration, authentication, CRUD
│   ├── car_manager.py      # Vehicle inventory management
│   ├── booking_manager.py  # Booking creation and management
│   └── AI_manager.py       # LangChain AI chatbot integration
│
├── utils/                  # Data access and utilities
│   ├── __init__.py
│   ├── database.py         # Singleton database connection manager
│   ├── auth.py             # Password hashing and session management
│   └── validator.py        # Input validation helpers
│
├── ui/                     # Presentation layer
│   ├── __init__.py
│   ├── menu.py             # Rich tables, panels, and display functions
│   └── prompts.py          # Questionary interactive prompts
│
├── tests/                  # Unit tests
│   ├── __init__.py
│   ├── conftest.py         # Pytest fixtures and test configuration
│   ├── test_database.py    # Database utility tests
│   ├── test_auth.py        # Authentication tests
│   ├── test_validator.py   # Input validation tests
│   ├── test_user_manager.py    # User management tests
│   ├── test_car_manager.py     # Car management tests
│   └── test_booking_manager.py # Booking management tests
│
└── docs/                   # Documentation and diagrams
    ├── DESIGN_AND_ARCHITECTURE.md      # System design and architecture document
    ├── MAINTENANCE_AND_SUPPORT.md      # Maintenance and support plan
    ├── Car_Rental_System_Class_Diagram.png  # UML Class Diagram
    ├── user_case.png                   # Use Case Diagram
    ├── User_Registration_Login.png     # Sequence Diagram - Login
    ├── Customer_Booking_Flow.png       # Sequence Diagram - Booking
    ├── Customer_Booking_Cancellation.png    # Sequence Diagram - Cancellation
    ├── Admin_Booking_Management.png    # Sequence Diagram - Admin Booking
    ├── Admin_Car_Management.png        # Sequence Diagram - Car Management
    ├── AI_Chatbot_Flow.png             # Sequence Diagram - AI Chatbot
    ├── AI_Tool_Execution_Flow.png      # AI Tool Execution Flow
    ├── Booking_Status_State.png        # Booking Status State Diagram
    └── Car_Rental_Database_ERD.png     # Entity Relationship Diagram
```

---

## Design Patterns

The system implements several object-oriented design patterns:

| Pattern | Implementation | Purpose |
|---------|----------------|---------|
| **Singleton** | `Database` class in `utils/database.py` | Ensures single database connection instance |
| **Inheritance** | `User` → `Customer`/`Admin` in `models/` | Role-based polymorphism with abstract base class |
| **Encapsulation** | All model classes | Private attributes (`_attr`) with `@property` accessors |
| **Layered Architecture** | UI / Manager / Util / Model | Clear separation of concerns |

### Class Hierarchy

```
User (Abstract Base Class)
├── Customer
└── Admin
```

Both `Customer` and `Admin` inherit from `User` and implement the abstract `get_role()` method, enabling polymorphic behavior throughout the system.

---

## Testing

The project includes a comprehensive test suite using pytest.

### Run All Tests

```bash
pytest
```

### Run Tests with Verbose Output

```bash
pytest -v
```

### Run Specific Test File

```bash
pytest tests/test_car_manager.py
```

### Run Tests Matching Pattern

```bash
pytest -k "test_register"
```

### Test Coverage

The test suite covers:

- Database operations (CRUD, connection management)
- Authentication (password hashing, login verification)
- Input validation (email format, date validation, etc.)
- User management (registration, role assignment)
- Car management (add, update, delete, availability)
- Booking management (create, approve, reject, cancel, fee calculation)

---

## Innovation Feature

### RentAI - AI-Powered Assistant

The system includes an innovative AI chatbot powered by LangChain and OpenAI GPT models, providing a natural language interface for car rental operations.

**Capabilities:**

- Natural language car search ("Show me available SUVs")
- Conversational booking ("I want to rent the Toyota for next week")
- Booking cancellation ("Cancel my booking book123456")
- Booking status inquiries ("What's the status of my bookings?")
- Multi-turn conversation with context memory

**Architecture:**

- Built with LangGraph ReAct agent pattern
- Tool-use capabilities for real system integration
- Memory persistence for conversation continuity

**Example Interaction:**

```
User: What cars do you have available?
RentAI: Here are the available cars:
        1. Toyota Camry (2022) - $50/day
        2. Honda CR-V (2023) - $65/day
        ...

User: Book the Toyota from Jan 20 to Jan 25
RentAI: I've created a booking for Toyota Camry from 2025-01-20 to 2025-01-25.
        Total: $287.50 (including 15% GST). Status: Pending approval.
```

**Competitive Advantage:**

This feature addresses the industry requirement for modern, user-friendly interfaces by allowing customers to interact with the system using natural language, reducing the learning curve and improving customer satisfaction.

---

## UML Diagrams

The following UML diagrams are available in the `docs/` directory:

| Diagram | File | Description |
|---------|------|-------------|
| Class Diagram | `Car_Rental_System_Class_Diagram.png` | System class structure and relationships |
| Use Case Diagram | `user_case.png` | Actor interactions with the system |
| Sequence Diagram - Login | `User_Registration_Login.png` | User registration and login flow |
| Sequence Diagram - Booking | `Customer_Booking_Flow.png` | Customer booking process |
| Sequence Diagram - Cancellation | `Customer_Booking_Cancellation.png` | Customer booking cancellation flow |
| Sequence Diagram - Admin Booking | `Admin_Booking_Management.png` | Admin booking approval/rejection flow |
| Sequence Diagram - Car Management | `Admin_Car_Management.png` | Admin car CRUD operations |
| Sequence Diagram - AI Chatbot | `AI_Chatbot_Flow.png` | AI assistant interaction flow |
| AI Tool Execution | `AI_Tool_Execution_Flow.png` | AI tool invocation and execution |
| Booking Status State | `Booking_Status_State.png` | Booking status state transitions |
| ERD | `Car_Rental_Database_ERD.png` | Database entity relationship diagram |

---

## Known Issues and Limitations

### Current Limitations

1. **Single Database**: SQLite file-based database; not suitable for concurrent multi-user access in production environments
2. **No Password Recovery**: Users cannot reset forgotten passwords through the system
3. **Terminal Compatibility**: Some terminals may not render Rich tables correctly; ANSI-compatible terminal recommended

### Known Bugs

- None identified at this time

### Future Improvements

- [ ] Web-based interface using Flask/FastAPI
- [ ] Email notifications for booking status changes
- [ ] Payment integration
- [ ] Multi-language support
- [ ] Password recovery functionality

---

## License

This project is released under the **MIT License**.

```
MIT License

Copyright (c) 2026 Yaohui Zhang

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## Credits

### Developer

| | |
|--|--|
| **Name** | Yaohui Zhang |
| **Student ID** | 270799245 |
| **Email** | 270799245@yoobeestudent.ac.nz |
| **Course** | MSE800 Professional Software Engineering |
| **Institution** | Yoobee Colleges |
| **Date** | January 2026 |

### Acknowledgments

- Course Tutor: [Tutor Name] for guidance and support
- Yoobee Colleges for providing the learning environment
- OpenAI for GPT API enabling the AI chatbot feature
- Rich library for beautiful terminal output
- Questionary library for interactive CLI prompts

### Third-Party Libraries

| Library | Version | Purpose |
|---------|---------|---------|
| rich | >=13.0.0 | Terminal formatting and tables |
| questionary | >=2.0.0 | Interactive CLI prompts |
| langchain | >=0.3.0 | AI chatbot framework |
| langchain-openai | >=0.3.0 | OpenAI integration |
| langgraph | >=0.2.0 | Agent workflow |
| python-dotenv | >=1.0.0 | Environment variable management |
| pytest | >=8.0.0 | Testing framework |

---

*Last Updated: January 2026*
