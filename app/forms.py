"""
Definition of forms.
"""

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from .models import LaundrySchedule
from datetime import timedelta

class SignUpForm(UserCreationForm):
    email = forms.EmailField(max_length=254, help_text='Required. Inform a valid email address.')
    address = forms.CharField(max_length=255)
    phone_number = forms.CharField(max_length=15)

    class Meta:
        model = User
        fields = ('username', 'email', 'address', 'phone_number', 'password1', 'password2')

class BootstrapAuthenticationForm(AuthenticationForm):
    """Authentication form which uses boostrap CSS."""
    username = forms.CharField(max_length=254,
                               widget=forms.TextInput({
                                   'class': 'form-control',
                                   'placeholder': 'User name'}))
    password = forms.CharField(label=_("Password"),
                               widget=forms.PasswordInput({
                                   'class': 'form-control',
                                   'placeholder':'Password'}))

"""This is the laundry schedule form 
    The form will allow a logged-in user to enter:
    •	The planned laundry date and time
    •	The machine they want to use
    It will also validate the date/time input before the data reaches the database.

    •	timezone.now() gets the current date and time.
    •	<= rejects both past times and the current time.
    •	A future time is accepted.
    •	The error appears directly below the date/time field.
    •	No migration is needed because this only changes form validation.
"""

class LaundryScheduleForm(forms.ModelForm):
    scheduled_for = forms.DateTimeField(
        input_formats=['%Y-%m-%dT%H:%M'],
        widget=forms.DateTimeInput(
            attrs={'type': 'datetime-local', 'class': 'form-control'},
            format='%Y-%m-%dT%H:%M'
        )
    )

    def clean_scheduled_for(self):
        scheduled_for = self.cleaned_data['scheduled_for']
        if scheduled_for <= timezone.now():
            raise forms.ValidationError('Please choose a future date and time.')
        return scheduled_for
    
    class Meta:
        model = LaundrySchedule
        fields = ['scheduled_for','duration_minutes', 'machine']
        widgets = {
            'duration_minutes': forms.Select( attrs={'class': 'form-control'}),
            'machine': forms.Select(
                attrs={'class': 'form-control',}
            ),
        }

    def clean(self):
        cleaned_data = super().clean()

        scheduled_for = cleaned_data.get('scheduled_for')
        duration_minutes = cleaned_data.get('duration_minutes')
        machine = cleaned_data.get('machine')

        if not scheduled_for or not duration_minutes or not machine:
            return cleaned_data

        new_end = scheduled_for + timedelta(
            minutes=duration_minutes
        )

        existing_schedules = LaundrySchedule.objects.filter(
            machine=machine,
            status__in=['scheduled', 'washing']
        ).exclude(
            pk=self.instance.pk
        )   

        for schedule in existing_schedules:
            existing_end = schedule.scheduled_for + timedelta(
                minutes=schedule.duration_minutes
            )

            overlaps = (
                scheduled_for < existing_end
                and new_end > schedule.scheduled_for
            )

            if overlaps:
                raise forms.ValidationError(
                    'This machine is already booked during that time. '
                    'Please choose another time or machine.'
                )

        return cleaned_data