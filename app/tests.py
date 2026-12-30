"""
This file demonstrates writing tests using the unittest module. These will pass
when you run "manage.py test".
"""

import django
from django.test import TestCase
from datetime import timedelta
from django.utils import timezone
from .forms import LaundryScheduleForm
from .models import LaundrySchedule
from django.contrib.auth.models import User

# TODO: Configure your database in settings.py and sync before running tests.

class ViewTest(TestCase):
    """Tests for the application views."""

    if django.VERSION[:2] >= (1, 7):
        # Django 1.7 requires an explicit setup() when running tests in PTVS
        @classmethod
        def setUpClass(cls):
            super(ViewTest, cls).setUpClass()
            django.setup()

    def test_home(self):
        """Tests the home page."""
        response = self.client.get('/')
        self.assertContains(response, 'Machine Availability', status_code=200)

    def test_contact(self):
        """Tests the contact page."""
        response = self.client.get('/contact/')
        self.assertContains(response, 'Contact', 3, 200)

    def test_about(self):
        """Tests the about page."""
        response = self.client.get('/about/')
        self.assertContains(response, 'About', status_code = 200)

class LaundryScheduleFormTests(TestCase):
    def test_future_schedule_is_valid(self):
        future_time = timezone.localtime(timezone.now()) + timedelta(hours=2)

        form = LaundryScheduleForm(data={
            'scheduled_for': future_time.strftime('%Y-%m-%dT%H:%M'),
            'duration_minutes': 60,
            'machine': 'washer_1',
        })

        self.assertTrue(form.is_valid(), form.errors)

    def test_past_schedule_is_invalid(self):
        past_time = timezone.localtime(timezone.now()) - timedelta(hours=2)

        form = LaundryScheduleForm(data={
            'scheduled_for': past_time.strftime('%Y-%m-%dT%H:%M'),
            'duration_minutes': 60,
            'machine': 'washer_1',
        })

        self.assertFalse(form.is_valid())
        self.assertIn('scheduled_for', form.errors)


class LaundryScheduleConflictTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpassword'
        )

        self.start_time = (
            timezone.localtime(timezone.now())
            + timedelta(days=1)
        )

        LaundrySchedule.objects.create(
            user=self.user,
            scheduled_for=self.start_time,
            duration_minutes=72,
            machine='washer_1',
            status='scheduled'
        )

    def test_overlapping_same_machine_is_invalid(self):
        overlapping_time = self.start_time + timedelta(minutes=30)

        form = LaundryScheduleForm(data={
            'scheduled_for': overlapping_time.strftime(
                '%Y-%m-%dT%H:%M'
            ),
            'duration_minutes': 60,
            'machine': 'washer_1',
        })

        self.assertFalse(form.is_valid())
        self.assertTrue(form.non_field_errors())

    def test_same_time_different_machine_is_valid(self):
        form = LaundryScheduleForm(data={
            'scheduled_for': self.start_time.strftime(
                '%Y-%m-%dT%H:%M'
            ),
            'duration_minutes': 60,
            'machine': 'washer_2',
        })

        self.assertTrue(form.is_valid(), form.errors)