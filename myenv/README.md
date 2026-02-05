# ClickUp Replacement - Backend API

A comprehensive project management API built with Django and Django REST Framework, featuring role-based access control (RBAC), project management, task tracking, and JWT authentication.

## Table of Contents

- [Features](#features)
- [Technical Stack](#technical-stack)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the Server](#running-the-server)
- [API Endpoints](#api-endpoints)
- [Authentication](#authentication)
- [RBAC (Role-Based Access Control)](#rbac-role-based-access-control)
- [Testing with Postman](#testing-with-postman)
- [Database Schema](#database-schema)
- [Signals & Automation](#signals--automation)

## Features

- **User Management**: Create and manage users with three roles: Admin, Manager, and User
- **Project Management**: Create, view, and manage projects with status tracking
- **Task Management**: Organize tasks within projects with assignment and progress tracking
- **Role-Based Access Control**: Different features available based on user roles
- **Hours Tracking**: Automatic calculation of hours consumed for tasks and projects
- **JWT Authentication**: Secure API endpoints with SimpleJWT tokens
- **CORS Support**: Ready for frontend integration

## Technical Stack

- **Django 4.2**: Web framework
- **Django REST Framework**: REST API toolkit
- **SimpleJWT**: JWT authentication
- **SQLite**: Database (can be upgraded to PostgreSQL)
- **Python 3.13**: Programming language

## Installation

### Prerequisites

- Python 3.8+
- pip (Python package manager)
- Virtual Environment

### Steps

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd myenv
   ```

2. **Create and activate virtual environment**
   ```bash
   # Windows
   python -m venv .venv
   .venv\Scripts\activate
   
   # macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install django==4.2
   pip install djangorestframework
   pip install djangorestframework-simplejwt
   pip install django-cors-headers
   pip install python-decouple
   ```

4. **Apply migrations**
   ```bash
   python manage.py migrate
   ```

5. **Populate database with sample data**
   ```bash
   python manage.py populate_db
   ```

6. **Create a superuser (optional)**
   ```bash
   python manage.py createsuperuser
   ```

## Configuration

### Environment Variables

Create a `.env` file in the root directory:

```
DEBUG=True
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=localhost,127.0.0.1
```

### Settings Overview

The project is configured in `myenv/settings.py`:

- **Database**: SQLite (change to PostgreSQL in production)
- **JWT**: Access token lifetime: 1 hour, Refresh token: 1 day
- **CORS**: Configured for localhost:3000 and localhost:5173 (React/Vue dev servers)
- **Custom User Model**: Uses `base.CustomUser` instead of default Django User

## Running the Server

```bash
python manage.py runserver
```

The server will start at `http://localhost:8000`

Access admin panel: `http://localhost:8000/admin/`

## API Endpoints

### Base URL
```
http://localhost:8000/api/v1/
```

### Authentication Endpoints

#### 1. Obtain Tokens
- **POST** `/token/`
- **Description**: Get access and refresh tokens
- **Body**:
  ```json
  {
    "username": "admin",
    "password": "admin123"
  }
  ```
- **Response**:
  ```json
  {
    "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
  }
  ```

#### 2. Refresh Token
- **POST** `/token/refresh/`
- **Description**: Get new access token using refresh token
- **Body**:
  ```json
  {
    "refresh": "your-refresh-token"
  }
  ```

### User Endpoints

#### 1. List All Users
- **GET** `/users/`
- **Permission**: Admin only
- **Headers**: `Authorization: Bearer <access_token>`
- **Response**:
  ```json
  [
    {
      "id": 1,
      "first_name": "Admin",
      "last_name": "User",
      "username": "admin",
      "email": "admin@clickup.com",
      "role": "ADMIN"
    },
    {
      "id": 2,
      "first_name": "John",
      "last_name": "Doe",
      "username": "john",
      "email": "john@clickup.com",
      "role": "MANAGER"
    }
  ]
  ```

#### 2. Create User
- **POST** `/users/create/`
- **Permission**: Admin only
- **Headers**: `Authorization: Bearer <access_token>`
- **Body**:
  ```json
  {
    "first_name": "New",
    "last_name": "User",
    "username": "newuser",
    "email": "newuser@clickup.com",
    "role": "MANAGER",
    "password": "securepassword123"
  }
  ```
- **Response** (201 Created):
  ```json
  {
    "message": "User created successfully",
    "data": {
      "id": 5,
      "first_name": "New",
      "last_name": "User",
      "username": "newuser",
      "email": "newuser@clickup.com",
      "role": "MANAGER"
    }
  }
  ```

### Project Endpoints

#### 1. List Projects
- **GET** `/projects/`
- **Permission**: Authenticated users (role-based filtering)
- **Headers**: `Authorization: Bearer <access_token>`
- **Response**:
  ```json
  [
    {
      "id": 1,
      "project_name": "Website Redesign",
      "project_description": "Complete redesign of company website",
      "status": "IN_PROGRESS",
      "hours_consumed": 24,
      "assigned_to": 2,
      "assigned_to_detail": {
        "id": 2,
        "first_name": "John",
        "last_name": "Doe",
        "username": "john",
        "email": "john@clickup.com",
        "role": "MANAGER"
      },
      "start_date": "2026-02-05",
      "end_date": "2026-03-07",
      "task_count": 3,
      "created_at": "2026-02-05T10:30:00Z",
      "updated_at": "2026-02-05T10:30:00Z"
    }
  ]
  ```

#### 2. Get Project Details
- **GET** `/projects/{project_id}/`
- **Permission**: Authenticated users (role-based access)
- **Headers**: `Authorization: Bearer <access_token>`
- **Response**:
  ```json
  {
    "id": 1,
    "project_name": "Website Redesign",
    "project_description": "Complete redesign of company website",
    "status": "IN_PROGRESS",
    "hours_consumed": 24,
    "assigned_to": 2,
    "assigned_to_detail": {
      "id": 2,
      "first_name": "John",
      "last_name": "Doe",
      "username": "john",
      "email": "john@clickup.com",
      "role": "MANAGER"
    },
    "start_date": "2026-02-05",
    "end_date": "2026-03-07",
    "tasks": [
      {
        "id": 1,
        "project": 1,
        "task_name": "Design Homepage",
        "task_description": "Create new homepage design",
        "status": "IN_PROGRESS",
        "hours_consumed": 0,
        "user_assigned": 4,
        "user_assigned_detail": {
          "id": 4,
          "first_name": "Alice",
          "last_name": "Johnson",
          "username": "alice",
          "email": "alice@clickup.com",
          "role": "USER"
        },
        "start_date": "2026-02-05",
        "end_date": "2026-02-10",
        "created_at": "2026-02-05T10:30:00Z",
        "updated_at": "2026-02-05T10:30:00Z"
      }
    ],
    "created_at": "2026-02-05T10:30:00Z",
    "updated_at": "2026-02-05T10:30:00Z"
  }
  ```

#### 3. Create Project
- **POST** `/projects/create/`
- **Permission**: Admin only
- **Headers**: `Authorization: Bearer <access_token>`
- **Body**:
  ```json
  {
    "project_name": "New Project",
    "project_description": "This is a new project",
    "assigned_to": 2,
    "start_date": "2026-02-05",
    "end_date": "2026-03-07"
  }
  ```
- **Response** (201 Created):
  ```json
  {
    "message": "Project created successfully",
    "data": {
      "id": 3,
      "project_name": "New Project",
      "project_description": "This is a new project",
      "status": "IN_PROGRESS",
      "hours_consumed": 0,
      "assigned_to": 2,
      "assigned_to_detail": {...},
      "start_date": "2026-02-05",
      "end_date": "2026-03-07",
      "tasks": [],
      "created_at": "2026-02-05T11:00:00Z",
      "updated_at": "2026-02-05T11:00:00Z"
    }
  }
  ```

### Task Endpoints

#### 1. Create Task
- **POST** `/projects/{project_id}/task/create/`
- **Permission**: Admin and Manager only
- **Headers**: `Authorization: Bearer <access_token>`
- **Body**:
  ```json
  {
    "task_name": "Design Database Schema",
    "task_description": "Create the database schema for the project",
    "user_assigned": 4,
    "start_date": "2026-02-05",
    "end_date": "2026-02-10"
  }
  ```
- **Response** (201 Created):
  ```json
  {
    "message": "Task created successfully",
    "data": {
      "id": 7,
      "project": 1,
      "task_name": "Design Database Schema",
      "task_description": "Create the database schema for the project",
      "status": "IN_PROGRESS",
      "hours_consumed": 0,
      "user_assigned": 4,
      "user_assigned_detail": {
        "id": 4,
        "first_name": "Alice",
        "last_name": "Johnson",
        "username": "alice",
        "email": "alice@clickup.com",
        "role": "USER"
      },
      "start_date": "2026-02-05",
      "end_date": "2026-02-10",
      "created_at": "2026-02-05T11:15:00Z",
      "updated_at": "2026-02-05T11:15:00Z"
    }
  }
  ```

## Authentication

### How to Authenticate

1. **Get Tokens**
   - Send a POST request to `/api/v1/token/` with username and password
   - Receive `access` and `refresh` tokens in response

2. **Use Access Token**
   - Include token in every request header: `Authorization: Bearer <access_token>`
   - Token expires after 1 hour

3. **Refresh Token**
   - When access token expires, send POST request to `/api/v1/token/refresh/`
   - Include the refresh token to get a new access token
   - Refresh token expires after 1 day

## RBAC (Role-Based Access Control)

### Admin Role
- View all projects
- Create projects
- Assign projects to managers
- Create tasks (can assign to both managers and users)
- View and manage all users
- Create new users

### Manager Role
- View only assigned projects
- Create tasks within their projects
- Assign tasks to users only
- View users within their team

### User Role
- View projects linked through assigned tasks
- View tasks assigned to them
- Complete tasks

## Testing with Postman

### Setup Postman

1. **Create a new collection** named "ClickUp API"
2. **Add environment variables**:
   - `base_url`: `http://localhost:8000/api/v1`
   - `access_token`: (will be updated after login)
   - `refresh_token`: (will be updated after login)

### Test Workflow

#### Step 1: Obtain Token
```
POST {{base_url}}/token/
Content-Type: application/json

{
  "username": "admin",
  "password": "admin123"
}
```

After receiving response, set the `access_token` in environment variables from the response `access` field.

#### Step 2: List Users
```
GET {{base_url}}/users/
Authorization: Bearer {{access_token}}
```

#### Step 3: Create New User
```
POST {{base_url}}/users/create/
Authorization: Bearer {{access_token}}
Content-Type: application/json

{
  "first_name": "Test",
  "last_name": "User",
  "username": "testuser",
  "email": "testuser@clickup.com",
  "role": "MANAGER",
  "password": "testpass123"
}
```

#### Step 4: List Projects
```
GET {{base_url}}/projects/
Authorization: Bearer {{access_token}}
```

#### Step 5: Create Project
```
POST {{base_url}}/projects/create/
Authorization: Bearer {{access_token}}
Content-Type: application/json

{
  "project_name": "API Testing Project",
  "project_description": "Testing the API endpoints",
  "assigned_to": 2,
  "start_date": "2026-02-05",
  "end_date": "2026-02-28"
}
```

#### Step 6: Get Project Details
```
GET {{base_url}}/projects/1/
Authorization: Bearer {{access_token}}
```

#### Step 7: Create Task
```
POST {{base_url}}/projects/1/task/create/
Authorization: Bearer {{access_token}}
Content-Type: application/json

{
  "task_name": "API Integration Testing",
  "task_description": "Test all API endpoints",
  "user_assigned": 4,
  "start_date": "2026-02-05",
  "end_date": "2026-02-10"
}
```

### Test as Different Users

To test RBAC, repeat the workflow with different users:

**Manager Login**:
```
POST {{base_url}}/token/

{
  "username": "john",
  "password": "manager123"
}
```

**User Login**:
```
POST {{base_url}}/token/

{
  "username": "alice",
  "password": "user123"
}
```

## Database Schema

### CustomUser Model
```
- id (PK)
- username (Unique)
- email (Unique)
- first_name
- last_name
- role (ADMIN, MANAGER, USER)
- password
- is_active
- is_staff
- is_superuser
- date_joined
- last_login
```

### Project Model
```
- id (PK)
- project_name
- project_description
- status (CREATED, IN_PROGRESS, OVERDUE, COMPLETED)
- hours_consumed
- start_date
- end_date
- assigned_to (FK to CustomUser)
- created_at
- updated_at
```

### Task Model
```
- id (PK)
- project (FK to Project)
- task_name
- task_description
- status (CREATED, IN_PROGRESS, OVERDUE, COMPLETED)
- hours_consumed
- user_assigned (FK to CustomUser)
- start_date
- end_date
- completed_date
- created_at
- updated_at
```

## Signals & Automation

### Task Hours Calculation
When a task status is updated to `COMPLETED`:
1. System automatically calculates hours consumed
2. Formula: (completed_date - start_date + 1) * 24 hours
3. If completed_date is not provided, current date is used

### Project Hours Calculation
Whenever a task's hours are updated:
1. System automatically recalculates project's total hours
2. Formula: Sum of all hours from completed tasks in the project
3. Automatically saved to the project

### Example:
- Task start_date: 2026-02-01
- Task end_date: 2026-02-02 (not used for calculation)
- Marked completed on: 2026-02-05
- Hours consumed: (2026-02-05 - 2026-02-01 + 1) * 24 = 5 * 24 = 120 hours

## Troubleshooting

### Common Issues

1. **CORS Error**
   - Make sure frontend URL is added to `CORS_ALLOWED_ORIGINS` in settings.py

2. **Token Expired**
   - Use refresh token to get new access token
   - POST to `/api/v1/token/refresh/` with refresh token

3. **Permission Denied**
   - Check user role matches endpoint requirements
   - Ensure token is valid and includes proper headers

4. **Database Locked**
   - Delete `db.sqlite3` and run migrations again
   - Run `python manage.py migrate`

## File Structure

```
myenv/
├── base/                          # Main app
│   ├── migrations/               # Database migrations
│   ├── management/               # Custom commands
│   ├── models.py                 # Database models
│   ├── serializers.py            # DRF serializers
│   ├── views.py                  # API views
│   ├── permissions.py            # Custom permissions
│   ├── signals.py                # Signal handlers
│   ├── urls.py                   # URL routing
│   ├── admin.py                  # Admin configuration
│   └── apps.py                   # App configuration
├── myenv/                         # Project settings
│   ├── settings.py               # Django settings
│   ├── urls.py                   # Main URL router
│   ├── asgi.py                   # ASGI config
│   └── wsgi.py                   # WSGI config
├── manage.py                      # Django management
├── db.sqlite3                     # Database file
└── requirements.txt               # Python dependencies
```

## Future Enhancements

- [ ] Email notifications for task assignments
- [ ] File attachment support
- [ ] Comments on tasks
- [ ] Activity logs
- [ ] Advanced filtering and search
- [ ] Export to Excel/PDF
- [ ] Integration with third-party tools
- [ ] Mobile app

## License

MIT License - feel free to use this project

## Support

For issues or questions, please contact the development team.
checking for api/v1
example: http://127.0.0.1:8000/api/v1
git c