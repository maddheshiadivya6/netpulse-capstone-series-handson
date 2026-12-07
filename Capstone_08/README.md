# NetPulse Capstone 8: Django Fundamentals

An independent Django implementation of the NetPulse scenario. It has its own SQLite database and does not import or reuse any FastAPI, React, or earlier NetPulse database.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py check
python manage.py migrate
python manage.py makemigrations --check --dry-run
python manage.py test devices
```

On Windows PowerShell, activate with `.\.venv\Scripts\Activate.ps1`. Create an administrator interactively with `python manage.py createsuperuser`; do not put credentials in source control. Seed the 15 sample devices with `python manage.py seed_devices`.

## Run

```bash
python manage.py runserver 127.0.0.1:8085
```

Open `/` for the dashboard, `/devices/` for server-filtered inventory, or `/admin/` for Django Admin CRUD.

## Seed and ORM verification

A fresh database should display 15 total devices, 11 online, 4 offline, and 5 distinct locations. `python manage.py seed_devices` twice should create 15 records on the first run and 0 on the second. Existing learner records are preserved.

Useful shell demonstrations: `Device.objects.all()`, `count()`, `filter(status="Online")`, `filter(device_type="Router")`, `filter(location="Chennai")`, and `filter(device_name__icontains="Router")`.

## Evidence checklist

Capture Django Admin CRUD controls, the 15/11/4/5 dashboard on an otherwise empty database, search/status/type filter results, the working Add Device link, both seed command outputs, and passing `python manage.py test` output.

## Request flow

Browser request → URL route → view → Django ORM → this project's `db.sqlite3` → template → browser. The Device model defines the schema; migrations record schema changes. The seed command uses `get_or_create`, so reruns do not overwrite existing rows.