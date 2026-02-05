# ClickUp API Testing Guide - Postman Collection

This document provides a complete testing guide for the ClickUp API endpoints using Postman.

## Environment Setup

### Variables to Create in Postman Environment

```
{
  "base_url": "http://localhost:8000/api/v1",
  "access_token": "",
  "refresh_token": "",
  "project_id": "1",
  "user_id": "2",
  "admin_token": "",
  "manager_token": "",
  "user_token": ""
}
```

## Sample Test Users

After running `python manage.py populate_db`, use these credentials:

### Admin User
- Username: `admin`
- Password: `admin123`
- Role: Admin
- Can: View everything, create projects/users, create tasks

### Manager Users
- Username: `john`
- Password: `manager123`
- Role: Manager
- Email: `john@clickup.com`

OR

- Username: `jane` (not in sample data, but create one)
- Password: `manager123`
- Role: Manager

### Regular Users
- Username: `alice`
- Password: `user123`
- Role: User
- Email: `alice@clickup.com`

OR

- Username: `bob`
- Password: `user123`
- Role: User
- Email: `bob@clickup.com`

OR

- Username: `charlie`
- Password: `user123`
- Role: User
- Email: `charlie@clickup.com`

## Complete Test Workflow

### 1. Authentication Tests

#### Test 1.1: Admin Login
```
POST {{base_url}}/token/
Content-Type: application/json

{
  "username": "admin",
  "password": "admin123"
}
```

**Expected Response (200)**:
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

**Action**: Copy the `access` value and set it as `access_token` in environment.

#### Test 1.2: Manager Login
```
POST {{base_url}}/token/
Content-Type: application/json

{
  "username": "john",
  "password": "manager123"
}
```

**Expected Response (200)**:
```json
{
  "access": "...",
  "refresh": "..."
}
```

#### Test 1.3: User Login
```
POST {{base_url}}/token/
Content-Type: application/json

{
  "username": "alice",
  "password": "user123"
}
```

#### Test 1.4: Refresh Token
```
POST {{base_url}}/token/refresh/
Content-Type: application/json

{
  "refresh": "{{refresh_token}}"
}
```

**Expected Response (200)**:
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

#### Test 1.5: Invalid Credentials
```
POST {{base_url}}/token/
Content-Type: application/json

{
  "username": "admin",
  "password": "wrongpassword"
}
```

**Expected Response (401)**:
```json
{
  "detail": "No active account found with the given credentials"
}
```

---

### 2. User Management Tests (Admin Only)

#### Test 2.1: List All Users
```
GET {{base_url}}/users/
Authorization: Bearer {{access_token}}
```

**Expected Response (200)**:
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
  },
  {
    "id": 4,
    "first_name": "Alice",
    "last_name": "Johnson",
    "username": "alice",
    "email": "alice@clickup.com",
    "role": "USER"
  }
]
```

#### Test 2.2: Create New User (Manager Role)
```
POST {{base_url}}/users/create/
Authorization: Bearer {{access_token}}
Content-Type: application/json

{
  "first_name": "Sarah",
  "last_name": "Connor",
  "username": "sarah",
  "email": "sarah@clickup.com",
  "role": "MANAGER",
  "password": "securepass123"
}
```

**Expected Response (201)**:
```json
{
  "message": "User created successfully",
  "data": {
    "id": 7,
    "first_name": "Sarah",
    "last_name": "Connor",
    "username": "sarah",
    "email": "sarah@clickup.com",
    "role": "MANAGER"
  }
}
```

#### Test 2.3: Create New User (Regular User Role)
```
POST {{base_url}}/users/create/
Authorization: Bearer {{access_token}}
Content-Type: application/json

{
  "first_name": "David",
  "last_name": "Miller",
  "username": "david",
  "email": "david@clickup.com",
  "role": "USER",
  "password": "userpass123"
}
```

#### Test 2.4: Create User with Missing Field (Validation Error)
```
POST {{base_url}}/users/create/
Authorization: Bearer {{access_token}}
Content-Type: application/json

