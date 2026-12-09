# FactWise Project Planner

A modular team project planner built with Python, Django and SQLite. The application provides APIs for managing users, teams, project boards and tasks, with persistent local storage, input validation and business-rule enforcement.

![Python](https://img.shields.io/badge/Python-3-blue)
![Django](https://img.shields.io/badge/Django-5.2-092E20)
![Database](https://img.shields.io/badge/Database-SQLite-003B57)
![Tests](https://img.shields.io/badge/Tests-128%20passed-brightgreen)

---

## Overview

Developed for the FactWise coding assessment, this project implements the supplied `UserBase`, `TeamBase` and `ProjectBoardBase` abstract classes.

Each concrete service accepts JSON strings where required and returns JSON strings. An additional HTTP interface makes the same business logic accessible through standard API clients.

### Key Features

- 18 core API methods covering users, teams, boards and tasks.
- Local SQLite persistence through the Django ORM.
- Centralized input validation and custom exceptions.
- Database-level integrity constraints.
- Transactional multi-record operations.
- Team membership and task assignment validation.
- Project board lifecycle management.
- Human-readable TXT reports with completion statistics.
- 128 passing automated tests covering validation, services, HTTP integration and model constraints.

---

## Architecture

```mermaid
flowchart TD
    A[Python API Client] --> B[planner_api.py]
    C[HTTP Client] --> D[Django URLs and Views]
    B --> E[Service Layer]
    D --> E
    E --> F[UserService]
    E --> G[TeamService]
    E --> H[BoardService]
    E --> I[Validators and Utilities]
    F --> J[Django ORM]
    G --> J
    H --> J
    J --> K[(SQLite Database)]
    H --> L[TXT Board Reports]
```

The service layer contains the business logic independently of HTTP transport.

Both interfaces reuse the same implementation, avoiding duplicated validation and persistence logic.

### Architecture Layers

| Layer | Responsibility |
|---|---|
| Abstract Base Classes | Define API contracts |
| Service Layer | Implement business logic |
| Validation Layer | Validate incoming requests |
| HTTP Layer | Expose services through HTTP endpoints |
| Persistence Layer | Manage data using Django ORM and SQLite |
| Reporting Layer | Generate project board reports |

---

## Project Structure

```text
factwise-project-planner/
│
├── factwise_config/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── factwise_planner/
│   ├── migrations/
│   │   ├── __init__.py
│   │   └── 0001_initial.py
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── user_service.py
│   │   ├── team_service.py
│   │   └── board_service.py
│   │
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── test_validators.py
│   │   ├── test_user_service.py
│   │   ├── test_team_service.py
│   │   ├── test_board_service.py
│   │   ├── test_api.py
│   │   └── test_models.py
│   │
│   ├── models.py
│   ├── validators.py
│   ├── exceptions.py
│   ├── utils.py
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   └── apps.py
│
├── db/                      # Local database storage
├── out/                     # Generated board reports
│
├── user_base.py             # Provided abstract class
├── team_base.py             # Provided abstract class
├── project_board_base.py    # Provided abstract class
├── planner_api.py           # Public Python API entry point
├── ProblemStatement.md
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Django | Backend framework |
| Django ORM | Database operations and relationships |
| SQLite | Local file-based persistence |
| JSON | API request and response format |
| UUID | Unique resource identifiers |
| Django Test Framework | Automated testing |
| Git and GitHub | Version control |

---

## Getting Started

### Prerequisites

- Python 3.10 or newer
- pip
- Git (optional for local execution)

No external database server or additional infrastructure is required.

### 1. Create a Virtual Environment

From the project root directory:

```bash
python -m venv venv
```

### 2. Activate the Virtual Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Initialize the Database

```bash
python manage.py migrate
```

The SQLite database will be created at:

```text
db/db.sqlite3
```

### 5. Verify the Application

```bash
python manage.py check
```

Expected output:

```text
System check identified no issues (0 silenced).
```

### 6. Start the Development Server

```bash
python manage.py runserver
```

API Base URL:

```text
http://127.0.0.1:8000/api/
```

Health Check Endpoint:

```text
GET /api/health/
```

Expected response:

```json
{
    "status": "ok",
    "application": "FactWise Project Planner"
}
```

---

## API Reference

The application supports two interfaces:

- Direct Python service APIs implementing the supplied abstract classes.
- HTTP APIs for integration with external clients.

All POST requests require:

```text
Content-Type: application/json
```

### User Management APIs

| Service Method | HTTP Method | Endpoint |
|---|---|---|
| `create_user()` | POST | `/api/users/create/` |
| `list_users()` | GET | `/api/users/list/` |
| `describe_user()` | POST | `/api/users/describe/` |
| `update_user()` | POST | `/api/users/update/` |
| `get_user_teams()` | POST | `/api/users/teams/` |

### Team Management APIs

| Service Method | HTTP Method | Endpoint |
|---|---|---|
| `create_team()` | POST | `/api/teams/create/` |
| `list_teams()` | GET | `/api/teams/list/` |
| `describe_team()` | POST | `/api/teams/describe/` |
| `update_team()` | POST | `/api/teams/update/` |
| `add_users_to_team()` | POST | `/api/teams/add-users/` |
| `remove_users_from_team()` | POST | `/api/teams/remove-users/` |
| `list_team_users()` | POST | `/api/teams/users/` |

### Board and Task Management APIs

| Service Method | HTTP Method | Endpoint |
|---|---|---|
| `create_board()` | POST | `/api/boards/create/` |
| `close_board()` | POST | `/api/boards/close/` |
| `list_boards()` | POST | `/api/boards/list/` |
| `export_board()` | POST | `/api/boards/export/` |
| `add_task()` | POST | `/api/tasks/add/` |
| `update_task_status()` | POST | `/api/tasks/update-status/` |

### Request Parameters

| API | Required Request Fields |
|---|---|
| Create User | `name`, `display_name` |
| Describe User | `id` |
| Update User | `id`, `user` |
| Get User Teams | `id` |
| Create Team | `name`, `description`, `admin` |
| Describe Team | `id` |
| Update Team | `id`, `team` |
| Add Team Members | `id`, `users` |
| Remove Team Members | `id`, `users` |
| List Team Members | `id` |
| Create Board | `name`, `description`, `team_id`, `creation_time` |
| Close Board | `id` |
| List Boards | `id` (team ID) |
| Export Board | `id` (board ID) |
| Add Task | `board_id`, `title`, `description`, `user_id`, `creation_time` |
| Update Task Status | `id`, `status` |

Update requests use nested JSON objects.

The `user` object contains `name` and `display_name`.

The `team` object contains `name`, `description` and `admin`.

Creation methods return a unique resource ID. Mutations with unspecified response formats return an empty JSON object. List methods return JSON arrays, describe methods return JSON objects, and board export returns the generated filename.

---

## Example Usage

### Direct Python API

The `planner_api.py` module provides a convenient entry point for accessing the concrete service implementations.

Start a Python shell from the project root:

```bash
python
```

The following example demonstrates a complete project lifecycle.

```python
import json
from uuid import uuid4
from datetime import datetime, timezone

from planner_api import UserService, TeamService, BoardService

users = UserService()
teams = TeamService()
boards = BoardService()

tag = uuid4().hex[:8]
now = datetime.now(timezone.utc).isoformat()


def call(method, **data):
    return json.loads(method(json.dumps(data)))


# Create users
admin = call(
    users.create_user,
    name=f"admin_{tag}",
    display_name="Project Lead"
)

member = call(
    users.create_user,
    name=f"developer_{tag}",
    display_name="Developer"
)

# Create a team
team = call(
    teams.create_team,
    name=f"Engineering {tag}",
    description="Product development team",
    admin=admin["id"]
)

# Add a team member
call(
    teams.add_users_to_team,
    id=team["id"],
    users=[member["id"]]
)

# Create a project board
board = call(
    boards.create_board,
    name="Sprint 1",
    description="Initial development sprint",
    team_id=team["id"],
    creation_time=now
)

# Create and assign a task
task = call(
    boards.add_task,
    board_id=board["id"],
    title="Implement API",
    description="Develop backend functionality",
    user_id=member["id"],
    creation_time=now
)

# Update task status
call(
    boards.update_task_status,
    id=task["id"],
    status="IN_PROGRESS"
)

call(
    boards.update_task_status,
    id=task["id"],
    status="COMPLETE"
)

# Close the project board
call(
    boards.close_board,
    id=board["id"]
)

# Export the board report
report = call(
    boards.export_board,
    id=board["id"]
)

print(report)
```

The final operation returns an object containing the generated report filename.

The report is saved inside the `out/` directory.

### HTTP API Example

Create a user using PowerShell:

```powershell
$body = @{
    name = "demo_" + [guid]::NewGuid().ToString("N").Substring(0,8)
    display_name = "Demo User"
} | ConvertTo-Json

Invoke-RestMethod `
    -Uri "http://127.0.0.1:8000/api/users/create/" `
    -Method Post `
    -ContentType "application/json" `
    -Body $body
```

Expected HTTP status:

```text
201 Created
```

Example response:

```json
{
    "id": "<generated UUID>"
}
```

---

## Database Design

The application uses five relational models.

| Model | Responsibility |
|---|---|
| User | Stores user identity and display information |
| Team | Stores team information and administrator |
| TeamMembership | Manages many-to-many user and team relationships |
| ProjectBoard | Stores project boards associated with teams |
| Task | Stores tasks, assigned users and task status |

### Entity Relationship Diagram

```mermaid
erDiagram
    USER ||--o{ TEAM_MEMBERSHIP : belongs_to
    TEAM ||--o{ TEAM_MEMBERSHIP : contains
    USER ||--o{ TEAM : administers
    TEAM ||--o{ PROJECT_BOARD : owns
    PROJECT_BOARD ||--o{ TASK : contains
    USER ||--o{ TASK : assigned_to
```

### Database Integrity

The following constraints are enforced:

- Unique usernames.
- Unique team names.
- Unique user-team membership pairs.
- Unique board names within a team.
- Unique task titles within a board.
- Valid board and task status values.
- Foreign key relationships between resources.

User, team, board and task identifiers are generated using UUIDs.

---

## Business Rules

### User Management

- Usernames must be unique.
- Usernames cannot be modified after creation.
- Usernames and initial display names cannot exceed 64 characters.
- Updated display names cannot exceed 128 characters.
- Empty required names are rejected.

### Team Management

- Team names must be unique.
- Team names cannot exceed 64 characters.
- Team descriptions cannot exceed 128 characters.
- A team administrator must be an existing user.
- Administrators are automatically added as team members.
- Duplicate memberships are prevented.
- A maximum of 50 members per team is enforced.
- The current administrator cannot be removed.
- Members with incomplete assigned tasks cannot be removed.

### Board Management

- Every board belongs to an existing team.
- Board names must be unique within their respective teams.
- Newly created boards have `OPEN` status.
- Only open boards appear in the board listing.
- Boards cannot be closed while incomplete tasks exist.
- Closing a board records its completion timestamp.
- Closed boards cannot receive new tasks.

### Task Management

- Every task belongs to an existing board.
- Task titles must be unique within their respective boards.
- Tasks can only be assigned to existing team members.
- Newly created tasks have `OPEN` status.
- Task statuses must belong to the supported status values.
- Tasks belonging to closed boards cannot be modified.

---

## Project Board Lifecycle

```mermaid
flowchart TD
    A[Create Board] --> B[OPEN Board]
    B --> C[Create and Assign Tasks]
    C --> D[Update Task Status]
    D --> E{All Tasks Complete?}
    E -->|No| D
    E -->|Yes| F[Close Board]
    F --> G[CLOSED Board]
    G --> H[Export Board Report]
```

### Supported Task Statuses

| Status | Description |
|---|---|
| `OPEN` | Task created but not yet started |
| `IN_PROGRESS` | Task is currently being worked on |
| `COMPLETE` | Task has been completed |

A board can transition from `OPEN` to `CLOSED` only when all associated tasks are complete.

---

## Input Validation and Error Handling

The application uses centralized validators and custom exception classes to maintain consistent behavior across all services.

Validation includes:

- JSON format validation.
- Required field validation.
- String type and length validation.
- UUID validation.
- Date and time validation.
- Status validation.
- Resource existence checks.
- Duplicate resource detection.
- Business-rule enforcement.

### Custom Exceptions

| Exception | Purpose |
|---|---|
| `PlannerError` | Base application exception |
| `ValidationError` | Invalid request or input |
| `NotFoundError` | Requested resource does not exist |
| `ConflictError` | Duplicate resource or integrity conflict |
| `BusinessRuleError` | Business-rule violation |

### HTTP Status Codes

| Status Code | Description |
|---|---|
| 200 | Successful operation |
| 201 | Resource created successfully |
| 400 | Invalid input or business-rule violation |
| 404 | Resource not found |
| 405 | HTTP method not allowed |
| 409 | Resource conflict |
| 415 | Unsupported request content type |
| 500 | Unexpected internal server error |

Example error response:

```json
{
    "error": {
        "type": "ConflictError",
        "message": "Username already exists."
    }
}
```

The direct Python interface raises domain-specific exceptions, while the HTTP interface converts them into consistent JSON error responses.

---

## Persistence

SQLite was selected as the persistence mechanism because it satisfies the local file storage requirement without requiring an external database server.

All persistent application data is stored in:

```text
db/db.sqlite3
```

The Django ORM provides:

- Relational data management.
- Database migrations.
- Foreign key relationships.
- Integrity constraints.
- Transaction management.
- Efficient database queries.

Application users interact with the system through its APIs without requiring direct access to the underlying database.

Database files are excluded from version control and the final submission archive.

---

## Board Report Generation

The application supports exporting project boards as human-readable TXT reports.

Each report includes:

- Board information.
- Team information.
- Board status.
- Creation and completion timestamps.
- Task details.
- Assigned users.
- Task status summary.
- Completion percentage.
- Visual progress indicator.

### Illustrative Report

```text
================================================================
                    FACTWISE PROJECT PLANNER
                      PROJECT BOARD REPORT
================================================================

Board Name   : Sprint 1
Team         : Engineering
Status       : OPEN

----------------------------------------------------------------
TASK SUMMARY
----------------------------------------------------------------

Total Tasks  : 4
Open         : 1
In Progress  : 1
Completed    : 2

Progress     : [##########----------] 50.0%

----------------------------------------------------------------
TASK DETAILS
----------------------------------------------------------------

Task 1 : Design Database
Status : COMPLETE

Task 2 : Develop Backend APIs
Status : COMPLETE

Task 3 : Develop User Interface
Status : IN_PROGRESS

Task 4 : Perform System Testing
Status : OPEN

================================================================
                      END OF BOARD REPORT
================================================================
```

Reports are stored in the `out/` directory.

Unique filenames are generated to prevent previous reports from being overwritten.

The actual report is generated dynamically using persisted application data.

---

## Design Decisions and Rationale

### 1. Django as the Backend Framework

Django was selected as required by the assessment. Its ORM, migration system and testing framework provide the necessary functionality without introducing unnecessary external dependencies.

### 2. SQLite for Local Persistence

SQLite provides lightweight, file-based relational storage. It simplifies installation and evaluation while supporting transactions and integrity constraints.

### 3. Service Layer Architecture

Business logic is separated into three concrete service classes:

- `UserService`
- `TeamService`
- `BoardService`

This preserves the supplied abstract interfaces while keeping the implementation modular, maintainable and independently testable.

### 4. Centralized Validation

Common validation logic is implemented in reusable functions rather than duplicated across individual services.

This improves consistency, readability and maintainability.

### 5. Database Constraints

Important uniqueness and integrity rules are enforced at the database level in addition to application-level validation.

This provides an additional layer of protection against inconsistent data.

### 6. Transaction Management

Multi-record operations use database transactions to prevent partial updates when an operation fails.

For example, creating a team and adding its administrator as a member are treated as a single logical operation.

### 7. UUID-Based Identifiers

UUIDs provide stable, unique identifiers for users, teams, boards and tasks without relying on sequential resource IDs.

### 8. HTTP API Integration

HTTP endpoints were implemented as an additional interface over the existing service layer.

This allows evaluators to interact with the application using standard API clients without duplicating business logic.

### 9. Minimal Dependencies

The application uses native Django functionality and Python standard library modules wherever possible.

This reduces installation complexity and keeps the project lightweight.

---

## Assumptions

The following assumptions were made for requirements that were not explicitly specified or contained ambiguities.

| Assumption | Rationale |
|---|---|
| `describe_user()` returns the display name under `description` | Preserves the response format specified in the supplied abstract class |
| `add_task()` requires `board_id` | The original request format does not identify the target board |
| `user_id` in task creation identifies the assigned user | Provides an unambiguous task assignment relationship |
| Maximum 50 total team members, including the administrator | Deliberately stricter interpretation of the stated 50-user request limit |
| Administrators are automatically team members | Maintains consistency between team ownership and membership |
| Administrators cannot be removed from their own teams while administrator | Prevents invalid administrator relationships |
| Changing the administrator adds the new administrator as a member if necessary | Maintains administrator membership consistency |
| Tasks can only be assigned to team members | Maintains valid project relationships |
| Members with incomplete tasks cannot be removed | Prevents incomplete tasks from losing valid team membership |
| Adding an existing member is a no-op | Prevents duplicate membership while allowing safe repeated requests |
| Duplicate user IDs within a request are rejected | Avoids ambiguous bulk operations |
| Removing a non-member raises an exception | Makes invalid membership operations explicit |
| Empty boards can be closed | An empty board contains no incomplete tasks |
| Repeated board closure is rejected | Prevents unnecessary changes to the completion timestamp |
| Closed boards cannot be modified through task operations | Preserves completed project information |
| Any supported task status can be selected on an open board | Allows flexible task management where transitions are unspecified |
| Reopening an incomplete task requires a valid team-member assignee | Maintains membership integrity |
| Names are case-sensitive and retained as supplied | Provides predictable uniqueness behavior |
| Descriptions may be empty | Descriptions are supplementary information |
| Unspecified mutation responses return `{}` | Maintains a consistent JSON response format |
| Timestamps use ISO 8601 format | Provides a standardized and portable representation |
| Naive timestamps use the configured timezone | Ensures consistent datetime handling |
| Empty boards have 0% completion in reports | Avoids division-by-zero errors |
| Exported reports use unique filenames | Prevents accidental overwriting |

---

## Performance Considerations

The implementation uses several techniques to avoid unnecessary database operations:

- Bulk creation of team memberships.
- Bulk retrieval of users during membership validation.
- Efficient existence checks using Django ORM.
- Database-level uniqueness constraints.
- Related-object retrieval during report generation.
- Query filtering at the database level.
- Transactional multi-record updates.
- Reusable service and validation functions.

These techniques improve efficiency while keeping the implementation simple and appropriate for the expected assessment workload.

---

## Automated Testing

The project includes 128 automated tests covering normal workflows, boundary conditions, invalid inputs, business rules and database integrity.

### Test Distribution

| Test Module | Number of Tests |
|---|---:|
| Input Validators | 22 |
| User Management Service | 22 |
| Team Management Service | 29 |
| Board and Task Management Service | 36 |
| HTTP API Integration | 12 |
| Database Model Constraints | 7 |
| **Total** | **128** |

### Run the Complete Test Suite

```bash
python manage.py test factwise_planner -v 2
```

### Test Result

```text
----------------------------------------------------------------------
Ran 128 tests

OK
----------------------------------------------------------------------
```

All 128 tests passed successfully in a local test run.

Django uses an isolated test database, ensuring that automated tests do not modify normal application data.

### Important Test Scenarios

- Successful resource creation.
- Duplicate username rejection.
- Duplicate team name rejection.
- Maximum string length validation.
- Malformed JSON rejection.
- Invalid UUID rejection.
- Nonexistent resource handling.
- Duplicate team membership prevention.
- Maximum team capacity validation.
- Invalid task assignment rejection.
- Administrator removal prevention.
- Incomplete board closure rejection.
- Closed board modification prevention.
- Board report generation.
- HTTP error response validation.
- Database integrity constraint verification.

### Additional Verification Commands

```bash
python manage.py check
```

```bash
python manage.py makemigrations --check --dry-run
```

---

## Scope and Limitations

The application is designed as a local project planner for the FactWise coding assessment.

- Authentication and caller authorization are outside the supplied assessment scope.
- Team membership validation enforces task assignment rules rather than caller access permissions.
- SQLite is appropriate for local usage but has limitations for highly concurrent write workloads.
- HTTP endpoints are intended for local evaluation and are not hardened for public production deployment.
- No frontend or external services are required.

These decisions keep the implementation focused on the specified requirements while avoiding unnecessary complexity.

---

## Submission and Reproducibility

The final project includes:

- Complete application source code.
- Original abstract base classes.
- Concrete service implementations.
- Database migrations.
- Automated test suite.
- Dependency declarations.
- Project documentation.

The following generated files are excluded:

- SQLite database files.
- Python virtual environment.
- Installed third-party libraries.
- Python cache files.
- Generated board reports.
- Temporary files.

A clean database can be initialized after installing dependencies using:

```bash
python manage.py migrate
```

This allows the evaluator to reproduce the application environment independently.

---

## Conclusion

The FactWise Project Planner implements all 18 required API methods using a modular Django architecture with local SQLite persistence.

The implementation emphasizes clean abstractions, reusable validation, database integrity, consistent error handling, automated testing and simplicity.

The additional HTTP interface and formatted project board reports improve usability while maintaining the original abstract API contracts.

---

## Author

**Sahil Dhumal**

Developed as part of the FactWise Coding Assessment.

---