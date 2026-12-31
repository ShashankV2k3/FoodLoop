import os
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .decorators import role_required
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from .forms import (
    DonorRegistrationForm,
    NGORegistrationForm,
    UserProfileUpdateForm,
    DonorProfileUpdateForm,
    NGOProfileUpdateForm,
    FoodDonationForm,
    PickupForm
)
from .models import (
    UserProfile,
    DonorProfile,
    NGOProfile,
    FoodDonation,
    DonationMatch,
    Pickup,
    Notification
)


def home(request):
    return render(request, 'core/home.html')


def about(request):
    return render(request, 'core/about.html')

def how_it_works(request):
    return render(request, 'core/how_it_works.html')

def contact(request):
    return render(request, 'core/contact.html')

def foodloop_map(request):

    # Fetch NGOs with valid coordinates
    ngos = NGOProfile.objects.select_related(
        'location'
    ).filter(
        location__isnull=False,
        location__latitude__isnull=False,
        location__longitude__isnull=False
    )

    ngo_locations = [
        {
            'name': ngo.organization_name,
            'latitude': float(ngo.location.latitude),
            'longitude': float(ngo.location.longitude),
            'city': ngo.location.city,
            'locality': ngo.location.locality,
        }
        for ngo in ngos
    ]

    # Prepare an empty donation list for public visitors
    donation_locations = []

    # Only authenticated users can receive donation coordinates
    if request.user.is_authenticated:

        donations = FoodDonation.objects.select_related(
            'pickup_location'
        ).filter(
            status='AVAILABLE',
            expiry_at__gt=timezone.now(),
            pickup_location__isnull=False,
            pickup_location__latitude__isnull=False,
            pickup_location__longitude__isnull=False
        )

        donation_locations = [
            {
                'food_name': donation.food_name,
                'category': donation.get_category_display(),
                'quantity': float(donation.quantity),
                'unit': donation.unit,
                'latitude': float(donation.pickup_location.latitude),
                'longitude': float(donation.pickup_location.longitude),
            }
            for donation in donations
        ]

    return render(
        request,
        'core/foodloop_map.html',
        {
            'ngo_locations': ngo_locations,
            'donation_locations': donation_locations,
        }
    )

def donor_register(request):

    if request.method == 'POST':
        form = DonorRegistrationForm(request.POST)

        if form.is_valid():
            with transaction.atomic():

                user = User.objects.create_user(
                    username=form.cleaned_data['username'],
                    email=form.cleaned_data['email'],
                    password=form.cleaned_data['password']
                )

                user_profile = UserProfile.objects.create(
                    user=user,
                    role='DONOR',
                    phone=form.cleaned_data['phone']
                )

                DonorProfile.objects.create(
                    user_profile=user_profile,
                    organization_name=form.cleaned_data['organization_name'],
                    address=form.cleaned_data['address']
                )

            messages.success(
                request,
                'Donor account created successfully. Please log in.'
            )

            return redirect('login')

    else:
        form = DonorRegistrationForm()

    return render(
        request,
        'core/donor_register.html',
        {'form': form}
    )

def ngo_register(request):

    if request.method == 'POST':
        form = NGORegistrationForm(request.POST)

        if form.is_valid():
            with transaction.atomic():

                user = User.objects.create_user(
                    username=form.cleaned_data['username'],
                    email=form.cleaned_data['email'],
                    password=form.cleaned_data['password']
                )

                user_profile = UserProfile.objects.create(
                    user=user,
                    role='NGO',
                    phone=form.cleaned_data['phone']
                )

                NGOProfile.objects.create(
                    user_profile=user_profile,
                    organization_name=form.cleaned_data['organization_name'],
                    registration_number=form.cleaned_data['registration_number'],
                    address=form.cleaned_data['address']
                )

            messages.success(
                request,
                'NGO account created successfully. Please log in.'
            )

            return redirect('login')

    else:
        form = NGORegistrationForm()

    return render(
        request,
        'core/ngo_register.html',
        {'form': form}
    )

