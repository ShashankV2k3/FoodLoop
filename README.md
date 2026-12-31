# FoodLoop – Food Rescue & Donation Management Platform

FoodLoop is a web-based food rescue and donation management platform developed using Django and PostgreSQL. It aims to reduce food waste by connecting food donors with nearby NGOs through location-based matching.

The platform allows donors to share surplus food information, while NGOs can discover available donations, reserve food, and manage pickup activities.

FoodLoop focuses on making food donation more organized, accessible, and efficient through technology.

## Key Features

### 1. User Authentication and Role Management
- Separate registration for Donors and NGOs.
- Secure login and logout.
- Role-based access control.
- User profile management.

### 2. Food Donation Management
- Donors can register surplus food donations.
- Specify food category, quantity, description, and expiry time.
- Edit and cancel donations.
- Track donation status.

### 3. Location-Based NGO Matching
- Uses latitude and longitude coordinates.
- Calculates geographical distance between donors and NGOs.
- Identifies nearby NGOs within a 50 km radius.
- Generates donation matches based on location.

### 4. NGO Donation Management
- NGOs can discover available food donations.
- Search and filter donations.
- View donation details.
- Reserve suitable donations.

### 5. Pickup Management
- Schedule food pickups.
- Track pickup status.
- Maintain NGO pickup history.

### 6. Notifications
- Notifications for important donation and pickup activities.
- Updates for relevant users.

### 7. Dashboards and History
- Separate dashboards for Donors and NGOs.
- Donation history for donors.
- Pickup history for NGOs.
- Dashboard statistics and activity information.

### 8. Security and Validation
- Password validation.
- Role-based permissions.
- Donation ownership checks.
- CSRF protection.
- Food quantity and expiry validation.

### 9. Interactive Map
- Location visualization using Leaflet and OpenStreetMap.

### 10. Automated Testing
- Django automated test suite.
- Registration and authentication tests.
- Role permission tests.
- Donation validation and reservation tests.

## Technologies Used

### Backend
- Python
- Django

### Frontend
- HTML5
- CSS3
- JavaScript

### Database
- PostgreSQL

### Location and Mapping
- Leaflet.js
- OpenStreetMap

### Development Tools
- Visual Studio Code
- Git
- GitHub
- PowerShell

### Python Libraries
- psycopg
- python-dotenv
- Django Authentication and Testing Framework

## Project Structure

```text
FoodLoop/
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── core/
│   ├── migrations/
│   ├── static/
│   │   └── core/
│   │       ├── css/
│   │       │   └── style.css
│   │       └── js/
│   │           └── foodloop_map.js
│   ├── templates/
│   │   └── core/
│   ├── admin.py
│   ├── apps.py
│   ├── decorators.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── utils.py
│   └── views.py
│
├── .env.example
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md
```

## Installation and Setup

Follow these steps to run FoodLoop locally.

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd FoodLoop
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a template.

Update the values with your own secret key and PostgreSQL database credentials.

### 5. Configure PostgreSQL

Create a PostgreSQL database and database user.

Update the database configuration in `.env`:

```env
DB_NAME=foodloop_db
DB_USER=your_database_user
DB_PASSWORD=your_database_password
DB_HOST=localhost
DB_PORT=5432
```

Use the port configured for your PostgreSQL installation.

### 6. Apply Database Migrations

```bash
python manage.py migrate
```

### 7. Create an Admin Account

```bash
python manage.py createsuperuser
```

### 8. Start the Development Server

```bash
python manage.py runserver
```

Open the application in your browser:

```text
http://127.0.0.1:8000/
```

## Running Tests

FoodLoop includes automated tests to verify important application functionality.

Run the test suite using:

```bash
python manage.py test core
```

Run Django's system checks using:

```bash
python manage.py check
```

### Test Coverage

- Donor and NGO registration.
- User authentication.
- Role-based access permissions.
- Food donation validation.
- Donation ownership and authorization.
- Donation reservation rules.
- Pickup scheduling and expiry validation.

**Current Test Results:** 19 automated tests passing.

## Future Enhancements

- Deploy the application to a production hosting platform.
- Integrate email and real-time notifications.
- Improve location-based donation matching.
- Add analytics and reporting features.
- Enhance mobile responsiveness and user experience.
- Introduce REST API support for mobile application integration.
- Strengthen production security and performance.

## Author

**Shashank V**

- GitHub: [ShashankV2k3](https://github.com/ShashankV2k3)

## License

This project is currently developed for learning and portfolio purposes.

## Screenshots

### Home Page
![FoodLoop Home Page](screenshots/homepage.png)

### Donor Dashboard
![Donor Dashboard](screenshots/donor-dashboard.png)

### NGO Dashboard
![NGO Dashboard](screenshots/ngo-dashboard.png)

### Create Donation
![Create Donation](screenshots/create-donation.png)

### FoodLoop Map
![FoodLoop Map](screenshots/foodloop-map.png)