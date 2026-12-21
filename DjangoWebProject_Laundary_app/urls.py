"""
Definition of urls for DjangoWebProject_Laundary_app.
"""

from datetime import datetime
from django.urls import path
from django.contrib import admin
from django.contrib.auth.views import LoginView, LogoutView
from app import forms, views



urlpatterns = [

    path('', views.home, name='home'),
    path('contact/', views.contact, name='contact'),
    path('about/', views.about, name='about'),
    path('start_laundry/', views.start_laundry, name='start_laundry'),
    path('signup/', views.signup, name='signup'),
    path('schedule/create/', views.schedule_create, name='schedule_create'),
    path('schedule/<int:schedule_id>/edit/', views.schedule_edit, name='schedule_edit'),
    path('schedule/<int:schedule_id>/cancel/', views.schedule_cancel, name='schedule_cancel'),
    path('profile/', views.profile, name='profile'),
    path('login/',
         LoginView.as_view
         (
             template_name='app/login.html',
             authentication_form=forms.BootstrapAuthenticationForm,
             extra_context=
             {
                 'title': 'Log in',
                 'year' : datetime.now().year,
             }
         ),
         name='login'),
    path('logout/', LogoutView.as_view(next_page='/'), name='logout'),
    path('admin/', admin.site.urls),
]