{
  "first_name": "Invalid",
  "last_name": "User"
  // Missing username, email, role, password
}
```

**Expected Response (400)**:
```json
{
  "username": [
    "This field is required."
  ],
  "email": [
    "This field is required."
  ],
  "role": [
    "This field is required."
  ],
  "password": [
    "This field is required."
  ]
}
```

#### Test 2.5: List Users as Manager (Permission Denied)
```
GET {{base_url}}/users/
Authorization: Bearer {{manager_token}}
```

**Expected Response (403)**:
```json
{
  "error": "You do not have permission to access this endpoint"
}
```

---

### 3. Project Management Tests

#### Test 3.1: Admin - List All Projects
```
GET {{base_url}}/projects/
Authorization: Bearer {{access_token}}
```

**Expected Response (200)**:
```json
[
  {
    "id": 1,
    "project_name": "Website Redesign",
    "project_description": "Complete redesign of company website",
    "status": "IN_PROGRESS",
    "hours_consumed": 0,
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
    "created_at": "2026-02-05T19:42:38Z",
    "updated_at": "2026-02-05T19:42:38Z"
  },
  {
    "id": 2,
    "project_name": "Mobile App Development",
    "project_description": "Develop mobile app for iOS and Android",
    "status": "CREATED",
    "hours_consumed": 0,
    "assigned_to": 3,
    "assigned_to_detail": {
      "id": 3,
      "first_name": "Jane",
      "last_name": "Smith",
      "username": "jane",
      "email": "jane@clickup.com",
      "role": "MANAGER"
    },
    "start_date": "2026-02-10",
    "end_date": "2026-04-05",
    "task_count": 3,
    "created_at": "2026-02-05T19:42:38Z",
    "updated_at": "2026-02-05T19:42:38Z"
  }
]
```

#### Test 3.2: Manager - List Only Assigned Projects
```
GET {{base_url}}/projects/
Authorization: Bearer {{manager_token}}
```

**Expected Response (200)**:
```json
[
  {
    "id": 1,
    "project_name": "Website Redesign",
    "project_description": "Complete redesign of company website",
    "status": "IN_PROGRESS",
    "hours_consumed": 0,
    "assigned_to": 2,
    "assigned_to_detail": {...},
    "start_date": "2026-02-05",
    "end_date": "2026-03-07",
    "task_count": 3,
    "created_at": "2026-02-05T19:42:38Z",
    "updated_at": "2026-02-05T19:42:38Z"
  }
]
```
(Only returns the project assigned to the manager)

#### Test 3.3: User - List Projects via Tasks
```
GET {{base_url}}/projects/
Authorization: Bearer {{user_token}}
```

**Expected Response (200)**:
```json
[
  {
    "id": 1,
    "project_name": "Website Redesign",
    // ... project details
  },
  {
    "id": 2,
    "project_name": "Mobile App Development",
    // ... project details
  }
]
```
(Returns all projects with tasks assigned to the user)

#### Test 3.4: Get Project Details (Admin)
```
GET {{base_url}}/projects/1/
Authorization: Bearer {{access_token}}
```

**Expected Response (200)**:
```json
{
  "id": 1,
  "project_name": "Website Redesign",
  "project_description": "Complete redesign of company website",
  "status": "IN_PROGRESS",
  "hours_consumed": 0,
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
      "task_name": "Website Redesign - Task 1",
      "task_description": "Description for Task 1",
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
      "created_at": "2026-02-05T19:42:38Z",
      "updated_at": "2026-02-05T19:42:38Z"
    }
  ],
  "created_at": "2026-02-05T19:42:38Z",
  "updated_at": "2026-02-05T19:42:38Z"
}
```

#### Test 3.5: Get Project Details (Manager - Assigned Project)
```
GET {{base_url}}/projects/1/
Authorization: Bearer {{manager_token}}
```

**Expected Response (200)**: Same as Test 3.4

#### Test 3.6: Get Project Details (Manager - Different Project)
```
GET {{base_url}}/projects/2/
Authorization: Bearer {{manager_token}}
```
(Assuming manager is assigned to project 1, not 2)

**Expected Response (403)**:
```json
{
  "error": "You do not have permission to view this project"
}
```

#### Test 3.7: Create Project (Admin Only)
```
POST {{base_url}}/projects/create/
Authorization: Bearer {{access_token}}
Content-Type: application/json

{
  "project_name": "Cloud Migration",
  "project_description": "Migrate all services to cloud",
  "assigned_to": 2,
  "start_date": "2026-02-05",
  "end_date": "2026-04-30"
}
```

**Expected Response (201)**:
```json
{
  "message": "Project created successfully",
  "data": {
    "id": 3,
    "project_name": "Cloud Migration",
    "project_description": "Migrate all services to cloud",
    "status": "IN_PROGRESS",
    "hours_consumed": 0,
    "assigned_to": 2,
    "assigned_to_detail": {...},
    "start_date": "2026-02-05",
    "end_date": "2026-04-30",
    "tasks": [],
    "created_at": "2026-02-05T20:15:00Z",
    "updated_at": "2026-02-05T20:15:00Z"
  }
}
```

#### Test 3.8: Create Project with Future Start Date
```
POST {{base_url}}/projects/create/
Authorization: Bearer {{access_token}}
Content-Type: application/json

