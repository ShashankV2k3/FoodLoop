from django.db import models
from django.core.validators import RegexValidator
from django.contrib.auth.models import User


class UserProfile(models.Model):

    ROLE_CHOICES = [
        ('DONOR', 'Donor'),
        ('NGO', 'NGO'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES
    )

    phone = models.CharField(
        max_length=15,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.user.username} - {self.role}"


class DonorProfile(models.Model):

    user_profile = models.OneToOneField(
        UserProfile,
        on_delete=models.CASCADE,
        related_name='donor_details'
    )

    organization_name = models.CharField(max_length=150)

    address = models.TextField()

    location = models.ForeignKey(
        'Location',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='donors'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.organization_name

class NGOProfile(models.Model):

    user_profile = models.OneToOneField(
        UserProfile,
        on_delete=models.CASCADE,
        related_name='ngo_details'
    )

    organization_name = models.CharField(max_length=150)

    registration_number = models.CharField(
        max_length=100,
        blank=True
    )

    address = models.TextField()

    location = models.ForeignKey(
        'Location',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='ngos'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.organization_name

class FoodDonation(models.Model):

    FOOD_CATEGORIES = [
        ('COOKED', 'Cooked Food'),
        ('RAW', 'Raw Food'),
        ('PACKAGED', 'Packaged Food'),
        ('FRUITS', 'Fruits'),
        ('VEGETABLES', 'Vegetables'),
        ('BAKERY', 'Bakery Items'),
    ]

    DONATION_STATUS = [
        ('AVAILABLE', 'Available'),
        ('RESERVED', 'Reserved'),
        ('PICKED_UP', 'Picked Up'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]

    donor = models.ForeignKey(
        DonorProfile,
        on_delete=models.CASCADE,
        related_name='donations'
    )

    food_name = models.CharField(max_length=150)

    category = models.CharField(
        max_length=20,
        choices=FOOD_CATEGORIES
    )

    description = models.TextField(blank=True)

    quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    unit = models.CharField(max_length=20)

    prepared_at = models.DateTimeField()

    expiry_at = models.DateTimeField()

    pickup_address = models.TextField()

    pickup_location = models.ForeignKey(
        'Location',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='donations'
    )

    status = models.CharField(
        max_length=20,
        choices=DONATION_STATUS,
        default='AVAILABLE'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.food_name

    def clean(self):
        from django.core.exceptions import ValidationError

        super().clean()

        errors = {}

        if self.quantity is not None and self.quantity <= 0:
            errors['quantity'] = 'Quantity must be greater than zero.'

        if self.prepared_at and self.expiry_at:
            if self.expiry_at <= self.prepared_at:
                errors['expiry_at'] = (
                    'Expiry date must be after the preparation date.'
                )

        if errors:
            raise ValidationError(errors)    

    class Meta:
        constraints = [
            models.CheckConstraint(
            condition=models.Q(quantity__gt=0),
            name='positive_donation_quantity'
        ),
            models.CheckConstraint(
            condition=models.Q(expiry_at__gt=models.F('prepared_at')),
            name='valid_donation_expiry_date'
        )
    ]

class Pickup(models.Model):

    PICKUP_STATUS = [
        ('SCHEDULED', 'Scheduled'),
        ('CONFIRMED', 'Confirmed'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]

    donation = models.OneToOneField(
        FoodDonation,
        on_delete=models.CASCADE,
        related_name='pickup'
    )

    ngo = models.ForeignKey(
        NGOProfile,
        on_delete=models.PROTECT,
        related_name='pickups'
    )

    scheduled_at = models.DateTimeField()

    picked_up_at = models.DateTimeField(
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=20,
        choices=PICKUP_STATUS,
        default='SCHEDULED'
    )

    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"Pickup for {self.donation.food_name}"

class DonationMatch(models.Model):

    MATCH_STATUS = [
        ('PENDING', 'Pending'),
        ('ACCEPTED', 'Accepted'),
        ('REJECTED', 'Rejected'),
        ('EXPIRED', 'Expired'),
    ]

    donation = models.ForeignKey(
        FoodDonation,
        on_delete=models.CASCADE,
        related_name='matches'
    )

    ngo = models.ForeignKey(
        NGOProfile,
        on_delete=models.CASCADE,
        related_name='donation_matches'
    )

    match_score = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0
    )

    distance_km = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True
    )

    match_reason = models.TextField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=MATCH_STATUS,
        default='PENDING'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.donation.food_name} - {self.ngo.organization_name}"

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['donation', 'ngo'],
                name='unique_donation_ngo_match'
            ),
            models.CheckConstraint(
                condition=models.Q(match_score__gte=0) &
                        models.Q(match_score__lte=100),
                name='valid_donation_match_score'
            ),
            models.CheckConstraint(
                condition=models.Q(distance_km__isnull=True) |
                        models.Q(distance_km__gte=0),
                name='valid_donation_match_distance'
            )
        ]

class Location(models.Model):

    state = models.CharField(max_length=100)

    city = models.CharField(max_length=100)

    locality = models.CharField(max_length=150, blank=True)

    pincode = models.CharField(
        max_length=6,
        validators=[
            RegexValidator(
                regex=r'^[1-9][0-9]{5}$',
                message='Enter a valid 6-digit Indian PIN code.'
            )
        ]
    )

    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True
    )

    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.locality}, {self.city}, {self.state}"

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(pincode__regex=r'^[1-9][0-9]{5}$'),
                name='valid_indian_pincode'
            )
        ]

class Notification(models.Model):

    NOTIFICATION_TYPES = [
        ('DONATION_RESERVED', 'Donation Reserved'),
        ('PICKUP_CONFIRMED', 'Pickup Confirmed'),
        ('PICKUP_CANCELLED', 'Pickup Cancelled'),
        ('PICKUP_COMPLETED', 'Pickup Completed'),
    ]

    recipient = models.ForeignKey(
        UserProfile,
        on_delete=models.CASCADE,
        related_name='notifications'
    )

    title = models.CharField(max_length=200)

    message = models.TextField()

    notification_type = models.CharField(
        max_length=30,
        choices=NOTIFICATION_TYPES
    )

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.recipient.user.username}"
