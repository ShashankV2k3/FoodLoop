
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from .models import UserProfile, DonorProfile, NGOProfile
from datetime import timedelta
from django.core.exceptions import ValidationError
from django.utils import timezone

from .models import FoodDonation, Pickup, DonationMatch, Notification


class RegistrationTests(TestCase):

    def setUp(self):
        self.password = 'T7!qR9#vL2@pX4'

    def test_donor_registration(self):

        response = self.client.post(
            reverse('donor_register'),
            {
                'username': 'test_donor_new',
                'email': 'donor_new@example.com',
                'password': self.password,
                'confirm_password': self.password,
                'phone': '9876543210',
                'organization_name': 'Test Donor Organization',
                'address': 'Mysore, Karnataka'
            }
        )

        self.assertRedirects(response, reverse('login'))

        user = User.objects.get(username='test_donor_new')

        self.assertEqual(user.profile.role, 'DONOR')
        self.assertTrue(
            DonorProfile.objects.filter(
                user_profile=user.profile
            ).exists()
        )

    def test_ngo_registration(self):

        response = self.client.post(
            reverse('ngo_register'),
            {
                'username': 'test_ngo_new',
                'email': 'ngo_new@example.com',
                'password': self.password,
                'confirm_password': self.password,
                'phone': '9876543211',
                'organization_name': 'Test NGO Organization',
                'registration_number': 'TESTNGO123',
                'address': 'Mysore, Karnataka'
            }
        )

        self.assertRedirects(response, reverse('login'))

        user = User.objects.get(username='test_ngo_new')

        self.assertEqual(user.profile.role, 'NGO')
        self.assertTrue(
            NGOProfile.objects.filter(
                user_profile=user.profile
            ).exists()
        )

    def test_donor_registration_password_mismatch(self):

        response = self.client.post(
            reverse('donor_register'),
            {
                'username': 'invalid_donor',
                'email': 'invalid@example.com',
                'password': self.password,
                'confirm_password': 'DifferentPassword123!',
                'phone': '9876543212',
                'organization_name': 'Invalid Organization',
                'address': 'Mysore, Karnataka'
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            User.objects.filter(username='invalid_donor').exists()
        )

    def test_donor_login(self):

        user = User.objects.create_user(
            username='login_test_donor',
            email='login@example.com',
            password=self.password
        )

        profile = UserProfile.objects.create(
            user=user,
            role='DONOR'
        )

        DonorProfile.objects.create(
            user_profile=profile,
            organization_name='Login Test Donor',
            address='Mysore, Karnataka'
        )

        response = self.client.post(
            reverse('login'),
            {
                'username': 'login_test_donor',
                'password': self.password
            }
        )

        self.assertRedirects(
            response,
            reverse('donor_dashboard')
        )


class RolePermissionTests(TestCase):

    def setUp(self):

        # Create donor test account
        donor_user = User.objects.create_user(
            username='permission_test_donor',
            password='TestPassword123!'
        )

        donor_profile = UserProfile.objects.create(
            user=donor_user,
            role='DONOR'
        )

        DonorProfile.objects.create(
            user_profile=donor_profile,
            organization_name='Permission Test Donor',
            address='Mysore, Karnataka'
        )

        self.donor_user = donor_user

        # Create NGO test account
        ngo_user = User.objects.create_user(
            username='permission_test_ngo',
            password='TestPassword123!'
        )

        ngo_profile = UserProfile.objects.create(
            user=ngo_user,
            role='NGO'
        )

        NGOProfile.objects.create(
            user_profile=ngo_profile,
            organization_name='Permission Test NGO',
            registration_number='PERMISSION123',
            address='Mysore, Karnataka'
        )

        self.ngo_user = ngo_user

    def test_donor_cannot_access_ngo_dashboard(self):

        self.client.force_login(self.donor_user)

        response = self.client.get(
            reverse('ngo_dashboard')
        )

        self.assertEqual(response.status_code, 403)

    def test_ngo_cannot_access_donor_dashboard(self):

        self.client.force_login(self.ngo_user)

        response = self.client.get(
            reverse('donor_dashboard')
        )

        self.assertEqual(response.status_code, 403)

    def test_unauthenticated_user_cannot_access_dashboards(self):

        donor_response = self.client.get(
            reverse('donor_dashboard')
        )

        ngo_response = self.client.get(
            reverse('ngo_dashboard')
        )

        self.assertEqual(donor_response.status_code, 302)
        self.assertEqual(ngo_response.status_code, 302)


class DonationModelTests(TestCase):

    def setUp(self):

        user = User.objects.create_user(
            username='donation_test_donor',
            password='TestPassword123!'
        )

        profile = UserProfile.objects.create(
            user=user,
            role='DONOR'
        )

        self.donor = DonorProfile.objects.create(
            user_profile=profile,
            organization_name='Donation Test Organization',
            address='Mysore, Karnataka'
        )

        self.prepared_at = timezone.now()

    def create_donation(self, **kwargs):

        data = {
            'donor': self.donor,
            'food_name': 'Vegetable Rice',
            'category': 'COOKED',
            'description': 'Freshly prepared food',
            'quantity': 10,
            'unit': 'Plates',
            'prepared_at': self.prepared_at,
            'expiry_at': self.prepared_at + timedelta(hours=5),
            'pickup_address': 'Mysore, Karnataka',
        }

        data.update(kwargs)

        return FoodDonation(**data)

    def test_valid_donation_creation(self):

        donation = self.create_donation()

        donation.full_clean()
        donation.save()

        self.assertEqual(donation.food_name, 'Vegetable Rice')
        self.assertEqual(donation.status, 'AVAILABLE')

    def test_zero_quantity_is_rejected(self):

        donation = self.create_donation(quantity=0)

        with self.assertRaises(ValidationError):
            donation.full_clean()

    def test_negative_quantity_is_rejected(self):

        donation = self.create_donation(quantity=-5)

        with self.assertRaises(ValidationError):
            donation.full_clean()

    def test_expiry_before_preparation_is_rejected(self):

        donation = self.create_donation(
            expiry_at=self.prepared_at - timedelta(hours=1)
        )

        with self.assertRaises(ValidationError):
            donation.full_clean()

class DonationOwnershipTests(TestCase):

    def setUp(self):

        # Create the original donor
        user1 = User.objects.create_user(
            username='owner_donor',
            password='TestPassword123!'
        )

        profile1 = UserProfile.objects.create(
            user=user1,
            role='DONOR'
        )

        self.owner = DonorProfile.objects.create(
            user_profile=profile1,
            organization_name='Original Donor',
            address='Mysore, Karnataka'
        )

        # Create another donor
        user2 = User.objects.create_user(
            username='other_donor',
            password='TestPassword123!'
        )

        profile2 = UserProfile.objects.create(
            user=user2,
            role='DONOR'
        )

        DonorProfile.objects.create(
            user_profile=profile2,
            organization_name='Other Donor',
            address='Bangalore, Karnataka'
        )

        self.other_user = user2

        # Create a donation belonging to the original donor
        prepared_at = timezone.now()

        self.donation = FoodDonation.objects.create(
            donor=self.owner,
            food_name='Ownership Test Rice',
            category='COOKED',
            description='Testing donation ownership',
            quantity=5,
            unit='Plates',
            prepared_at=prepared_at,
            expiry_at=prepared_at + timedelta(hours=5),
            pickup_address='Mysore, Karnataka'
        )

    def test_other_donor_cannot_edit_donation(self):

        self.client.login(
            username='other_donor',
            password='TestPassword123!'
        )

        response = self.client.get(
            reverse(
                'edit_donation',
                args=[self.donation.id]
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_other_donor_cannot_cancel_donation(self):

        self.client.login(
            username='other_donor',
            password='TestPassword123!'
        )

        response = self.client.get(
            reverse(
                'cancel_donation',
                args=[self.donation.id]
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_other_donor_cannot_view_donation_details(self):

        self.client.login(
            username='other_donor',
            password='TestPassword123!'
        )

        response = self.client.get(
            reverse(
                'donor_donation_detail',
                args=[self.donation.id]
            )
        )

        self.assertEqual(response.status_code, 404)

class DonationReservationTests(TestCase):

    def setUp(self):

        # Create NGO user
        user = User.objects.create_user(
            username='reservation_test_ngo',
            password='TestPassword123!'
        )

        profile = UserProfile.objects.create(
            user=user,
            role='NGO'
        )

        self.ngo = NGOProfile.objects.create(
            user_profile=profile,
            organization_name='Reservation Test NGO',
            registration_number='RESERVE123',
            address='Mysore, Karnataka'
        )

        # Create donor
        donor_user = User.objects.create_user(
            username='reservation_test_donor',
            password='TestPassword123!'
        )

        donor_profile = UserProfile.objects.create(
            user=donor_user,
            role='DONOR'
        )

        self.donor = DonorProfile.objects.create(
            user_profile=donor_profile,
            organization_name='Reservation Test Donor',
            address='Mysore, Karnataka'
        )

        # Create an unavailable donation
        prepared_at = timezone.now()

        self.donation = FoodDonation.objects.create(
            donor=self.donor,
            food_name='Unavailable Test Food',
            category='COOKED',
            description='Testing reservation restrictions',
            quantity=10,
            unit='Plates',
            prepared_at=prepared_at,
            expiry_at=prepared_at + timedelta(hours=5),
            pickup_address='Mysore, Karnataka',
            status='CANCELLED'
        )

    def test_ngo_cannot_reserve_cancelled_donation(self):

        self.client.login(
            username='reservation_test_ngo',
            password='TestPassword123!'
        )

        scheduled_at = timezone.localtime(
            timezone.now() + timedelta(hours=1)
        ).strftime('%Y-%m-%dT%H:%M')

        response = self.client.post(
            reverse(
                'reserve_donation',
                args=[self.donation.id]
            ),
            {
                'scheduled_at': scheduled_at,
                'notes': 'Test pickup'
            }
        )

        self.assertRedirects(
            response,
            reverse('ngo_dashboard')
        )

        self.donation.refresh_from_db()

        self.assertEqual(
            self.donation.status,
            'CANCELLED'
        )

        self.assertFalse(
            Pickup.objects.filter(
                donation=self.donation
            ).exists()
        )

    def test_ngo_cannot_reserve_expired_donation(self):

        # Change donation expiry to the past
        self.donation.expiry_at = timezone.now() - timedelta(hours=1)
        self.donation.status = 'AVAILABLE'
        self.donation.save(
            update_fields=['expiry_at', 'status']
        )

        self.client.login(
            username='reservation_test_ngo',
            password='TestPassword123!'
        )

        scheduled_at = timezone.localtime(
            timezone.now() + timedelta(hours=1)
        ).strftime('%Y-%m-%dT%H:%M')

        response = self.client.post(
            reverse(
                'reserve_donation',
                args=[self.donation.id]
            ),
            {
                'scheduled_at': scheduled_at,
                'notes': 'Testing expired donation'
            }
        )

        self.assertRedirects(
            response,
            reverse('ngo_dashboard')
        )

        self.assertFalse(
            Pickup.objects.filter(
                donation=self.donation
            ).exists()
        )

        self.assertEqual(
            DonationMatch.objects.filter(
                donation=self.donation,
                ngo=self.ngo
            ).count(),
            0
        )   
        
    def test_ngo_cannot_reserve_expired_donation(self):

        # Change donation expiry to the past
        self.donation.expiry_at = timezone.now() - timedelta(hours=1)
        self.donation.status = 'AVAILABLE'
        self.donation.save(
            update_fields=['expiry_at', 'status']
        )

        self.client.login(
            username='reservation_test_ngo',
            password='TestPassword123!'
        )

        scheduled_at = timezone.localtime(
            timezone.now() + timedelta(hours=1)
        ).strftime('%Y-%m-%dT%H:%M')

        response = self.client.post(
            reverse(
                'reserve_donation',
                args=[self.donation.id]
            ),
            {
                'scheduled_at': scheduled_at,
                'notes': 'Testing expired donation'
            }
        )

        self.assertRedirects(
            response,
            reverse('ngo_dashboard')
        )

        self.assertFalse(
            Pickup.objects.filter(
                donation=self.donation
            ).exists()
        )

        self.assertEqual(
            DonationMatch.objects.filter(
                donation=self.donation,
                ngo=self.ngo
            ).count(),
            0
        )

    def test_ngo_cannot_reserve_expired_donation(self):

        # Make the donation expired while keeping valid dates
        self.donation.prepared_at = timezone.now() - timedelta(hours=3)
        self.donation.expiry_at = timezone.now() - timedelta(hours=1)
        self.donation.status = 'AVAILABLE'

        self.donation.save(
            update_fields=[
                'prepared_at',
                'expiry_at',
                'status'
            ]
        )

        self.client.login(
            username='reservation_test_ngo',
            password='TestPassword123!'
        )

        scheduled_at = timezone.localtime(
            timezone.now() + timedelta(hours=1)
        ).strftime('%Y-%m-%dT%H:%M')

        response = self.client.post(
            reverse(
                'reserve_donation',
                args=[self.donation.id]
            ),
            {
                'scheduled_at': scheduled_at,
                'notes': 'Testing expired donation'
            }
        )

        self.assertRedirects(
            response,
            reverse('ngo_dashboard')
        )

        self.assertFalse(
            Pickup.objects.filter(
                donation=self.donation
            ).exists()
        )

        self.assertEqual(
            DonationMatch.objects.filter(
                donation=self.donation,
                ngo=self.ngo
            ).count(),
            0
        )

    def test_ngo_cannot_schedule_pickup_in_past(self):

        self.donation.status = 'AVAILABLE'
        self.donation.save(update_fields=['status'])

        self.client.login(
            username='reservation_test_ngo',
            password='TestPassword123!'
        )

        scheduled_at = timezone.localtime(
            timezone.now() - timedelta(hours=1)
        ).strftime('%Y-%m-%dT%H:%M')

        response = self.client.post(
            reverse(
                'reserve_donation',
                args=[self.donation.id]
            ),
            {
                'scheduled_at': scheduled_at,
                'notes': 'Past pickup test'
            }
        )

        self.assertRedirects(
            response,
            reverse(
                'ngo_donation_detail',
                args=[self.donation.id]
            )
        )

        self.donation.refresh_from_db()

        self.assertEqual(
            self.donation.status,
            'AVAILABLE'
        )

        self.assertFalse(
            Pickup.objects.filter(
                donation=self.donation
            ).exists()
        )

    def test_ngo_cannot_schedule_pickup_after_expiry(self):

        self.donation.status = 'AVAILABLE'
        self.donation.save(update_fields=['status'])

        self.client.login(
            username='reservation_test_ngo',
            password='TestPassword123!'
        )

        scheduled_at = timezone.localtime(
            timezone.now() + timedelta(hours=6)
        ).strftime('%Y-%m-%dT%H:%M')

        response = self.client.post(
            reverse(
                'reserve_donation',
                args=[self.donation.id]
            ),
            {
                'scheduled_at': scheduled_at,
                'notes': 'Pickup after expiry test'
            }
        )

        self.assertRedirects(
            response,
            reverse(
                'ngo_donation_detail',
                args=[self.donation.id]
            )
        )

        self.donation.refresh_from_db()

        self.assertEqual(
            self.donation.status,
            'AVAILABLE'
        )

        self.assertFalse(
            Pickup.objects.filter(
                donation=self.donation
            ).exists()
        )

    def test_ngo_can_successfully_reserve_available_donation(self):

        # Make sure donation is available
        self.donation.status = 'AVAILABLE'
        self.donation.save(update_fields=['status'])

        self.client.login(
            username='reservation_test_ngo',
            password='TestPassword123!'
        )

        scheduled_at = timezone.localtime(
            timezone.now() + timedelta(hours=1)
        ).strftime('%Y-%m-%dT%H:%M')

        response = self.client.post(
            reverse(
                'reserve_donation',
                args=[self.donation.id]
            ),
            {
                'scheduled_at': scheduled_at,
                'notes': 'Successful reservation test'
            }
        )

        self.assertRedirects(
            response,
            reverse('ngo_dashboard')
        )

        # Check donation status
        self.donation.refresh_from_db()

        self.assertEqual(
            self.donation.status,
            'RESERVED'
        )

        # Check pickup creation
        self.assertTrue(
            Pickup.objects.filter(
                donation=self.donation,
                ngo=self.ngo
            ).exists()
        )

        # Check accepted donation match
        self.assertTrue(
            DonationMatch.objects.filter(
                donation=self.donation,
                ngo=self.ngo,
                status='ACCEPTED'
            ).exists()
        )

        # Check donor notification
        self.assertTrue(
            Notification.objects.filter(
                recipient=self.donation.donor.user_profile,
                notification_type='DONATION_RESERVED'
            ).exists()
        )