def user_login(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            messages.success(
                request,
                'You have logged in successfully.'
            )

            if user.profile.role == 'DONOR':
                return redirect('donor_dashboard')

            elif user.profile.role == 'NGO':
                return redirect('ngo_dashboard')

        else:

            messages.error(
                request,
                'Invalid username or password.'
            )

    return render(request, 'core/login.html')

@require_POST
def user_logout(request):

    logout(request)

    messages.success(
        request,
        'You have logged out successfully.'
    )

    return redirect('home')

@role_required('DONOR')
def donor_dashboard(request):

    donor = request.user.profile.donor_details

    donations = donor.donations.all().order_by('-created_at')

    total_donations = donor.donations.count()

    available_donations = donor.donations.filter(
        status='AVAILABLE',
        expiry_at__gt=timezone.now()
    ).count()

    reserved_donations = donor.donations.filter(
        status='RESERVED'
    ).count()

    completed_donations = donor.donations.filter(
        status='COMPLETED'
    ).count()

    notifications = request.user.profile.notifications.all().order_by('-created_at')[:10]

    return render(
        request,
        'core/donor_dashboard.html',
        {
            'donations': donations,
            'notifications': notifications,
            'total_donations': total_donations,
            'available_donations': available_donations,
            'reserved_donations': reserved_donations,
            'completed_donations': completed_donations
        }
    )


@role_required('DONOR')
def donation_history(request):

    donor = request.user.profile.donor_details

    donations = donor.donations.all().order_by('-created_at')

    return render(
        request,
        'core/donation_history.html',
        {
            'donations': donations
        }
    )


@role_required('DONOR')
def donor_donation_detail(request, donation_id):

    from .utils import find_nearby_ngos

    donor = request.user.profile.donor_details

    donation = get_object_or_404(
        FoodDonation,
        id=donation_id,
        donor=donor
    )

    nearby_ngos = find_nearby_ngos(
        donation,
        max_distance_km=50
    )

    return render(
        request,
        'core/donor_donation_detail.html',
        {
            'donation': donation,
            'nearby_ngos': nearby_ngos
        }
    )


@role_required('DONOR')
def create_donation(request):

    if request.method == 'POST':
        form = FoodDonationForm(request.POST)

        if form.is_valid():
            donation = form.save(commit=False)
            donation.donor = request.user.profile.donor_details
            donation.save()

            # Generate location-based matches for nearby NGOs
            from .utils import generate_location_matches
            generate_location_matches(donation)

            messages.success(
                request,
                'Your food donation has been created successfully!'
            )
            return redirect('donor_dashboard')

    else:
        form = FoodDonationForm()

    return render(
        request,
        'core/create_donation.html',
        {'form': form}
    )


@role_required('DONOR')
def edit_donation(request, donation_id):

    donor = request.user.profile.donor_details

    donation = get_object_or_404(
        FoodDonation,
        id=donation_id,
        donor=donor
    )

    if request.method == 'POST':

        form = FoodDonationForm(
            request.POST,
            instance=donation
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Your food donation has been updated successfully!'
            )

            return redirect('donor_dashboard')

    else:
        form = FoodDonationForm(instance=donation)

    return render(
        request,
        'core/edit_donation.html',
        {'form': form, 'donation': donation}
    )

DONATION_STATUS_TRANSITIONS = {
    'AVAILABLE': ['RESERVED', 'CANCELLED'],
    'RESERVED': ['PICKED_UP', 'CANCELLED'],
    'PICKED_UP': ['COMPLETED'],
    'COMPLETED': [],
    'CANCELLED': [],
}


@role_required('DONOR')
def cancel_donation(request, donation_id):

    donor = request.user.profile.donor_details

    donation = get_object_or_404(
        FoodDonation,
        id=donation_id,
        donor=donor
    )

    if donation.status in ['AVAILABLE', 'RESERVED']:

        donation.status = 'CANCELLED'
        donation.save(update_fields=['status'])

        messages.success(
            request,
            'Your food donation has been cancelled successfully!'
        )

    else:
        messages.error(
            request,
            'This donation cannot be cancelled because of its current status.'
        )

        return redirect('donor_dashboard')

    return render(
        request,
        'core/cancel_donation.html',
        {'donation': donation}
    )

@role_required('DONOR')
@require_POST
def update_donation_status(request, donation_id):

    donor = request.user.profile.donor_details

    donation = get_object_or_404(
        FoodDonation,
        id=donation_id,
        donor=donor
    )

    new_status = request.POST.get('status')

    allowed_statuses = DONATION_STATUS_TRANSITIONS.get(
        donation.status,
        []
    )

    if new_status in allowed_statuses:

        donation.status = new_status
        donation.save(update_fields=['status'])

        messages.success(
            request,
            'Donation status updated successfully!'
        )

    else:
        messages.error(
            request,
            'This donation status change is not allowed.'
        )

    return redirect('donor_dashboard')

@role_required('NGO')
def ngo_dashboard(request):

    ngo = request.user.profile.ngo_details

    notifications = request.user.profile.notifications.all().order_by('-created_at')[:10]
    total_available_donations = FoodDonation.objects.filter(
        status='AVAILABLE',
        expiry_at__gt=timezone.now()
    ).count()

    total_reserved_donations = FoodDonation.objects.filter(
        matches__ngo=ngo,
        matches__status='ACCEPTED',
        status='RESERVED'
    ).distinct().count()

    total_completed_pickups = Pickup.objects.filter(
        ngo=ngo,
        status='COMPLETED'
    ).count()

    total_cancelled_pickups = Pickup.objects.filter(
        ngo=ngo,
        status='CANCELLED'
    ).count()

    # Available donations
    donations = FoodDonation.objects.filter(
        status='AVAILABLE',
        expiry_at__gt=timezone.now()
    )

    # Search by food name or description
    search_query = request.GET.get('search', '').strip()
    category_filter = request.GET.get('category', '').strip()
    location_filter = request.GET.get('location', '').strip()
    expiry_filter = request.GET.get('expiry', '').strip()

    if search_query:
        donations = donations.filter(
            Q(food_name__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    if category_filter:
        donations = donations.filter(
            category=category_filter
        )

    if location_filter:
        donations = donations.filter(
            Q(pickup_location__city__icontains=location_filter) |
            Q(pickup_location__locality__icontains=location_filter) |
            Q(pickup_location__pincode__icontains=location_filter)
        )

    if expiry_filter:
        donations = donations.filter(
            expiry_at__date=expiry_filter
        )

    donations = donations.select_related(
        'donor',
        'donor__user_profile',
        'donor__user_profile__user',
        'pickup_location'
    ).order_by('expiry_at')

    # Donations reserved by this NGO
    reserved_donations = FoodDonation.objects.filter(
        matches__ngo=ngo,
        matches__status='ACCEPTED',
        status='RESERVED'
    ).select_related(
        'donor',
        'donor__user_profile',
        'donor__user_profile__user'
    ).order_by(
        'expiry_at'
    ).distinct()

    return render(
        request,
        'core/ngo_dashboard.html',
        {
            'donations': donations,
            'reserved_donations': reserved_donations,
            'total_available_donations': total_available_donations,
            'total_reserved_donations': total_reserved_donations,
            'total_completed_pickups': total_completed_pickups,
            'total_cancelled_pickups': total_cancelled_pickups,
            'notifications': notifications,
            'search_query': search_query,
            'category_filter': category_filter,
            'food_categories': FoodDonation.FOOD_CATEGORIES,
            'location_filter': location_filter,
            'expiry_filter': expiry_filter,
        }
    )
    
@role_required('NGO')
def ngo_pickup_history(request):

    ngo = request.user.profile.ngo_details

    pickups = ngo.pickups.select_related(
        'donation',
        'donation__donor',
        'donation__donor__user_profile',
        'donation__donor__user_profile__user'
    ).order_by('-created_at')

    return render(
        request,
        'core/ngo_pickup_history.html',
        {
            'pickups': pickups
        }
    )

@role_required('NGO')
def ngo_donation_detail(request, donation_id):

    donation = get_object_or_404(
        FoodDonation,
        id=donation_id,
        status='AVAILABLE',
        expiry_at__gt=timezone.now()
    )

    return render(
        request,
        'core/ngo_donation_detail.html',
        {
            'donation': donation,
            'pickup_form': PickupForm()
        }
    )

@role_required('NGO')
@require_POST
def reserve_donation(request, donation_id):

    ngo = request.user.profile.ngo_details

    form = PickupForm(request.POST)

    if not form.is_valid():
        messages.error(
            request,
            'Please provide a valid pickup schedule.'
        )
        return redirect(
            'ngo_donation_detail',
            donation_id=donation_id
        )

    with transaction.atomic():

        donation = get_object_or_404(
            FoodDonation.objects.select_for_update(),
            id=donation_id
        )

        if donation.status != 'AVAILABLE':
            messages.error(
                request,
                'This donation is no longer available.'
            )
            return redirect('ngo_dashboard')

        if donation.expiry_at <= timezone.now():
            messages.error(
                request,
                'This donation has expired.'
            )
            return redirect('ngo_dashboard')

        scheduled_at = form.cleaned_data['scheduled_at']

        if scheduled_at <= timezone.now():
            messages.error(
                request,
                'Pickup date and time must be in the future.'
            )
            return redirect(
                'ngo_donation_detail',
                donation_id=donation_id
            )

        if scheduled_at >= donation.expiry_at:
            messages.error(
                request,
                'Pickup must be scheduled before the food expires.'
            )
            return redirect(
                'ngo_donation_detail',
                donation_id=donation_id
            )

        match, created = DonationMatch.objects.get_or_create(
            donation=donation,
            ngo=ngo,
            defaults={
                'status': 'ACCEPTED'
            }
        )

        if not created:
            match.status = 'ACCEPTED'
            match.save(update_fields=['status'])

        pickup = form.save(commit=False)
        pickup.donation = donation
        pickup.ngo = ngo
        pickup.save()

        donation.status = 'RESERVED'
        donation.save(update_fields=['status'])

        DonationMatch.objects.filter(
            donation=donation,
            status='PENDING'
        ).exclude(
            ngo=ngo
        ).update(
            status='EXPIRED'
        )
        Notification.objects.create(
            recipient=donation.donor.user_profile,
            title='Your food donation has been reserved',
            message=(
                f'Your donation "{donation.food_name}" '
                f'has been reserved by {ngo.organization_name}. '
                f'Pickup has been scheduled.'
            ),
            notification_type='DONATION_RESERVED'
        )

    messages.success(
        request,
        'Donation reserved and pickup scheduled successfully!'
    )

    return redirect('ngo_dashboard')

@login_required
def user_profile(request):

    return render(
        request,
        'core/user_profile.html'
    )


@login_required
def edit_profile(request):

    user_profile = request.user.profile

    if request.method == 'POST':

        user_form = UserProfileUpdateForm(
            request.POST,
            instance=user_profile
        )

        if user_profile.role == 'DONOR':
            organization_form = DonorProfileUpdateForm(
                request.POST,
                instance=user_profile.donor_details
            )

        else:
            organization_form = NGOProfileUpdateForm(
                request.POST,
                instance=user_profile.ngo_details
            )

        if user_form.is_valid() and organization_form.is_valid():

            user_form.save()
            organization_form.save()

            messages.success(
                request,
                'Your profile has been updated successfully.'
            )

            return redirect('user_profile')

    else:

        user_form = UserProfileUpdateForm(
            instance=user_profile
        )

        if user_profile.role == 'DONOR':
            organization_form = DonorProfileUpdateForm(
                instance=user_profile.donor_details
            )

        else:
            organization_form = NGOProfileUpdateForm(
                instance=user_profile.ngo_details
            )

    return render(
        request,
        'core/edit_profile.html',
        {
            'user_form': user_form,
            'organization_form': organization_form
        }
    )

@role_required('NGO')
@require_POST
def update_pickup_status(request, pickup_id):

    ngo = request.user.profile.ngo_details

    pickup = get_object_or_404(
        Pickup,
        id=pickup_id,
        ngo=ngo
    )

    new_status = request.POST.get('status')

    allowed_transitions = {
        'SCHEDULED': ['CONFIRMED', 'CANCELLED'],
        'CONFIRMED': ['COMPLETED', 'CANCELLED'],
        'COMPLETED': [],
        'CANCELLED': []
    }

    if new_status not in allowed_transitions.get(pickup.status, []):
        messages.error(
            request,
            'Invalid pickup status change.'
        )
        return redirect('ngo_dashboard')

    with transaction.atomic():

        pickup.status = new_status

        if new_status == 'COMPLETED':
            pickup.picked_up_at = timezone.now()

            pickup.donation.status = 'COMPLETED'
            pickup.donation.save(update_fields=['status'])

        elif new_status == 'CANCELLED':
            pickup.donation.status = 'CANCELLED'
            pickup.donation.save(update_fields=['status'])

        pickup.save()

        if new_status == 'CONFIRMED':
            Notification.objects.create(
                recipient=pickup.donation.donor.user_profile,
                title='Your food pickup is confirmed',
                message=(
                    f'The NGO {ngo.organization_name} '
                    f'has confirmed the pickup for '
                    f'"{pickup.donation.food_name}".'
                ),
                notification_type='PICKUP_CONFIRMED'
            )

        elif new_status == 'CANCELLED':
            Notification.objects.create(
                recipient=pickup.donation.donor.user_profile,
                title='Your food pickup has been cancelled',
                message=(
                    f'The pickup for "{pickup.donation.food_name}" '
                    f'has been cancelled by '
                    f'{ngo.organization_name}.'
                ),
                notification_type='PICKUP_CANCELLED'
            )

        elif new_status == 'COMPLETED':
            Notification.objects.create(
                recipient=pickup.donation.donor.user_profile,
                title='Your food pickup is completed',
                message=(
                    f'The pickup for "{pickup.donation.food_name}" '
                    f'has been successfully completed by '
                    f'{ngo.organization_name}.'
                ),
                notification_type='PICKUP_COMPLETED'
            )

    messages.success(
        request,
        'Pickup status updated successfully!'
    )

    return redirect('ngo_dashboard')