# FreshSpin

FreshSpin is a laundry booking app for residence halls. Students can see which washers and dryers are available, book a machine before heading downstairs, and manage or cancel their booking.

**Live demo:** https://eliesylvester.pythonanywhere.com/ (demo username: `demo`, password available on request)

## What it does

- Shows live machine availability on the home page, computed from real bookings. A machine shows as busy only while a booking is running, with the time it frees up. Otherwise it shows the next booked time.
- Lets students sign up, log in, and book a washer or dryer for a date, time, and duration.
- Blocks double booking. If a new booking overlaps an existing booking for the same machine, it is rejected with a clear message.
- Gives each student a My laundry page with their upcoming bookings, plus edit and cancel.
- Hides bookings that have already ended, so the upcoming list stays current.


## How double booking protection works

When a booking is submitted, FreshSpin checks the existing scheduled bookings for that machine. If the requested time range overlaps any of them, the booking is not saved and the student is asked to choose another time or machine. This is tested end to end: booking the same machine for the same time twice is blocked.

## Honest limitation

The machines do not report themselves to FreshSpin. Availability is based on the bookings students make, so if someone starts a load without booking, the board cannot know. Booking before starting, and cancelling when a machine is no longer needed, keeps it accurate for everyone. Connecting the app to the machines themselves is a future step.

## Tech stack

- Django 6.1.4
- Python
- SQLite
- Bootstrap 5 templates

SQLite is a deliberate tradeoff for now. It keeps deployment simple and free for a single hall, and the data model can move to PostgreSQL later if FreshSpin grows beyond one building.

## Run it locally

Clone the repo, then from the inner project folder (the one with `manage.py`):

    python -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    python manage.py migrate
    $env:DJANGO_DEBUG = "1"
    python manage.py runserver

Then open http://127.0.0.1:8000/ and sign up for an account.

Production settings are read from environment variables: `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, and `DJANGO_ALLOWED_HOSTS`. Debug is off unless a machine explicitly turns it on.

## Tests

    python manage.py test

7 tests cover the home, about, and contact pages and the core flows.

## Roadmap

- Email notifications when a booking is confirmed and when laundry is done.
- A lower friction way to mark a machine as in use, such as a QR code on each machine.
- Deployment for hall use, starting with one hall.