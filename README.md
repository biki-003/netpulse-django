# NetPulse Django

A Django-based network inventory dashboard for **NetPulse Hands-on 8**. It uses
Django's ORM, templates, and admin interface with a local SQLite database.

This is an independent project: it does not import the
[NetPulse FastAPI/React application](https://github.com/biki-003/netpulse-full-stack)
or share its database. It is a learning project and does not probe real devices.

## Screenshots

The running application with optional demo data:

![Django dashboard with device counts](docs/screenshots/dashboard.png)

![Django device inventory](docs/screenshots/inventory.png)

## Features

- View device, online, offline, and distinct-location counts.
- Search inventory by name, ID, IP address, or location; combine type and status filters.
- Add, edit, and delete devices through Django admin after signing in.
- Store devices in SQLite using Django models and migrations.
- Populate 15 sample devices using an idempotent management command.

## Architecture

```mermaid
flowchart LR
    Browser["Browser"] --> URLs["Django URL routes"]
    URLs --> Views["Views and filters"]
    Views --> ORM["Django ORM"]
    ORM --> DB[("SQLite")]
    Views --> Templates["Django templates"]
    Templates --> Browser
    Browser --> Admin["Django admin"]
    Admin --> ORM
```

The dashboard and inventory pages read the database directly through the ORM.
Device management is handled by Django's authenticated admin interface.

## Requirements

- Python 3.10 or newer
- pip

## Setup and run

In the project directory, create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies, create database tables, and start the application:

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_devices
python manage.py runserver 127.0.0.1:8085
```

Open <http://127.0.0.1:8085/> for the dashboard or
<http://127.0.0.1:8085/devices/> for inventory. The SQLite database is created
locally as `db.sqlite3` and is ignored by Git.

### Django admin

Create a local administrator interactively:

```bash
python manage.py createsuperuser
```

Start the server and sign in at <http://127.0.0.1:8085/admin/>. The **Add Device**
buttons lead to admin and require an authorized login. Never commit credentials.

For local development, the application generates a temporary signing key on startup
unless `DJANGO_SECRET_KEY` is set in the environment. Without a stable key, signing
sessions become invalid after a restart. To keep sessions across restarts, generate a
private key with `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`
and set `DJANGO_SECRET_KEY` in your environment before starting the server. Keep the
key private and out of Git.

## Demo data

`python manage.py seed_devices` creates up to 15 predefined devices: five each of
routers, switches, and servers. A fresh database will show 11 online, four offline,
and five locations. Running the command again skips existing device IDs and does not
overwrite existing records. Screenshots use these sample records.

## Pages

| Path | Purpose |
| --- | --- |
| `/` | Dashboard with full-inventory counts |
| `/devices/` | Searchable, filterable inventory |
| `/admin/` | Authenticated Django administration |

For example, `/devices/?search=Chennai&device_type=Router&status=Online` combines
the three filters. Dashboard totals always reflect the full inventory.

## Tests and ORM examples

```bash
python manage.py check
python manage.py test devices
python manage.py shell
```

In the Django shell:

```python
from devices.models import Device

Device.objects.count()
Device.objects.filter(status="Online")
Device.objects.filter(device_type="Router", location="Chennai")
Device.objects.filter(device_name__icontains="router")
```

Tests use a separate test database and cover the model, dashboard, filters, admin
registration, and repeatable seeding.

## Project structure

```text
devices/
  models.py                     Device model
  views.py                      Dashboard and inventory views
  admin.py                      Admin configuration
  urls.py                       Application routes
  management/commands/          Demo-device seed command
  migrations/                   Database schema migrations
  templates/devices/            Dashboard and inventory templates
  tests.py                      Django tests
netpulse_django/                Project settings and root URLs
docs/screenshots/               Screenshots of the running application
manage.py                       Django management commands
```

## Limitations

The included settings are for local learning: `DEBUG` is enabled, hosts are limited
to local addresses, and production security and deployment configuration are not
provided. Inventory status is stored data, not the result of live network monitoring.
