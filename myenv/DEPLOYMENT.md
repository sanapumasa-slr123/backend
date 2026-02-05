# Deployment Guide

## Production Deployment

### Prerequisites
- Python 3.8+
- PostgreSQL (recommended for production)
- Nginx or Apache (web server)
- Gunicorn (WSGI server)
- Supervisor or systemd (process management)

### Step 1: Environment Setup

1. **Clone Repository**
   ```bash
   git clone <repository-url>
   cd myenv
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   pip install gunicorn psycopg2-binary
   ```

### Step 2: Database Configuration

1. **Update settings.py for PostgreSQL**
   ```python
   DATABASES = {
       'default': {
           'ENGINE': 'django.db.backends.postgresql',
           'NAME': 'clickup_db',
           'USER': 'clickup_user',
           'PASSWORD': 'secure_password',
           'HOST': 'localhost',
           'PORT': '5432',
       }
   }
   ```

2. **Create Database**
   ```bash
   psql -U postgres
   CREATE DATABASE clickup_db;
   CREATE USER clickup_user WITH PASSWORD 'secure_password';
   ALTER ROLE clickup_user SET client_encoding TO 'utf8';
   ALTER ROLE clickup_user SET default_transaction_isolation TO 'read committed';
   ALTER ROLE clickup_user SET default_transaction_deferrable TO on;
   ALTER ROLE clickup_user SET timezone TO 'UTC';
   GRANT ALL PRIVILEGES ON DATABASE clickup_db TO clickup_user;
   ```

3. **Run Migrations**
   ```bash
   python manage.py migrate
   python manage.py populate_db
   ```

4. **Collect Static Files**
   ```bash
   python manage.py collectstatic --noinput
   ```

### Step 3: Environment Variables

Create a `.env` file:
```
DEBUG=False
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
DATABASE_URL=postgresql://clickup_user:secure_password@localhost/clickup_db
CORS_ALLOWED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
```

Install python-decouple and update settings.py:
```python
from decouple import config

DEBUG = config('DEBUG', default=False, cast=bool)
SECRET_KEY = config('SECRET_KEY')
ALLOWED_HOSTS = config('ALLOWED_HOSTS').split(',')
```

### Step 4: Gunicorn Configuration

Create `gunicorn_config.py`:
```python
import multiprocessing

bind = "127.0.0.1:8001"
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "sync"
max_requests = 1000
max_requests_jitter = 50
timeout = 30
keepalive = 2
```

Test Gunicorn:
```bash
gunicorn --config gunicorn_config.py myenv.wsgi:application
```

### Step 5: Nginx Configuration

Create `/etc/nginx/sites-available/clickup`:
```nginx
upstream clickup_app {
    server 127.0.0.1:8001;
}

server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;

    client_max_body_size 20M;

    location / {
        proxy_pass http://clickup_app;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
    }

    location /static/ {
        alias /var/www/clickup/staticfiles/;
    }

    location /media/ {
        alias /var/www/clickup/media/;
    }
}
```

Enable site:
```bash
sudo ln -s /etc/nginx/sites-available/clickup /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Step 6: SSL Certificate (Let's Encrypt)

```bash
sudo apt-get install certbot python3-certbot-nginx
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
```

Update Nginx to redirect HTTP to HTTPS:
```nginx
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl;
    server_name yourdomain.com www.yourdomain.com;
    
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    
    # ... rest of configuration
}
```

### Step 7: Process Management with Supervisor

Create `/etc/supervisor/conf.d/clickup.conf`:
```ini
[program:clickup]
command=/var/www/clickup/venv/bin/gunicorn --config gunicorn_config.py myenv.wsgi:application
directory=/var/www/clickup
user=www-data
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/clickup/gunicorn.log
```

Run:
```bash
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start clickup
```

### Step 8: Logging

Update settings.py:
```python
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': '/var/log/clickup/django.log',
        },
    },
    'root': {
        'handlers': ['file'],
        'level': 'INFO',
    },
}
```

### Step 9: Backups

Create backup script `/usr/local/bin/backup_clickup.sh`:
```bash
#!/bin/bash

BACKUP_DIR="/var/backups/clickup"
DATE=$(date +%Y%m%d_%H%M%S)

# Database backup
pg_dump -U clickup_user clickup_db > $BACKUP_DIR/db_$DATE.sql

# Gzip
gzip $BACKUP_DIR/db_$DATE.sql

# Keep only last 30 days
find $BACKUP_DIR -name "db_*.sql.gz" -mtime +30 -delete
```

Add to crontab:
```bash
0 2 * * * /usr/local/bin/backup_clickup.sh
```

---

## Docker Deployment

### Dockerfile

```dockerfile
FROM python:3.13-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copy and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install --no-cache-dir gunicorn

