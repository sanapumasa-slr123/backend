# API Endpoints Reference

## Base URL
```
http://localhost:8000/api/v1
```

## Authentication

### Obtain Access Token
```
POST /token/
```

**Body:**
```json
{
  "username": "admin",
  "password": "admin123"
}
```

**Response (200):**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

### Refresh Access Token
```
POST /token/refresh/
```

**Body:**
```json
{
  "refresh": "your-refresh-token"
}
```

**Response (200):**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

---

## Utility Endpoints

### Health Check
```
GET /health/
```

**Response (200):**
```json
{
  "status": "healthy",
  "message": "ClickUp API is running",
  "version": "1.0.0"
}
```

### Get Status Options
```
GET /options/statuses/
Authorization: Bearer <access_token>
```

**Response (200):**
```json
{
  "statuses": [
    {"value": "CREATED", "label": "Created"},
    {"value": "IN_PROGRESS", "label": "In Progress"},
    {"value": "OVERDUE", "label": "Overdue"},
    {"value": "COMPLETED", "label": "Completed"}
  ]
}
```

### Get Role Options
```
GET /options/roles/
Authorization: Bearer <access_token>
```

**Response (200):**
```json
{
  "roles": [
    {"value": "ADMIN", "label": "Admin"},
    {"value": "MANAGER", "label": "Manager"},
    {"value": "USER", "label": "User"}
  ]
}
```

---

## User Endpoints

### List All Users
```
GET /users/
Authorization: Bearer <access_token>
```

**Permission:** Admin only

**Response (200):**
```json
[
  {
    "id": 1,
    "first_name": "Admin",
    "last_name": "User",
    "username": "admin",
    "email": "admin@clickup.com",
    "role": "ADMIN"
  }
]
```

### Create User
```
POST /users/create/
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Permission:** Admin only

**Body:**
```json
{
  "first_name": "John",
  "last_name": "Doe",
  "username": "john",
  "email": "john@clickup.com",
  "role": "MANAGER",
  "password": "securepassword123"
}
```

**Response (201):**
```json
{
  "message": "User created successfully",
  "data": {
    "id": 2,
    "first_name": "John",
    "last_name": "Doe",
    "username": "john",
    "email": "john@clickup.com",
    "role": "MANAGER"
  }
}
```

---

## Project Endpoints

### List Projects
```
GET /projects/
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `search`: Search by project name or description (optional)
- `status`: Filter by status - CREATED, IN_PROGRESS, OVERDUE, COMPLETED (optional)

**Examples:**
```
GET /projects/?search=website
GET /projects/?status=IN_PROGRESS
GET /projects/?search=mobile&status=CREATED
```

**Permission:** Authenticated users (filtered by role)
- Admin: sees all projects
- Manager: sees only assigned projects
- User: sees projects with assigned tasks

