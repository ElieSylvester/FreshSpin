"""
Definition of views.
"""

from datetime import datetime, timedelta
from django.utils import timezone 
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from .forms import SignUpForm
from .forms import LaundryScheduleForm
from django.http import HttpRequest
from .models import LaundryProfile
from .models import LaundryHistory
from .models import LaundrySchedule
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login

"""
profile view for the schedule part
What this does
•	Retrieves only the logged-in user’s schedules.
•	Shows schedules that are currently scheduled or washing.
•	Sorts them from soonest to latest.
•	Sends them to the template using the name schedules.
"""

@login_required
def profile(request):
    profile = request.user.laundryprofile
    history = LaundryHistory.objects.filter(
        user=request.user
    ).order_by('-timestamp')

    schedules = LaundrySchedule.objects.filter(
        user=request.user,
        status__in=['scheduled', 'washing']
    ).order_by('scheduled_for')
    # Keep only bookings that have not ended yet.
    now = timezone.now()
    upcoming = []
    for schedule in schedules:
        end = schedule.scheduled_for + timedelta(minutes=schedule.duration_minutes)
        if end > now:
            upcoming.append(schedule)
    schedules = upcoming

    return render(
        request,
        'app/profile.html',
        {
            'profile': profile,
            'history': history,
            'schedules': schedules,
        }
    )

def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid(): 
            user = form.save()
            LaundryProfile.objects.create(
                user=user,
                address=form.cleaned_data['address'],
                phone_number=form.cleaned_data['phone_number'],
            )
            login(request, user)
            return redirect('schedule_create')  # Redirect to the booking page after successful signup
    else:
        form = SignUpForm()
    return render(request, 'app/signup.html', {'form': form})
"""
Adding the create Schedule view
This view will:
1.	Require the user to be logged in.
2.	Display the schedule form when the page is opened.
3.	Validate the form when submitted.
4.	Attach the schedule to the logged-in user.
5.	Save the schedule.
6.	Redirect the user to their profile.
"""

@login_required
def schedule_create(request):
    if request.method == 'POST':
        form = LaundryScheduleForm(request.POST)
        if form.is_valid():
            schedule = form.save(commit=False)
            schedule.user = request.user
            schedule.save()
            return redirect('profile')
    else:
        form = LaundryScheduleForm()
    return render(request, 'app/schedule_create.html', {'form': form})

"""
Edit a laundry schedule
What this does
•	Finds the schedule by ID.
•	Ensures it belongs to the logged-in user.
•	Prevents editing cancelled or completed schedules.
•	Reuses the existing scheduling form.
•	Applies future-time and conflict validation.
•	Saves the updated schedule.
•	Shows validation errors on the edit page if needed.
"""

@login_required

def schedule_edit(request, schedule_id):
    schedule = get_object_or_404(
        LaundrySchedule,
        id=schedule_id,
        user=request.user
    )

    if schedule.status not in ['scheduled', 'washing']:
        return redirect('profile')

    if request.method == 'POST':
        form = LaundryScheduleForm(
            request.POST,
            instance=schedule
        )

        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = LaundryScheduleForm(instance=schedule)

    return render(
        request,
        'app/schedule_edit.html',
        {
            'form': form,
            'schedule': schedule,
        }
    )

"""
Add the cancel view
This view will:
•	Requires the user to be logged in.
•	Accepts only POST requests.
•	Finds the schedule by its ID.
•	Ensures the schedule belongs to the logged-in user.
•	Changes its status to cancelled.
•	Redirects back to the profile.
•	Does not delete the record, so it can remain part of the history.
"""

@login_required
@require_POST
def schedule_cancel(request, schedule_id):
    schedule = get_object_or_404(LaundrySchedule, id=schedule_id, user=request.user)
    if schedule.status in ['scheduled', 'washing']:
        schedule.status = 'cancelled'
        schedule.save(update_fields=['status'])
    return redirect('profile')

def home(request):
    """Renders the home page with real machine availability."""
    now = timezone.now()
    machines = []

    for value, label in LaundrySchedule.MACHINE_CHOICES:
        # Latest booking that already started on this machine
        current = LaundrySchedule.objects.filter(
            machine=value,
            status__in=['scheduled', 'washing'],
            scheduled_for__lte=now,
        ).order_by('-scheduled_for').first()

        # Soonest booking still in the future on this machine
        next_booking = LaundrySchedule.objects.filter(
            machine=value,
            status__in=['scheduled', 'washing'],
            scheduled_for__gt=now,
        ).order_by('scheduled_for').first()

        busy_until = None
        if current:
            end = current.scheduled_for + timedelta(minutes=current.duration_minutes)
            if now < end:
                busy_until = end

        machines.append({
            'name': label,
            'busy_until': busy_until,
            'next_booking': next_booking,
        })

    return render(
        request,
        'app/index.html',
        {
            'title': 'Home',
            'machines': machines,
        }
    )

@login_required
def start_laundry(request):
    LaundryHistory.objects.create(user=request.user)
    return redirect('profile')  # Redirect to the profile page after starting laundry

def contact(request):
    """Renders the contact page."""
    assert isinstance(request, HttpRequest)
    return render(
        request,
        'app/contact.html',
        {
            'title':'Contact',
            'message':'Questions or feedback about FreshSpin?',
            'year':datetime.now().year,
        }
    )

def about(request):
    """Renders the about page."""
    assert isinstance(request, HttpRequest)
    return render(
        request,
        'app/about.html',
        {
            'title':'About',
            'message':'Book a washer or dryer before you head downstairs.',
            'year':datetime.now().year,
        }
    )


