from math import radians, sin, cos, sqrt, atan2


def calculate_distance(lat1, lon1, lat2, lon2):

    if None in (lat1, lon1, lat2, lon2):
        return None

    lat1 = float(lat1)
    lon1 = float(lon1)
    lat2 = float(lat2)
    lon2 = float(lon2)

    if not (-90 <= lat1 <= 90 and -90 <= lat2 <= 90):
        raise ValueError("Invalid latitude")

    if not (-180 <= lon1 <= 180 and -180 <= lon2 <= 180):
        raise ValueError("Invalid longitude")

    earth_radius_km = 6371.0

    lat1, lon1, lat2, lon2 = map(
        radians,
        [lat1, lon1, lat2, lon2]
    )

    delta_lat = lat2 - lat1
    delta_lon = lon2 - lon1

    a = (
        sin(delta_lat / 2) ** 2
        + cos(lat1) * cos(lat2) * sin(delta_lon / 2) ** 2
    )

    c = 2 * atan2(sqrt(a), sqrt(1 - a))

    return earth_radius_km * c

def find_nearby_ngos(donation, max_distance_km=50):

    from core.models import NGOProfile

    if max_distance_km < 0:
        raise ValueError("Maximum distance cannot be negative")

    if not donation.pickup_location:
        return []

    pickup_location = donation.pickup_location

    if (
        pickup_location.latitude is None
        or pickup_location.longitude is None
    ):
        return []

    nearby_ngos = []

    ngos = NGOProfile.objects.filter(
        location__latitude__isnull=False,
        location__longitude__isnull=False
    ).select_related('location')

    for ngo in ngos:

        distance = calculate_distance(
            pickup_location.latitude,
            pickup_location.longitude,
            ngo.location.latitude,
            ngo.location.longitude
        )

        if distance <= max_distance_km:
            nearby_ngos.append({
                'ngo': ngo,
                'distance': round(distance, 2)
            })

    nearby_ngos.sort(
        key=lambda item: item['distance']
    )

    return nearby_ngos

def generate_location_matches(donation, max_distance_km=50):

    from core.models import DonationMatch
    from django.utils import timezone

    # Only process available and unexpired donations
    if (
        donation.status != 'AVAILABLE'
        or donation.expiry_at <= timezone.now()
    ):
        return []

    # Find nearby NGOs
    nearby_ngos = find_nearby_ngos(
        donation,
        max_distance_km
    )

    created_matches = []

    for item in nearby_ngos:

        ngo = item['ngo']
        distance = item['distance']

        # Calculate match score based on distance
        if distance <= 5:
            score = 100
        elif distance <= 10:
            score = 90
        elif distance <= 20:
            score = 80
        elif distance <= 30:
            score = 70
        elif distance <= 40:
            score = 60
        else:
            score = 50

        # Explain why this NGO was matched
        reason = (
            f"NGO is located {distance} km away "
            f"from the donation pickup location."
        )

        # Create match without duplicating existing records
        match, created = DonationMatch.objects.get_or_create(
            donation=donation,
            ngo=ngo,
            defaults={
                'match_score': score,
                'distance_km': distance,
                'match_reason': reason,
                'status': 'PENDING'
            }
        )

        if created:
            created_matches.append(match)

    return created_matches