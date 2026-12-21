"""
Definition of models.
"""

from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class LaundryProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    address = models.CharField(max_length=255)
    phone_number = models.CharField(max_length=15)
    preferred_day = models.CharField(max_length=10, blank=True)
    preferred_time = models.CharField(max_length=10, blank=True)
    def __str__(self):
        return self.user.username

class LaundryHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"{self.user.username} - {self.timestamp}"



    """ A model to store each planned laundry appointment 
    •	Which user made the appointment
    •	Date and time
    •	Optional machine
    •	Current status
    •	Creation time
    •	Completion time
    We will use one DateTimeField rather than separate date and time fields. This makes sorting, filtering, and sending reminders easier.
    """
class LaundrySchedule(models.Model): # A LaundrySchedule model to store each planned laundry appointment
    STATUS_CHOICES = [
        ('scheduled', 'Scheduled'),
        ('washing', 'Washing'),
        ('done', 'Done'),
        ('cancelled', 'Cancelled')
    ]

    DURATION_CHOICES = [
        (30, '30 minutes'),
        (60, '60 minutes'),
        (72, '72 minutes'),
        (90, '90 minutes'),
        (120, '120 minutes'),
        (180, '180 minutes'),
    ]

    MACHINE_CHOICES = [
        ('washer_1', 'Washer 1'),
        ('washer_2', 'Washer 2'),
        ('dryer_1', 'Dryer 1'),
        ('dryer_2', 'Dryer 2'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    scheduled_for = models.DateTimeField()
    duration_minutes = models.PositiveIntegerField(
        choices=DURATION_CHOICES,
        default=60
    )
    machine = models.CharField(max_length=20, choices=MACHINE_CHOICES)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='scheduled'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.user.username} - {self.scheduled_for} - {self.status}"

    # After creating and saving a new model you always need to run migrations to update the database schema. You can do this by running the following commands in your terminal:
    # python manage.py makemigrations
    # python manage.py migrate
