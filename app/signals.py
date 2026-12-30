from django.utils import timezone
from django.db.models.signals import post_save
from django.contrib.auth.models import User
from django.dispatch import receiver
from .models import LaundryProfile
from .notifications import send_welcome_email, send_cycle_done_email, send_5minute_reminder
from .models import LaundrySchedule

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        LaundryProfile.objects.create(user=instance)
        transaction.on_commit(lambda: send_welcome_email(instance))

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.laundryprofile.save()

@receiver (post_save, sender=LaundrySchedule)
def notify_when_cycle_done(sender, instance, created, **kwargs):
    if (
        not created and instance.stuatus == 'done'
        and intance._previous_status != 'done'):
        user = instance.user
        transaction.on_commit(lambda: send_cycle_done_email(user))

@receiver (post_save, sender=LaundrySchedule)
def notify_5minute_reminder(sender, instance, created, **kwargs):
    if not created and instance.status == 'scheduled':
        time_difference = instance.scheduled_for - timezone.now()
        if 0 < time_difference.total_seconds() <= 300:
            user = instance.user
            transaction.on_commit(lambda: send_5minute_reminder(user))