{
  "project_name": "Future Project",
  "project_description": "Starts in the future",
  "assigned_to": 2,
  "start_date": "2026-03-01",
  "end_date": "2026-04-30"
}
```

**Expected Response (201)**:
Status will be "CREATED" (not "IN_PROGRESS") because start_date is in the future

#### Test 3.9: Create Project as Manager (Permission Denied)
```
POST {{base_url}}/projects/create/
Authorization: Bearer {{manager_token}}
Content-Type: application/json

{
  "project_name": "Unauthorized Project",
  "project_description": "This should fail",
  "assigned_to": 2,
  "start_date": "2026-02-05",
  "end_date": "2026-04-30"
}
```

**Expected Response (403)**:
```json
{
  "detail": "You do not have permission to perform this action."
}
```

---

### 4. Task Management Tests

#### Test 4.1: Create Task (Admin)
```
POST {{base_url}}/projects/1/task/create/
Authorization: Bearer {{access_token}}
Content-Type: application/json

{
  "task_name": "Frontend Setup",
  "task_description": "Set up React project",
  "user_assigned": 4,
  "start_date": "2026-02-05",
  "end_date": "2026-02-07"
}
```

**Expected Response (201)**:
```json
{
  "message": "Task created successfully",
  "data": {
    "id": 7,
    "project": 1,
    "task_name": "Frontend Setup",
    "task_description": "Set up React project",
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
    "end_date": "2026-02-07",
    "created_at": "2026-02-05T20:30:00Z",
    "updated_at": "2026-02-05T20:30:00Z"
  }
}
```

#### Test 4.2: Create Task (Manager - Assigned Project)
```
POST {{base_url}}/projects/1/task/create/
Authorization: Bearer {{manager_token}}
Content-Type: application/json

{
  "task_name": "Backend API",
  "task_description": "Create REST API",
  "user_assigned": 4,
  "start_date": "2026-02-05",
  "end_date": "2026-02-20"
}
```

**Expected Response (201)**: Same format as Test 4.1

#### Test 4.3: Create Task (Manager - Unassigned Project)
```
POST {{base_url}}/projects/2/task/create/
Authorization: Bearer {{manager_token}}
Content-Type: application/json

{
  "task_name": "Some Task",
  "task_description": "Should fail",
  "user_assigned": 4,
  "start_date": "2026-02-05",
  "end_date": "2026-02-20"
}
```
(Assuming manager is only assigned to project 1)

**Expected Response (403)**:
```json
{
  "error": "You do not have permission to create tasks in this project"
}
```

#### Test 4.4: Create Task and Assign to Manager (Admin)
```
POST {{base_url}}/projects/1/task/create/
Authorization: Bearer {{access_token}}
Content-Type: application/json

{
  "task_name": "Team Coordination",
  "task_description": "Coordinate team activities",
  "user_assigned": 2,
  "start_date": "2026-02-05",
  "end_date": "2026-02-15"
}
```

**Expected Response (201)**: Admin can assign to both managers and users

#### Test 4.5: Create Task and Assign to Manager (Manager - Not Allowed)
```
POST {{base_url}}/projects/1/task/create/
Authorization: Bearer {{manager_token}}
Content-Type: application/json

{
  "task_name": "Should Fail",
  "task_description": "Can't assign to manager",
  "user_assigned": 2,
  "start_date": "2026-02-05",
  "end_date": "2026-02-15"
}
```

**Expected Response (403)**:
```json
{
  "error": "You do not have permission to assign this user"
}
```

#### Test 4.6: Create Task with Future Start Date
```
POST {{base_url}}/projects/1/task/create/
Authorization: Bearer {{access_token}}
Content-Type: application/json

{
  "task_name": "Future Task",
  "task_description": "Starts in future",
  "user_assigned": 4,
  "start_date": "2026-03-01",
  "end_date": "2026-03-15"
}
```

**Expected Response (201)**:
Status will be "CREATED" (not "IN_PROGRESS")

#### Test 4.7: Create Task without User Assignment (Optional)
```
POST {{base_url}}/projects/1/task/create/
Authorization: Bearer {{access_token}}
Content-Type: application/json

