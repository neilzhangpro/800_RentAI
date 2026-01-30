# Car Rental System - Design and Architecture

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [System Architecture](#2-system-architecture)
3. [Class Design](#3-class-design)
4. [Use Case Analysis](#4-use-case-analysis)
5. [Sequence Diagrams](#5-sequence-diagrams)
6. [Database Design](#6-database-design)
7. [State Management](#7-state-management)
8. [Innovation Feature](#8-innovation-feature)
9. [Appendix](#9-appendix)

---

## 1. Executive Summary

### 1.1 Project Background

The Car Rental System is developed to automate the traditional paper-based car rental process for a car rental company. The system addresses the inefficiencies and error-prone nature of manual paperwork by providing a digital solution for managing users, vehicles, and rental bookings.

### 1.2 System Objectives

- Streamline the car rental process from booking to approval
- Provide role-based access control for customers and administrators
- Automate rental fee calculations including GST
- Offer an innovative AI-powered interface for enhanced user experience
- Ensure data integrity and security through proper authentication

### 1.3 Technology Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| Language | Python 3.10+ | Core application development |
| Database | SQLite 3 | Persistent data storage |
| UI Framework | Rich, Questionary | Terminal-based user interface |
| AI Framework | LangChain, LangGraph | AI chatbot implementation |
| LLM Provider | OpenAI GPT | Natural language processing |
| Testing | Pytest | Unit testing framework |

---

## 2. System Architecture

### 2.1 Layered Architecture

The system follows a clean layered architecture pattern, separating concerns into distinct layers:

```
┌─────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                        │
│                    (ui/, main.py)                            │
│  ┌─────────────────┐  ┌─────────────────┐  ┌──────────────┐ │
│  │   menu.py       │  │   prompts.py    │  │  main.py     │ │
│  │   (Rich Tables) │  │  (Questionary)  │  │  (CLI Logic) │ │
│  └─────────────────┘  └─────────────────┘  └──────────────┘ │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    BUSINESS LOGIC LAYER                      │
│                       (managers/)                            │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────────────┐ │
│  │ UserManager  │  │ CarManager   │  │  BookingManager    │ │
│  └──────────────┘  └──────────────┘  └────────────────────┘ │
│                    ┌──────────────┐                          │
│                    │  AI_Manager  │                          │
│                    │ (Innovation) │                          │
│                    └──────────────┘                          │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    DATA ACCESS LAYER                         │
│                       (utils/)                               │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────────────┐ │
│  │   Database   │  │     Auth     │  │    Validator       │ │
│  │  (Singleton) │  │  (Security)  │  │   (Validation)     │ │
│  └──────────────┘  └──────────────┘  └────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      ENTITY LAYER                            │
│                       (models/)                              │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────────────┐ │
│  │     User     │  │     Car      │  │     Booking        │ │
│  │   (Abstract) │  │   (Entity)   │  │    (Entity)        │ │
│  ├──────────────┤  └──────────────┘  └────────────────────┘ │
│  │   Customer   │                                            │
│  │    Admin     │                                            │
│  └──────────────┘                                            │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    PERSISTENCE LAYER                         │
│                      (SQLite)                                │
│                   car_rental.db                              │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 Layer Responsibilities

| Layer | Components | Responsibilities |
|-------|------------|------------------|
| **Presentation** | `ui/`, `main.py` | User interaction, menu navigation, display formatting |
| **Business Logic** | `managers/` | Business rules, workflow orchestration, data processing |
| **Data Access** | `utils/` | Database operations, authentication, validation |
| **Entity** | `models/` | Domain objects with encapsulated attributes |
| **Persistence** | SQLite | Data storage and retrieval |

### 2.3 Data Flow

```
User Input → UI Layer → Manager Layer → Database Layer → SQLite
                ↓              ↓              ↓
           Validation    Business Logic   CRUD Operations
                ↓              ↓              ↓
         User Feedback ← Response ← Query Results
```

---

## 3. Class Design

### 3.1 Class Diagram

![Class Diagram](Car_Rental_System_Class_Diagram.png)

### 3.2 Inheritance Hierarchy

The system implements a clear inheritance hierarchy for user types:

```
User (Abstract Base Class)
├── Customer
│   └── get_role() → "Customer"
└── Admin
    └── get_role() → "Admin"
```

**Key Points:**
- `User` is an abstract base class with protected attributes
- `Customer` and `Admin` inherit from `User`
- Polymorphism is achieved through the abstract `get_role()` method
- All attributes use encapsulation with `@property` decorators

### 3.3 Design Patterns Applied

| Pattern | Implementation | Benefits |
|---------|----------------|----------|
| **Singleton** | `Database` class | Ensures single database connection, thread-safe access |
| **Abstract Factory** | `User` → `Customer`/`Admin` | Role-based object creation |
| **Encapsulation** | All model classes | Data protection, controlled access |
| **Layered Architecture** | System-wide | Separation of concerns, maintainability |

### 3.4 Key Classes

#### User (Abstract)
```python
class User(ABC):
    # Protected attributes
    _user_id: str
    _username: str
    _password_hash: str
    _email: str
    _role: str
    
    @abstractmethod
    def get_role(self) -> str: pass
```

#### Booking
```python
class Booking:
    _booking_id: str
    _customer: Customer
    _car: Car
    _start_date: date
    _end_date: date
    _total_fee: float
    _status: str  # Pending, Approved, Rejected, Cancelled
    
    def approve() -> None
    def reject() -> None
    def cancel() -> None
```

#### Database (Singleton)
```python
class Database:
    _instance: Database = None
    
    @staticmethod
    def get_instance() -> Database
    
    def execute_query(query, params) -> List[dict]
    def execute_update(query, params) -> bool
```

---

## 4. Use Case Analysis

### 4.1 Use Case Diagram

![Use Case Diagram](user_case.png)

### 4.2 Actors

| Actor | Description | Capabilities |
|-------|-------------|--------------|
| **Customer** | Registered user seeking to rent vehicles | Register, login, browse cars, book, cancel, use AI chatbot |
| **Admin** | System administrator | Manage cars, approve/reject bookings, manage users, create admins |

### 4.3 Use Case Descriptions

#### Customer Use Cases

| Use Case | Description | Precondition | Postcondition |
|----------|-------------|--------------|---------------|
| Register Account | Create new customer account | None | Account created |
| Login | Authenticate and access system | Valid credentials | Session established |
| View Available Cars | Browse car inventory | Logged in | Car list displayed |
| Make Booking | Reserve a car for dates | Car available | Booking created (Pending) |
| Cancel Booking | Cancel pending reservation | Booking is Pending | Status set to Cancelled |
| Use AI Chatbot | Natural language interaction | Logged in, API configured | AI-assisted operations |

#### Admin Use Cases

| Use Case | Description | Precondition | Postcondition |
|----------|-------------|--------------|---------------|
| Add Car | Add new vehicle to inventory | Admin logged in | Car added |
| Update Car | Modify car details | Car exists | Car updated |
| Delete Car | Remove car from system | No active bookings | Car deleted |
| Approve Booking | Accept customer booking | Booking is Pending | Status set to Approved |
| Reject Booking | Decline customer booking | Booking is Pending | Status set to Rejected |
| Manage Users | View and manage accounts | Admin logged in | User operations |

---

## 5. Sequence Diagrams

### 5.1 User Registration and Login

![User Registration and Login](User_Registration_Login.png)

**Flow Description:**
1. User enters registration/login details via UI
2. UserManager validates credentials
3. Database stores/verifies user data
4. Session is established on successful authentication

### 5.2 Customer Booking Flow

![Customer Booking Flow](Customer_Booking_Flow.png)

**Flow Description:**
1. Customer searches for available cars
2. CarManager queries database for available vehicles
3. Customer selects car and rental dates
4. BookingManager validates dates and calculates fee
5. Booking is created with "Pending" status

### 5.3 Customer Booking Cancellation

![Customer Booking Cancellation](Customer_Booking_Cancellation.png)

**Flow Description:**
1. Customer views their bookings
2. System filters pending bookings eligible for cancellation
3. Customer selects booking to cancel
4. BookingManager verifies ownership and status
5. Booking status is updated to "Cancelled"

### 5.4 Admin Booking Management

![Admin Booking Management](Admin_Booking_Management.png)

**Flow Description:**
1. Admin views pending bookings
2. Admin selects booking to approve/reject
3. BookingManager updates booking status
4. Database persists the status change

### 5.5 Admin Car Management

![Admin Car Management](Admin_Car_Management.png)

**Flow Description:**
1. Admin initiates car operation (Add/Update/Delete)
2. CarManager validates input data
3. Database performs CRUD operation
4. Confirmation is displayed to admin

### 5.6 AI Chatbot Interaction

![AI Chatbot Flow](AI_Chatbot_Flow.png)

**Flow Description:**
1. Customer enters natural language message
2. AI_Manager sends message to LangGraph ReAct Agent
3. Agent analyzes intent and selects appropriate tool
4. Tool executes operation via CarManager/BookingManager
5. Response is streamed back to customer with typewriter effect

### 5.7 AI Tool Execution

![AI Tool Execution Flow](AI_Tool_Execution_Flow.png)

**Flow Description:**
1. LangGraph Agent parses user intent
2. Agent selects appropriate tool from toolset:
   - `view_available_cars`: Query available vehicles
   - `view_my_bookings`: Retrieve customer bookings
   - `book_car`: Create new booking
   - `cancel_booking`: Cancel pending booking
3. Tool interacts with relevant Manager
4. Result is formatted and returned to user

---

## 6. Database Design

### 6.1 Entity Relationship Diagram

![Database ERD](Car_Rental_Database_ERD.png)

### 6.2 Table Structures

#### Users Table
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| user_id | VARCHAR(50) | PRIMARY KEY | Unique identifier |
| username | VARCHAR(100) | UNIQUE, NOT NULL | Login username |
| password_hash | VARCHAR(255) | NOT NULL | Hashed password |
| email | VARCHAR(100) | UNIQUE, NOT NULL | User email |
| role | VARCHAR(20) | CHECK(role IN ('Customer','Admin')) | User role |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | Account creation time |
| is_active | BOOLEAN | DEFAULT 1 | Account status |

#### Cars Table
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| car_id | VARCHAR(50) | PRIMARY KEY | Unique identifier |
| make | VARCHAR(50) | NOT NULL | Manufacturer |
| model | VARCHAR(50) | NOT NULL | Model name |
| year | INTEGER | NOT NULL | Manufacturing year |
| mileage | FLOAT | DEFAULT 0 | Current mileage |
| is_available | BOOLEAN | DEFAULT 1 | Availability status |
| min_rent_period | INTEGER | DEFAULT 1 | Minimum rental days |
| max_rent_period | INTEGER | DEFAULT 30 | Maximum rental days |
| daily_rate | DECIMAL(10,2) | NOT NULL | Daily rental rate |

#### Bookings Table
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| booking_id | VARCHAR(50) | PRIMARY KEY | Unique identifier |
| customer_id | VARCHAR(50) | FOREIGN KEY | Reference to users |
| car_id | VARCHAR(50) | FOREIGN KEY | Reference to cars |
| start_date | DATE | NOT NULL | Rental start date |
| end_date | DATE | NOT NULL | Rental end date |
| total_fee | DECIMAL(10,2) | NOT NULL | Total rental fee |
| status | VARCHAR(20) | CHECK(status IN ('Pending','Approved','Rejected','Cancelled')) | Booking status |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | Booking creation time |
| updated_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | Last update time |
| approved_by | VARCHAR(50) | FOREIGN KEY | Admin who approved/rejected |

### 6.3 Relationships

- **Users → Bookings**: One-to-Many (Customer creates multiple bookings)
- **Cars → Bookings**: One-to-Many (Car can have multiple bookings)
- **Users → Bookings** (approved_by): Many-to-One (Admin manages bookings)

---

## 7. State Management

### 7.1 Booking Status State Diagram

![Booking Status State](Booking_Status_State.png)

### 7.2 State Transitions

| Current State | Action | New State | Actor |
|---------------|--------|-----------|-------|
| (Initial) | Create booking | Pending | Customer |
| Pending | Approve | Approved | Admin |
| Pending | Reject | Rejected | Admin |
| Pending | Cancel | Cancelled | Customer/Admin |
| Approved | (Terminal) | - | - |
| Rejected | (Terminal) | - | - |
| Cancelled | (Terminal) | - | - |

### 7.3 Business Rules

1. **Only Pending bookings can be cancelled** - Approved, Rejected, and Cancelled are terminal states
2. **Customers can only cancel their own bookings** - Ownership verification is required
3. **Admins can cancel any pending booking** - Administrative override capability
4. **Cancelled bookings are soft-deleted** - Record is preserved for history

---

## 8. Innovation Feature

### 8.1 AI Chatbot Architecture

The RentAI chatbot is built using the LangGraph ReAct (Reasoning and Acting) agent pattern, providing a natural language interface for the car rental system.

```
┌─────────────────────────────────────────────────────────────┐
│                      AI_Manager                              │
│  ┌─────────────────────────────────────────────────────────┐│
│  │                   ChatOpenAI (LLM)                      ││
│  │                    gpt-4o-mini                          ││
│  └─────────────────────────────────────────────────────────┘│
│                           │                                  │
│                           ▼                                  │
│  ┌─────────────────────────────────────────────────────────┐│
│  │              LangGraph ReAct Agent                       ││
│  │  ┌──────────────────────────────────────────────────┐   ││
│  │  │              System Prompt (RentAI)              │   ││
│  │  └──────────────────────────────────────────────────┘   ││
│  │  ┌──────────────────────────────────────────────────┐   ││
│  │  │              Memory Checkpointer                 │   ││
│  │  │           (Conversation History)                 │   ││
│  │  └──────────────────────────────────────────────────┘   ││
│  └─────────────────────────────────────────────────────────┘│
│                           │                                  │
│                           ▼                                  │
│  ┌─────────────────────────────────────────────────────────┐│
│  │                    Tool Set                              ││
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐  ││
│  │  │view_cars    │  │view_bookings│  │   book_car      │  ││
│  │  └─────────────┘  └─────────────┘  └─────────────────┘  ││
│  │  ┌─────────────────────────────────────────────────────┐││
│  │  │              cancel_booking (NEW)                   │││
│  │  └─────────────────────────────────────────────────────┘││
│  └─────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────┘
```

### 8.2 Tool Integration

| Tool | Function | Integration |
|------|----------|-------------|
| `view_available_cars` | List cars with booking periods | CarManager, BookingManager |
| `view_my_bookings` | Show customer's booking history | BookingManager |
| `book_car` | Create new booking with fee calculation | CarManager, BookingManager |
| `cancel_booking` | Cancel pending booking | BookingManager |

### 8.3 Competitive Advantage

1. **Natural Language Interface**: Reduces learning curve for non-technical users
2. **Context-Aware Conversations**: Memory persistence enables multi-turn dialogues
3. **Real-Time Integration**: Tools directly interact with system components
4. **Streaming Responses**: Typewriter effect provides engaging user experience
5. **Error Handling**: Graceful error messages guide users to correct actions

---

## 9. Appendix

### 9.1 Technology Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| rich | >=13.0.0 | Terminal UI formatting |
| questionary | >=2.0.0 | Interactive CLI prompts |
| langchain | >=0.3.0 | AI framework core |
| langchain-openai | >=0.3.0 | OpenAI integration |
| langgraph | >=0.2.0 | Agent workflow |
| python-dotenv | >=1.0.0 | Environment variables |
| pytest | >=8.0.0 | Testing framework |

### 9.2 Configuration Files

| File | Purpose |
|------|---------|
| `config.py` | Application constants (DB path, statuses, GST rate) |
| `.env` | API keys and sensitive configuration (not in version control) |
| `requirements.txt` | Python package dependencies |
| `init_database.sql` | Database schema and initial data |

### 9.3 Testing Strategy

The system employs comprehensive unit testing:

- **322 test cases** covering all major components
- **Test isolation** using pytest fixtures
- **Database isolation** with in-memory SQLite for tests
- **Coverage areas**: Database, Auth, Validation, User/Car/Booking Management

### 9.4 File Reference

| Diagram | File | Section |
|---------|------|---------|
| Class Diagram | `Car_Rental_System_Class_Diagram.png` | 3.1 |
| Use Case Diagram | `user_case.png` | 4.1 |
| Registration/Login | `User_Registration_Login.png` | 5.1 |
| Booking Flow | `Customer_Booking_Flow.png` | 5.2 |
| Cancellation Flow | `Customer_Booking_Cancellation.png` | 5.3 |
| Admin Booking | `Admin_Booking_Management.png` | 5.4 |
| Car Management | `Admin_Car_Management.png` | 5.5 |
| AI Chatbot Flow | `AI_Chatbot_Flow.png` | 5.6 |
| AI Tool Execution | `AI_Tool_Execution_Flow.png` | 5.7 |
| Database ERD | `Car_Rental_Database_ERD.png` | 6.1 |
| Status State | `Booking_Status_State.png` | 7.1 |

---

*Document Version: 1.0*
*Last Updated: January 2026*
*Author: Yaohui Zhang*
