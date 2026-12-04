
# Project Management API

A backend REST API built using Django REST Framework and PostgreSQL to manage projects, team members, tasks, comments, and notifications.

## Features

- User registration and authentication using JWT
- Custom user roles: Admin, Manager, and Member
- Project creation and management
- Project membership management
- Task assignment and status tracking
- Task comments
- Notifications for task assignments and status changes
- Role-based permissions and access control
- Filtering, searching, ordering, and pagination
- Custom endpoint to retrieve the logged-in user's tasks
- API versioning
- Request throttling
- Interactive API documentation using Swagger and ReDoc

## Tech Stack

- Python
- Django
- Django REST Framework
- PostgreSQL
- Simple JWT
- django-filter
- drf-spectacular
- Git and GitHub

## Project Structure

```text
project-management-api/
│
├── accounts/
├── config/
├── notifications/
├── projects/
├── tasks/
├── .env.example
├── .gitignore
├── manage.py
├── schema.yml
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd project-management-api
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a template.

Update the PostgreSQL credentials and Django secret key.

### 5. Create the PostgreSQL database

Create a database named:

```sql
CREATE DATABASE project_management_db;
```

### 6. Apply migrations

```bash
python manage.py migrate
```

### 7. Start the development server

```bash
python manage.py runserver
```

The API will be available at:

http://127.0.0.1:8000/

## API Documentation

After starting the server:

- Swagger UI: http://127.0.0.1:8000/api/docs/
- ReDoc: http://127.0.0.1:8000/api/redoc/
- OpenAPI Schema: http://127.0.0.1:8000/api/schema/

## Main API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register/` | Register a user |
| GET | `/api/auth/profile/` | View user profile |
| POST | `/api/token/` | Obtain JWT tokens |
| POST | `/api/token/refresh/` | Refresh access token |
| GET, POST | `/api/v1/projects/` | List or create projects |
| GET, POST | `/api/v1/tasks/` | List or create tasks |
| GET | `/api/v1/tasks/my_tasks/` | Retrieve assigned tasks |
| GET, POST | `/api/v1/comments/` | List or create comments |
| GET | `/api/v1/notifications/` | Retrieve notifications |

All protected endpoints require JWT authentication.

## Running Tests

Run the automated test suite:

```bash
python manage.py test accounts projects tasks notifications
```

The current test suite contains 19 automated tests.

## Future Improvements

- Frontend integration using React
- Automated notification event testing
- Docker-based development environment
- CI/CD pipeline
- Production deployment
