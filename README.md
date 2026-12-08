
# StudioSlot

StudioSlot is a Django web application for discovering and booking
rehearsal studios, managing audio equipment, and organizing studio
reservations.

The project was developed as part of the SoftUni Django Advanced course.

## Features


## Live Website

StudioSlot is deployed on Railway.

https://studioslot-production.up.railway.app/

## GitHub Repository

https://github.com/nikolay1321/StudioSlot


### User Accounts
- User registration, login, and logout
- Extended user profiles with avatars and biographies
- Profile editing
- Two permission groups: Studio Hosts and Members

### Studio Management
- Create, view, update, and delete rehearsal studios
- Search studios by name and location
- Filter and sort studio listings
- Assign available audio equipment to studios
- Ownership-based access control

### Equipment Management
- Audio equipment categories
- Equipment creation, editing, and deletion
- Availability and daily rental prices
- Search, filtering, and sorting

### Reservations
- Book studios for specific dates and times
- Request additional equipment
- Prevent overlapping approved reservations
- Studio Host approval and rejection
- Edit or delete pending reservations
- Private booking history and dashboard

### Reviews
- Rate studios from 1 to 5
- Write, edit, and delete reviews
- Prevent duplicate reviews
- Prevent studio owners from reviewing their own studios
- Average ratings and custom star display

### REST API
- Public endpoints for studios, equipment, and reviews
- Authenticated reservation endpoints
- Django REST Framework serializers
- Custom permissions and ownership checks

### Background Tasks
- Celery and Redis integration
- Automatic equipment preparation checklists
- Background processing after reservation approval

### Additional Features
- Django admin panel
- Custom template tags and filters
- Custom 404 and 500 pages
- PostgreSQL database
- Responsive dark-themed interface
- Automated Django tests

## Technologies

- Python
- Django
- PostgreSQL
- Django REST Framework
- Celery
- Redis
- Docker
- WhiteNoise
- HTML and CSS
- Git and GitHub

## Django Applications

The project contains six Django applications:

- `accounts` - Authentication and user profiles
- `studios` - Rehearsal studio management
- `equipment` - Audio equipment management
- `reservations` - Bookings and approvals
- `reviews` - Ratings and reviews
- `api` - REST API endpoints

## Local Installation

### 1. Clone the repository

```bash
git clone https://github.com/nikolay1321/StudioSlot.git
cd StudioSlot
```

### 2. Create and activate a virtual environment

On Windows PowerShell:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env`:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and configure the Django secret key, PostgreSQL
connection, and Redis settings.

PostgreSQL must be installed, and the database specified in the
configuration must exist.

Never commit the real `.env` file to GitHub.

### 5. Apply database migrations

```powershell
python manage.py migrate
```

### 6. Create an administrator

```powershell
python manage.py createsuperuser
```

Use Django Admin to configure the Studio Hosts and Members
permission groups.

### 7. Start the Django server

```powershell
python manage.py runserver
```

Open:

http://127.0.0.1:8000/

## Running Background Tasks

Redis can be started using Docker:

```powershell
docker run -d --name studioslot-redis -p 127.0.0.1:6379:6379 redis:7-alpine
```

If the container already exists:

```powershell
docker start studioslot-redis
```

Check Redis:

```powershell
docker exec studioslot-redis redis-cli ping
```

Expected response:

```text
PONG
```

Start the Celery worker in a separate terminal:

```powershell
python -m celery -A config worker --loglevel=info --pool=solo
```

The `solo` pool is used for local Windows development.

Once Django, Redis, and Celery are running, approving a reservation
automatically generates its equipment preparation checklist.

## REST API

The following endpoints are available:

| Endpoint | Description |
|---|---|
| `/api/` | API root |
| `/api/studios/` | Studios |
| `/api/equipment/` | Equipment |
| `/api/reservations/` | Reservations |
| `/api/reviews/` | Reviews |

The API uses Django authentication and permissions.

## Automated Tests

Run all tests:

```powershell
python manage.py test
```

The project currently contains 42 automated tests covering
reservations, studios, reviews, ownership permissions,
validation, API access, and background tasks.

## Deployment

The project includes environment-based settings, WhiteNoise static
file handling, Gunicorn, and PostgreSQL support.

A production deployment also requires HTTPS, appropriate host settings,
a production Redis service, a Celery worker, and persistent storage
for uploaded media.

## Repository

https://github.com/nikolay1321/StudioSlot
