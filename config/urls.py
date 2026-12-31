"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path
from core import views

urlpatterns = [
    path('admin/', admin.site.urls),

    # Homepage
    path('', views.home, name='home'),

    # About page
    path('about/', views.about, name='about'),

    # How It Works page
    path('how-it-works/', views.how_it_works, name='how_it_works'),

    # Contact page
    path('contact/', views.contact, name='contact'),

    path('map/', views.foodloop_map, name='foodloop_map'),

    # Donor and NGO registration
    path('register/donor/', views.donor_register, name='donor_register'),
    path('register/ngo/', views.ngo_register, name='ngo_register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('donor/dashboard/', views.donor_dashboard, name='donor_dashboard'),

    path(
        'donor/donations/history/',
        views.donation_history,
        name='donation_history'
    ),
    path(
        'donor/donations/create/',
        views.create_donation,
        name='create_donation'
    ),

    path(
        'donor/donations/<int:donation_id>/edit/',
        views.edit_donation,
        name='edit_donation'
    ),
    path(
        'donor/donations/<int:donation_id>/cancel/',
        views.cancel_donation,
        name='cancel_donation'
    ),
    path(
        'donor/donations/<int:donation_id>/status/',
        views.update_donation_status,
        name='update_donation_status'
    ),
    path('ngo/dashboard/', views.ngo_dashboard, name='ngo_dashboard'),
    path(
        'ngo/pickups/history/',
        views.ngo_pickup_history,
        name='ngo_pickup_history'
    ),
    path(
        'ngo/donations/<int:donation_id>/',
        views.ngo_donation_detail,
        name='ngo_donation_detail'
    ),

    path(
        'donor/donations/<int:donation_id>/',
        views.donor_donation_detail,
        name='donor_donation_detail'
    ),
    path(
        'ngo/donations/<int:donation_id>/reserve/',
        views.reserve_donation,
        name='reserve_donation'
    ),
    path(
        'ngo/pickups/<int:pickup_id>/update-status/',
        views.update_pickup_status,
        name='update_pickup_status'
    ),
    # User Profile
    path('profile/', views.user_profile, name='user_profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
]