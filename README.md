# Event Management System (Django + MySQL)

Web-based Event Management System built using:

- Python (Django)
- MySQL (strict)
- Django Templates (HTML)
- Bootstrap 5 (styling)

## Features

- Custom user model with roles: **Admin**, **Organizer**, **Participant**
- Admin dashboard: all events, total registrations, revenue summary
- Organizer dashboard: own events, participant counts, per-event revenue, attendance updates
- Participant dashboard: search/filter active events, register/cancel, view registrations
- Registration rules:
  - No duplicate registration per event (unique constraint)
  - Capacity enforcement (prevents overbooking)
  - Transactional registration with row lock on the event
- Revenue calculation for paid events (`Paid registrations × ticket price`)

## Prerequisites

- Python 3.10+ recommended
- MySQL Server 8+ recommended

## Setup (Local)

### 1) Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

### 2) Install dependencies

```bash
pip install -r requirements.txt
```

### 3) Create MySQL database + user

Login to MySQL and run:

```sql
CREATE DATABASE event_management CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'event_user'@'localhost' IDENTIFIED BY 'event_pass';
GRANT ALL PRIVILEGES ON event_management.* TO 'event_user'@'localhost';
FLUSH PRIVILEGES;
```

### 4) Configure environment variables

Set these environment variables (example for bash), or copy `.env.example` to `.env`:

```bash
export MYSQL_DATABASE=event_management
export MYSQL_USER=event_user
export MYSQL_PASSWORD=event_pass
export MYSQL_HOST=127.0.0.1
export MYSQL_PORT=3306

export DJANGO_DEBUG=1
export DJANGO_SECRET_KEY="change-this-secret"
```

If you run into `Access denied for user 'root'@'localhost'`, that usually means your MySQL root account uses socket-based auth and cannot be used by Django. Create a dedicated DB user (as shown above) and set `MYSQL_USER`/`MYSQL_PASSWORD`.

### 5) Run migrations

```bash
python manage.py migrate
```

### 6) Create an admin user

```bash
python manage.py createsuperuser
```

Note: superusers automatically behave as **Admin** in dashboards.

### 7) Run the server

```bash
python manage.py runserver
```

Open:

- `http://127.0.0.1:8000/` (redirects to dashboard)
- `http://127.0.0.1:8000/admin/` (Django admin)

## Usage

- Register Organizer/Participant: `http://127.0.0.1:8000/accounts/register/`
- Login: `http://127.0.0.1:8000/accounts/login/`
- Dashboard: `http://127.0.0.1:8000/accounts/dashboard/`

## Notes

- MySQL is required (no SQLite configured).
- CSRF protection is enabled by default.
- Access control is role-based; organizers can only manage their own events.