{
  "task_name": "Unassigned Task",
  "task_description": "No one assigned yet",
  "start_date": "2026-02-05",
  "end_date": "2026-02-15"
}
```

**Expected Response (201)**: Task created with user_assigned as null

---

### 5. Hours Calculation Tests

#### Test 5.1: Mark Task as Completed and Check Hours
First, create a task:
```
POST {{base_url}}/projects/1/task/create/
Authorization: Bearer {{access_token}}
Content-Type: application/json

{
  "task_name": "Hours Test Task",
  "task_description": "For testing hours calculation",
  "user_assigned": 4,
  "start_date": "2026-02-01",
  "end_date": "2026-02-03"
}
```

Get the task ID from response. Then access Django admin to mark it as COMPLETED:
- Go to http://localhost:8000/admin/
- Login with admin credentials
- Find the task and mark status as "COMPLETED"
- Save

Then retrieve the project to see updated hours:
```
GET {{base_url}}/projects/1/
Authorization: Bearer {{access_token}}
```

**Expected**: The task should have hours_consumed calculated, and project hours_consumed updated accordingly.

---

### 6. Permission and Authorization Tests

#### Test 6.1: Access Protected Endpoint Without Token
```
GET {{base_url}}/users/
```

**Expected Response (401)**:
```json
{
  "detail": "Authentication credentials were not provided."
}
```

#### Test 6.2: Access Protected Endpoint with Invalid Token
```
GET {{base_url}}/users/
Authorization: Bearer invalid.token.here
```

**Expected Response (401)**:
```json
{
  "detail": "Given token is invalid for any token type"
}
```

#### Test 6.3: User Trying to Access Admin Endpoint
```
GET {{base_url}}/users/
Authorization: Bearer {{user_token}}
```

**Expected Response (403)**:
```json
{
  "detail": "You do not have permission to perform this action."
}
```

---

## Summary of Test Cases

| Test # | Endpoint | Method | Role | Expected Status | Notes |
|--------|----------|--------|------|-----------------|-------|
| 1.1 | `/token/` | POST | Any | 200 | Admin login |
| 1.2 | `/token/` | POST | Any | 200 | Manager login |
| 1.3 | `/token/` | POST | Any | 200 | User login |
| 1.4 | `/token/refresh/` | POST | Any | 200 | Refresh token |
| 1.5 | `/token/` | POST | Any | 401 | Invalid credentials |
| 2.1 | `/users/` | GET | Admin | 200 | List all users |
| 2.2 | `/users/create/` | POST | Admin | 201 | Create manager |
| 2.3 | `/users/create/` | POST | Admin | 201 | Create user |
| 2.4 | `/users/create/` | POST | Admin | 400 | Validation error |
| 2.5 | `/users/` | GET | Manager | 403 | Permission denied |
| 3.1 | `/projects/` | GET | Admin | 200 | List all projects |
| 3.2 | `/projects/` | GET | Manager | 200 | List assigned projects |
| 3.3 | `/projects/` | GET | User | 200 | List via tasks |
| 3.4 | `/projects/{id}/` | GET | Admin | 200 | Get project details |
| 3.5 | `/projects/{id}/` | GET | Manager | 200 | Assigned project |
| 3.6 | `/projects/{id}/` | GET | Manager | 403 | Not assigned |
| 3.7 | `/projects/create/` | POST | Admin | 201 | Create project |
| 3.8 | `/projects/create/` | POST | Admin | 201 | Future start date |
| 3.9 | `/projects/create/` | POST | Manager | 403 | Permission denied |
| 4.1 | `/projects/{id}/task/create/` | POST | Admin | 201 | Create task |
| 4.2 | `/projects/{id}/task/create/` | POST | Manager | 201 | Assigned project |
| 4.3 | `/projects/{id}/task/create/` | POST | Manager | 403 | Not assigned |
| 4.4 | `/projects/{id}/task/create/` | POST | Admin | 201 | Assign to manager |
| 4.5 | `/projects/{id}/task/create/` | POST | Manager | 403 | Can't assign manager |
| 4.6 | `/projects/{id}/task/create/` | POST | Admin | 201 | Future task |
| 4.7 | `/projects/{id}/task/create/` | POST | Admin | 201 | Unassigned task |

---

## Notes

- Replace `{{base_url}}` with your actual base URL
- Replace `{{access_token}}` with token obtained from login
- All dates should be in `YYYY-MM-DD` format
- Remember to set environment variables after successful login
- Use the refresh endpoint to get new access tokens when they expire
