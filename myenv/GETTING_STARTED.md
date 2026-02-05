# Getting Started Guide

Quick start guide for the ClickUp Replacement Backend API.

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Git
- Postman or similar API testing tool (optional)

## Quick Setup (5 minutes)

### 1. Clone and Setup

```bash
cd path/to/project
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Run Migrations

```bash
python manage.py migrate
```

### 4. Populate Database with Sample Data

```bash
python manage.py populate_db
```

### 5. Start the Server

```bash
python manage.py runserver
```

Server running at: `http://localhost:8000`

## Testing the API

### Using Postman

1. Open Postman
2. Create new request
3. Get a token first:
   ```
   POST http://localhost:8000/api/v1/token/
   Body (JSON):
   {
     "username": "admin",
     "password": "admin123"
   }
   ```

4. Copy the `access` token from response
5. Add header to future requests:
   ```
   Authorization: Bearer <your_access_token>
   ```

6. Test an endpoint:
   ```
   GET http://localhost:8000/api/v1/users/
   ```

### Using cURL

```bash
# Get token
curl -X POST http://localhost:8000/api/v1/token/ \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'

# Use token to access endpoint
curl -X GET http://localhost:8000/api/v1/users/ \
  -H "Authorization: Bearer <token>"
```

### Using Python Requests

```python
import requests

# Get token
response = requests.post(
    'http://localhost:8000/api/v1/token/',
    json={'username': 'admin', 'password': 'admin123'}
)
token = response.json()['access']

# Use token
headers = {'Authorization': f'Bearer {token}'}
users = requests.get('http://localhost:8000/api/v1/users/', headers=headers)
print(users.json())
```

## Sample User Credentials

After running `populate_db`, use these to test:

### Admin
- Username: `admin`
- Password: `admin123`
- Can access everything

### Manager
- Username: `john`
- Password: `manager123`
- Can manage assigned projects

### Regular User
- Username: `alice`
- Password: `user123`
- Can view assigned tasks/projects

## Common Tasks

### Create a New User

```bash
curl -X POST http://localhost:8000/api/v1/users/create/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "Sarah",
    "last_name": "Connor",
    "username": "sarah",
    "email": "sarah@example.com",
    "role": "MANAGER",
    "password": "securepass123"
  }'
```

### Create a Project

```bash
curl -X POST http://localhost:8000/api/v1/projects/create/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "project_name": "My Project",
    "project_description": "Project description",
    "assigned_to": 2,
    "start_date": "2026-02-05",
    "end_date": "2026-03-15"
  }'
```

### Create a Task

```bash
curl -X POST http://localhost:8000/api/v1/projects/1/task/create/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "task_name": "Task 1",
    "task_description": "Do something",
    "user_assigned": 4,
    "start_date": "2026-02-05",
    "end_date": "2026-02-10"
  }'
```

### List Projects

```bash
curl -X GET http://localhost:8000/api/v1/projects/ \
  -H "Authorization: Bearer <token>"
```

### Get Project Details

```bash
curl -X GET http://localhost:8000/api/v1/projects/1/ \
  -H "Authorization: Bearer <token>"
```

## File Structure

```
myenv/
├── base/                          # Main application
│   ├── migrations/               # Database migrations
│   ├── management/               # Custom commands
│   ├── models.py                 # Database models
│   ├── views.py                  # API endpoints
│   ├── serializers.py            # Data serialization
│   ├── permissions.py            # Access control
│   ├── signals.py                # Automation logic
│   ├── urls.py                   # URL routing
│   ├── admin.py                  # Admin interface
│   └── apps.py                   # App config
├── myenv/                         # Project settings
│   ├── settings.py               # Configuration
│   ├── urls.py                   # Main router
│   ├── wsgi.py                   # Production server
│   └── asgi.py                   # Async server
├── manage.py                      # Django CLI
├── README.md                      # Full documentation
├── API_ENDPOINTS.md              # Endpoint reference
├── POSTMAN_TESTING_GUIDE.md      # Testing examples
├── DEPLOYMENT.md                 # Production setup
├── requirements.txt              # Python dependencies
└── db.sqlite3                    # Database file
```

## Key Concepts

### Roles

1. **Admin**
   - Create/edit/delete projects
   - Create/manage users
   - View all data
   - Create tasks anywhere

2. **Manager**
   - View only assigned projects
   - Create tasks in assigned projects
   - Assign tasks to users

3. **User**
   - View assigned tasks
   - View projects through tasks
   - Cannot create anything

### Project Status

- **CREATED**: Initial status (when start_date is in future)
- **IN_PROGRESS**: Currently running (when start_date is today)
- **OVERDUE**: Past end_date but not completed
- **COMPLETED**: Finished

### Hours Calculation

When a task is marked COMPLETED:
- Hours = (completed_date - start_date + 1) * 24
- Project hours auto-updated with sum of all completed tasks

Example:
- Started: Feb 1
- Completed: Feb 5
- Hours: (5 - 1 + 1) * 24 = 120 hours

## Troubleshooting

### Module Not Found Error
```bash
pip install -r requirements.txt
```

### Database Error
```bash
python manage.py migrate
python manage.py populate_db
```

### Port Already in Use
```bash
python manage.py runserver 8080
```

### Permission Denied
Make sure you're logged in with correct role for the action.

## Admin Interface

Access Django admin at: `http://localhost:8000/admin/`

Login with:
- Username: `admin`
- Password: `admin123`

Here you can:
- Create/edit/delete users, projects, tasks
- View all data
- Manage site configuration

## Environment Variables

Create `.env` file in project root:

```
DEBUG=True
SECRET_KEY=your-secret-key
ALLOWED_HOSTS=localhost,127.0.0.1
```

## Next Steps

1. Read [README.md](README.md) for full documentation
2. Check [API_ENDPOINTS.md](API_ENDPOINTS.md) for all endpoints
3. Use [POSTMAN_TESTING_GUIDE.md](POSTMAN_TESTING_GUIDE.md) for test examples
4. Review [DEPLOYMENT.md](DEPLOYMENT.md) for production setup

## Support

For issues:
1. Check the [README.md](README.md) troubleshooting section
2. Review error messages in console
3. Check database logs: `python manage.py shell`
4. Review code comments for implementation details

## Common Commands

```bash
# Create superuser
python manage.py createsuperuser

# Reset database
rm db.sqlite3
python manage.py migrate
python manage.py populate_db

# Run specific migration
python manage.py migrate base 0001

# Create migration
python manage.py makemigrations

# Shell access
python manage.py shell

# Check Django setup
python manage.py check

# View all routes
python manage.py show_urls
```

## Performance Tips

1. Use token refresh to avoid re-authentication
2. Filter projects by status to reduce data load
3. Search instead of fetching all items
4. Use pagination for large datasets
5. Implement caching on frontend

## Security Reminders

- Never share access tokens
- Use HTTPS in production
- Change default passwords
- Keep SECRET_KEY secret
- Don't commit .env files
- Regularly update dependencies

Enjoy using ClickUp Replacement! 🚀