# Copy project
COPY . .

# Create static files directory
RUN mkdir -p /app/staticfiles

# Run migrations and collect static
RUN python manage.py migrate --noinput
RUN python manage.py collectstatic --noinput

# Expose port
EXPOSE 8000

# Run gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "4", "myenv.wsgi:application"]
```

### Docker Compose

```yaml
version: '3.8'

services:
  db:
    image: postgres:15
    environment:
      POSTGRES_DB: clickup_db
      POSTGRES_USER: clickup_user
      POSTGRES_PASSWORD: secure_password
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  web:
    build: .
    command: gunicorn --bind 0.0.0.0:8000 myenv.wsgi:application
    volumes:
      - .:/app
      - static_volume:/app/staticfiles
    ports:
      - "8000:8000"
    environment:
      - DEBUG=False
      - SECRET_KEY=your-secret-key
      - DATABASE_URL=postgresql://clickup_user:secure_password@db/clickup_db
    depends_on:
      - db

  nginx:
    image: nginx:latest
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - static_volume:/app/staticfiles
    depends_on:
      - web

volumes:
  postgres_data:
  static_volume:
```

Build and run:
```bash
docker-compose build
docker-compose up -d
```

---

## Monitoring

### Install Prometheus & Grafana

```bash
# In production environment
pip install django-prometheus
```

Update settings.py:
```python
INSTALLED_APPS = [
    # ...
    'django_prometheus',
]

MIDDLEWARE = [
    'django_prometheus.middleware.PrometheusBeforeMiddleware',
    # ... other middleware
    'django_prometheus.middleware.PrometheusAfterMiddleware',
]
```

### Health Checks

Set up periodic health checks:
```bash
curl https://yourdomain.com/api/v1/health/
```

---

## Security Checklist

- [ ] Set DEBUG = False
- [ ] Change SECRET_KEY to a unique value
- [ ] Update ALLOWED_HOSTS
- [ ] Configure CORS properly
- [ ] Use HTTPS/SSL
- [ ] Set secure cookies (CSRF, Session)
- [ ] Enable HSTS header
- [ ] Set Content-Security-Policy
- [ ] Regular security updates
- [ ] Use strong passwords
- [ ] Implement rate limiting
- [ ] Set up WAF (Web Application Firewall)
- [ ] Regular backups
- [ ] Monitor logs for suspicious activity

Update settings.py for security:
```python
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

SECURE_BROWSER_XSS_FILTER = True
X_FRAME_OPTIONS = 'DENY'
```

---

## Performance Optimization

1. **Database Indexing**
   ```python
   class Project(models.Model):
       project_name = models.CharField(max_length=255, db_index=True)
       status = models.CharField(..., db_index=True)
   ```

2. **Caching**
   ```python
   CACHES = {
       'default': {
           'BACKEND': 'django.core.cache.backends.redis.RedisCache',
           'LOCATION': 'redis://127.0.0.1:6379/1',
       }
   }
   ```

3. **Query Optimization**
   - Use `select_related()` for ForeignKey
   - Use `prefetch_related()` for reverse relations

4. **Asset Compression**
   - Use GZip compression in Nginx
   - Minify CSS/JS on frontend

---

## Troubleshooting

### Port Already in Use
```bash
lsof -i :8000
kill -9 <PID>
```

### Database Connection Error
```bash
psql -U clickup_user -d clickup_db -h localhost
```

### Static Files Not Loading
```bash
python manage.py collectstatic --clear
python manage.py collectstatic --noinput
```

### Permission Denied
```bash
sudo chown -R www-data:www-data /var/www/clickup
sudo chmod -R 755 /var/www/clickup
```

---

## Useful Commands

```bash
# Check processes
sudo supervisorctl status

# View logs
tail -f /var/log/clickup/gunicorn.log
tail -f /var/log/clickup/django.log

# Restart services
sudo systemctl restart nginx
sudo supervisorctl restart clickup

# Database backup
pg_dump -U clickup_user clickup_db > backup.sql

# Database restore
psql -U clickup_user clickup_db < backup.sql
```

---

## Performance Metrics

Monitor these metrics in production:

- **Response Time**: < 200ms for 95th percentile
- **Error Rate**: < 0.1% of requests
- **Database Connections**: < 10 per server
- **Memory Usage**: < 500MB per process
- **CPU Usage**: < 80% average

Use monitoring tools:
- New Relic
- DataDog
- Prometheus + Grafana
- ELK Stack
