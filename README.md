# Device Monitoring API

## Overview

A Django REST API for monitoring device readings with time-series data ingestion and querying capabilities.

## Features

- Device management with location tracking
- Time-series reading storage
- Duplicate prevention (device + timestamp uniqueness)
- Summary statistics with date range filtering
- Bulk data import via CSV
- REST API endpoints for querying

## Setup Instructions

### Windows quickstart
1) Open PowerShell in this project folder.  
2) If this repo was copied from macOS/Linux, recreate the virtualenv so it uses Windows binaries:
```
Remove-Item -Recurse -Force venv  # only if venv already exists
py -m venv venv
```
3) Install dependencies (no need to manually activate):
```
.\venv\Scripts\python -m pip install --upgrade pip
.\venv\Scripts\python -m pip install -r requirements.txt
```
4) Apply migrations and run the server:
```
.\venv\Scripts\python manage.py migrate
.\venv\Scripts\python manage.py runserver
```
The API will be available at http://127.0.0.1:8000/

### macOS / Linux

1) Create and activate a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate
```

2) Install dependencies:
```bash
pip install -r requirements.txt
```

3) Run migrations:
```bash
python manage.py makemigrations
python manage.py migrate
```

4) (Optional) Load sample data:
```bash
python manage.py load_readings sample_data.csv
```

5) (Optional) Create a superuser:
```bash
python manage.py createsuperuser
```

6) Run the development server:
```bash
python manage.py runserver
```

The API will be available at http://localhost:8000/

## API Endpoints

### 1. List All Devices

**GET** `/api/devices/`

Returns a list of all devices with their latest reading.

**Example:**

```bash
curl http://localhost:8000/api/devices/
```

**Response:**

```json
[
    {
        "id": 1,
        "name": "Inverter-1",
        "location": null,
        "latest_reading": {
            "timestamp": "2025-01-04T14:00:00Z",
            "power": 243.1,
            "status": "OK"
        }
    },
    {
        "id": 2,
        "name": "Inverter-2",
        "location": null,
        "latest_reading": {
            "timestamp": "2025-01-04T14:00:00Z",
            "power": 190.4,
            "status": "OK"
        }
    }
]
```

### 2. Device Summary with Date Range

**GET** `/api/devices/<id>/summary/?from=YYYY-MM-DD&to=YYYY-MM-DD`

Returns summary statistics for a device over a specified date range.

**Query Parameters:**
- `from` (optional): Start date in YYYY-MM-DD format
- `to` (optional): End date in YYYY-MM-DD format
- **Default**: Last 30 days if no parameters provided

**Example:**

```bash
# Get summary for device 1 for January 2025
curl "http://localhost:8000/api/devices/1/summary/?from=2025-01-01&to=2025-01-31"

# Get summary for last 30 days (default)
curl "http://localhost:8000/api/devices/1/summary/"
```

**Response:**

```json
{
    "id": 1,
    "name": "Inverter-1",
    "location": null,
    "total_readings": 20,
    "average_power": 234.86,
    "max_power": 243.1,
    "min_power": 225.5,
    "status_distribution": {
        "OK": 19,
        "OFFLINE": 1
    }
}
```

**Error Responses:**

```json
// Invalid date range (from > to)
{
    "error": "from date must be <= to date"
}

// Invalid date format
{
    "error": "Invalid date format. Use YYYY-MM-DD: ..."
}

// Device not found
{
    "detail": "Not found."
}
```

### 3. Bulk Upload Readings

**POST** `/api/readings/bulk/`

Upload multiple readings at once. Automatically creates devices if they don't exist. Skips duplicate readings.

**Request Body:**

```json
[
    {
        "device_name": "Inverter-1",
        "timestamp": "2025-01-15T10:00:00Z",
        "power": 230.5,
        "status": "OK"
    },
    {
        "device_name": "Inverter-2",
        "timestamp": "2025-01-15T10:00:00Z",
        "power": 185.0,
        "status": "OFFLINE"
    }
]
```

**Example:**

```bash
curl -X POST http://localhost:8000/api/readings/bulk/ \
  -H "Content-Type: application/json" \
  -d '[
    {
        "device_name": "Inverter-1",
        "timestamp": "2025-01-15T10:00:00Z",
        "power": 230.5,
        "status": "OK"
    }
]'
```

**Response:**

```json
{
    "created": 1,
    "skipped": 0,
    "message": "Successfully processed 1 readings"
}
```

**Valid Status Values:**
- `OK`: Device operating normally
- `OFFLINE`: Device is offline
- `ERROR`: Device has encountered an error

**Validation Rules:**
- `power` must be >= 0
- `status` must be one of: OK, OFFLINE, ERROR
- `timestamp` must be valid ISO format
- Duplicates (same device + timestamp) are automatically skipped

## Management Commands

### Load Readings from CSV

Import device readings from a CSV file.

```bash
python manage.py load_readings <path_to_csv_file>
```

**CSV Format:**

```csv
device_name,timestamp,power,status
Inverter-1,2025-01-01T10:00:00,230.5,OK
Inverter-2,2025-01-01T10:00:00,180.0,OFFLINE
Inverter-3,2025-01-01T11:00:00,0.0,ERROR
```

**Features:**
- Automatically creates devices if they don't exist
- Skips duplicate readings (same device + timestamp)
- Validates all data before insertion
- Reports detailed error messages for invalid rows
- Provides summary of created, skipped, and error counts

**Example Output:**

```
Processing sample_data.csv...
Created 60 readings, Skipped 0 duplicates
Successfully loaded data from sample_data.csv
```

## Project Structure

```
device_monitoring/
├── manage.py                      # Django management script
├── requirements.txt               # Python dependencies
├── README.md                      # This file
├── THOUGHTS.md                    # Technical design decisions
├── sample_data.csv                # Sample data for testing
├── device_monitoring/             # Project settings
│   ├── __init__.py
│   ├── settings.py               # Django settings
│   ├── urls.py                   # Root URL configuration
│   ├── wsgi.py                   # WSGI application
│   └── asgi.py                   # ASGI application
└── monitoring/                    # Main application
    ├── __init__.py
    ├── models.py                 # Device and Reading models
    ├── serializers.py            # DRF serializers
    ├── views.py                  # API views
    ├── urls.py                   # App URL configuration
    ├── admin.py                  # Admin interface configuration
    └── management/
        └── commands/
            └── load_readings.py  # CSV import command
