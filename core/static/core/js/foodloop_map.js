// Find the map container
const mapContainer = document.getElementById('foodloop-map');

if (mapContainer) {

    // Initialize the map centered on Mysore
    const map = L.map('foodloop-map').setView(
        [12.2958, 76.6394],
        13
    );

    // Load OpenStreetMap tiles
    L.tileLayer(
        'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
        {
            attribution: '&copy; OpenStreetMap contributors',
            maxZoom: 19
        }
    ).addTo(map);


    // Read NGO location data
    const ngoLocationsElement = document.getElementById(
        'ngo-locations-data'
    );

    const ngoLocations = ngoLocationsElement
        ? JSON.parse(ngoLocationsElement.textContent)
        : [];


    // Display NGO markers
    ngoLocations.forEach(ngo => {

        const popupContent = document.createElement('div');

        const ngoName = document.createElement('strong');
        ngoName.textContent = ngo.name;

        const ngoLocation = document.createElement('div');
        ngoLocation.textContent = [
            ngo.locality,
            ngo.city
        ].filter(Boolean).join(', ');

        popupContent.appendChild(ngoName);
        popupContent.appendChild(ngoLocation);

        L.marker([
            ngo.latitude,
            ngo.longitude
        ])
        .addTo(map)
        .bindPopup(popupContent);

    });


    // Read food donation data
    const donationLocationsElement = document.getElementById(
        'donation-locations-data'
    );

    const donationLocations = donationLocationsElement
        ? JSON.parse(donationLocationsElement.textContent)
        : [];


    // Display food donation markers
    donationLocations.forEach(donation => {

        const popupContent = document.createElement('div');

        const foodName = document.createElement('strong');
        foodName.textContent = donation.food_name;

        const category = document.createElement('div');
        category.textContent = 'Category: ' + donation.category;

        const quantity = document.createElement('div');
        quantity.textContent =
            'Quantity: ' + donation.quantity + ' ' + donation.unit;

        popupContent.appendChild(foodName);
        popupContent.appendChild(category);
        popupContent.appendChild(quantity);

        L.marker([
            donation.latitude,
            donation.longitude
        ])
        .addTo(map)
        .bindPopup(popupContent);

    });


    console.log('NGO markers loaded:', ngoLocations.length);
    console.log('Donation markers loaded:', donationLocations.length);

} else {
    console.error('Map container is missing.');
}