**Response (200):**
```json
[
  {
    "id": 1,
    "project_name": "Website Redesign",
    "project_description": "Complete redesign",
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

### Get Project Details
```
GET /projects/{project_id}/
Authorization: Bearer <access_token>
```

**Permission:** Authenticated users (role-based access)

**Response (200):**
```json
{
  "id": 1,
  "project_name": "Website Redesign",
  "project_description": "Complete redesign",
  "status": "IN_PROGRESS",
  "hours_consumed": 24,
  "assigned_to": 2,
  "assigned_to_detail": {...},
  "start_date": "2026-02-05",
  "end_date": "2026-03-07",
  "tasks": [
    {
      "id": 1,
      "project": 1,
      "task_name": "Design Homepage",
      "task_description": "Create new homepage",
      "status": "IN_PROGRESS",
      "hours_consumed": 0,
      "user_assigned": 4,
      "user_assigned_detail": {...},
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

### Create Project
```
POST /projects/create/
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Permission:** Admin only

**Body:**
```json
{
  "project_name": "New Project",
  "project_description": "Project description",
  "assigned_to": 2,
  "start_date": "2026-02-05",
  "end_date": "2026-03-07"
}
```

**Response (201):**
```json
{
  "message": "Project created successfully",
  "data": {...}
}
```

**Note:** 
- If start_date equals today, status is set to "IN_PROGRESS"
- Otherwise, status is "CREATED"

### Update Project
```
PUT /projects/{project_id}/update/
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Permission:** Admin only

**Body** (all fields optional):
```json
{
  "project_name": "Updated Name",
  "project_description": "Updated description",
  "status": "COMPLETED",
  "assigned_to": 3,
  "start_date": "2026-02-05",
  "end_date": "2026-03-07"
}
```

**Response (200):**
```json
{
  "message": "Project updated successfully",
  "data": {...}
}
```

### Delete Project
```
DELETE /projects/{project_id}/delete/
Authorization: Bearer <access_token>
```

**Permission:** Admin only

**Response (200):**
```json
{
  "message": "Project \"Project Name\" deleted successfully"
}
```

---

## Task Endpoints

### Create Task
```
POST /projects/{project_id}/task/create/
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Permission:** Admin and Manager only
- Admin: Can assign to any manager or user
- Manager: Can only assign to users (and only in their assigned projects)

**Body:**
```json
{
  "task_name": "Task Name",
  "task_description": "Task description",
  "user_assigned": 4,
  "start_date": "2026-02-05",
  "end_date": "2026-02-10"
}
```

**Response (201):**
```json
{
  "message": "Task created successfully",
  "data": {
    "id": 7,
    "project": 1,
    "task_name": "Task Name",
    "task_description": "Task description",
    "status": "IN_PROGRESS",
    "hours_consumed": 0,
    "user_assigned": 4,
    "user_assigned_detail": {...},
    "start_date": "2026-02-05",
    "end_date": "2026-02-10",
    "created_at": "2026-02-05T11:15:00Z",
    "updated_at": "2026-02-05T11:15:00Z"
  }
}
```

**Note:** 
- If start_date equals today, status is set to "IN_PROGRESS"
- Otherwise, status is "CREATED"

### Update Task
```
PUT /projects/{project_id}/task/{task_id}/update/
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Permission:** Admin and assigned Manager only

**Body** (all fields optional):
```json
{
  "task_name": "Updated Task",
  "task_description": "Updated description",
  "status": "COMPLETED",
  "user_assigned": 5,
  "start_date": "2026-02-05",
  "end_date": "2026-02-10"
}
```

**Response (200):**
```json
{
  "message": "Task updated successfully",
  "data": {...}
}
```

**Note:** When status is updated to "COMPLETED", hours are automatically calculated and project hours are updated.

### Delete Task
```
DELETE /projects/{project_id}/task/{task_id}/delete/
Authorization: Bearer <access_token>
```

**Permission:** Admin and assigned Manager only

**Response (200):**
```json
{
  "message": "Task \"Task Name\" deleted successfully"
}
```

---

## Error Responses

### 400 Bad Request
```json
{
  "field_name": [
    "Error message"
  ]
}
```

### 401 Unauthorized
```json
{
  "detail": "Authentication credentials were not provided."
}
```

### 403 Forbidden
```json
{
  "detail": "You do not have permission to perform this action."
}
```

Or

```json
{
  "error": "Custom error message"
}
```

### 404 Not Found
```json
{
  "detail": "Not found."
}
```

---

## Hours Calculation

### Automatic Hours Calculation
When a task is marked as `COMPLETED`:
1. System calculates hours from start_date to completed_date
2. Formula: (completed_date - start_date + 1) * 24 hours
3. If completed_date is not provided, current date is used

**Example:**
- Task start_date: 2026-02-01
- Task completed on: 2026-02-05
- Hours: (2026-02-05 - 2026-02-01 + 1) * 24 = 5 * 24 = **120 hours**

### Project Hours
- Updated automatically when task hours change
- Sum of all hours from COMPLETED tasks in the project

---

## Filtering & Search

### Project Search
```
GET /projects/?search=website
GET /projects/?search=mobile&status=IN_PROGRESS
```

### Status Filter
Valid statuses:
- `CREATED`
- `IN_PROGRESS`
- `OVERDUE`
- `COMPLETED`

---

## Rate Limiting

Currently not implemented, but can be added per endpoints as needed.

---

## Pagination

Default pagination: 10 items per page

To implement:
```
GET /projects/?page=2
```

---

## Summary Table

| Method | Endpoint | Permission | Description |
|--------|----------|-----------|-------------|
| POST | `/token/` | Public | Get access token |
| POST | `/token/refresh/` | Public | Refresh token |
| GET | `/health/` | Public | Health check |
| GET | `/options/statuses/` | Auth | Get status options |
| GET | `/options/roles/` | Auth | Get role options |
| GET | `/users/` | Admin | List users |
| POST | `/users/create/` | Admin | Create user |
| GET | `/projects/` | Auth | List projects |
| GET | `/projects/{id}/` | Auth | Get project detail |
| POST | `/projects/create/` | Admin | Create project |
| PUT | `/projects/{id}/update/` | Admin | Update project |
| DELETE | `/projects/{id}/delete/` | Admin | Delete project |
| POST | `/projects/{id}/task/create/` | Admin, Manager | Create task |
| PUT | `/projects/{id}/task/{tid}/update/` | Admin, Manager | Update task |
| DELETE | `/projects/{id}/task/{tid}/delete/` | Admin, Manager | Delete task |