```

## Models

### Device

Represents a monitoring device.

**Fields:**
- `id` (AutoField): Primary key
- `name` (CharField): Unique device name (max 100 characters)
- `location` (CharField): Optional location (max 200 characters)

### Reading

Represents a single reading from a device.

**Fields:**
- `id` (AutoField): Primary key
- `device` (ForeignKey): Reference to Device
- `timestamp` (DateTimeField): When the reading was taken
- `power` (FloatField): Power reading (must be >= 0)
- `status` (CharField): Status (OK, OFFLINE, ERROR)

**Constraints:**
- Unique together on (`device`, `timestamp`) - prevents duplicates
- Default ordering by `-timestamp` (newest first)
- Database indexes on `timestamp` and (`device`, `timestamp`)

## Testing

### Run Django Tests

```bash
python manage.py test
```

### Check for Issues

```bash
python manage.py check
```

### Test API Endpoints with curl

```bash
# List all devices
curl http://localhost:8000/api/devices/

# Get device summary
curl "http://localhost:8000/api/devices/1/summary/?from=2025-01-01&to=2025-01-31"

# Bulk upload
curl -X POST http://localhost:8000/api/readings/bulk/ \
  -H "Content-Type: application/json" \
  -d '[{"device_name": "Test-Device", "timestamp": "2025-01-15T10:00:00Z", "power": 100.0, "status": "OK"}]'
```

## Pushing to GitHub

1. Initialize the repository (if not already):
```
git init
git add .
git commit -m "Initial commit"
```
2. Add your remote and push (replace URL with your repo):
```
git remote add origin https://github.com/<your-username>/<repo>.git
git branch -M main
git push -u origin main
```
`.gitignore` already excludes `db.sqlite3` and `venv/`, so only source files are pushed.

## Admin Interface

Access the Django admin interface at: http://localhost:8000/admin/

**Features:**
- View and manage devices
- View and filter readings by status, device, and date
- Search functionality
- Date hierarchy for readings

## Performance Considerations

### Database Optimization

- Uses `select_related('device')` when querying readings
- Uses `prefetch_related('readings')` when querying devices
- Database indexes on `timestamp` and composite `(device, timestamp)`
- Efficient ORM aggregations for summary statistics

### Query Optimization

- Single query for device list with latest readings
- Aggregation queries use Django ORM (Count, Avg, Max, Min)
- Pagination enabled (100 items per page by default)

## Error Handling

The API returns appropriate HTTP status codes:

- `200 OK`: Successful request
- `201 Created`: Resource successfully created
- `400 Bad Request`: Invalid parameters or data
- `404 Not Found`: Device not found
- `500 Internal Server Error`: Server error

All error responses include descriptive error messages.

## Security Notes

**⚠️ This is a development setup. For production:**

1. Change `SECRET_KEY` in `settings.py`
2. Set `DEBUG = False`
3. Configure `ALLOWED_HOSTS`
4. Use a production database (PostgreSQL, MySQL)
5. Use a production server (Gunicorn, uWSGI)
6. Add authentication and authorization
7. Enable HTTPS
8. Configure proper logging
9. Use environment variables for sensitive settings
10. Implement rate limiting

## Future Enhancements

- Add authentication and authorization (JWT, OAuth)
- Implement real-time monitoring with WebSockets
- Add data visualization endpoints
- Implement data retention policies
- Add alerting for abnormal readings
- Add unit tests and integration tests
- Add API documentation (Swagger/OpenAPI)
- Add caching (Redis)
- Add time-series database support (TimescaleDB)

## Troubleshooting

### Windows: `python`/`pip` not recognized
- Use the launcher: `py -m pip ...` or `.\venv\Scripts\python ...`.
- Ensure you're running commands from PowerShell or Command Prompt inside the project folder.

### Import Error: No module named 'rest_framework'

```bash
pip install djangorestframework
```

### Database Error: no such table

```bash
python manage.py migrate
```

### CSV Import Error: File not found

Ensure the CSV file path is correct and the file exists:

```bash
python manage.py load_readings sample_data.csv
```

### Port Already in Use

Run the server on a different port:

```bash
python manage.py runserver 8080
```

## License

This project is for educational purposes.

## Support

For issues and questions, please refer to the Django and Django REST Framework documentation:
- Django: https://docs.djangoproject.com/
- Django REST Framework: https://www.django-rest-framework.org/

