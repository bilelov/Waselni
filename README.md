# Waselni - Traveler Delivery App

A simple web application that connects travelers with people who need items delivered. Like Uber, but for plane travelers delivering items.

## Features

### For Travelers
- Post travel plans (from/to cities, dates, capacity)
- Browse delivery requests from senders
- Match requests to your trips
- Earn money for delivering items

### For Senders
- Request deliveries for items
- Browse available travelers and trips
- Book trips for your delivery needs
- Track your delivery status

## Technology Stack

- **Backend**: Python Flask
- **Database**: SQLite
- **Authentication**: Flask-Login
- **Frontend**: HTML, CSS (simple and clean)

## Setup Instructions

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd Waselni
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python app.py
```

4. Open your browser and go to:
```
http://localhost:5000
```

## Usage

### First Time Setup

1. **Register an account**:
   - Go to the registration page
   - Choose whether you're a traveler or sender
   - Fill in your details

2. **As a Traveler**:
   - Login to your dashboard
   - Click "Post New Trip"
   - Enter your travel details (cities, date, capacity, price)
   - Browse delivery requests and match them to your trips

3. **As a Sender**:
   - Login to your dashboard
   - Click "Request New Delivery"
   - Describe your item and delivery details
   - Browse available trips and book one for your request

## Database Schema

### User
- username, email, password (hashed)
- phone number
- is_traveler flag

### Trip
- traveler (user)
- from_city, to_city
- travel_date
- max_weight (kg)
- price_per_kg
- status (available, booked, completed)

### DeliveryRequest
- sender (user)
- trip (optional, when matched)
- from_city, to_city
- item_description
- weight (kg)
- max_price
- status (pending, matched, delivered)

## Project Structure

```
Waselni/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── waselni.db            # SQLite database (created on first run)
├── templates/            # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── traveler_dashboard.html
│   ├── sender_dashboard.html
│   ├── post_trip.html
│   ├── request_delivery.html
│   ├── browse_trips.html
│   └── browse_requests.html
└── static/              # CSS and static files
    └── style.css
```

## Security Notes

**Important**: This is a simple demo application. For production use:
- Change the SECRET_KEY in app.py
- Use a production database (PostgreSQL, MySQL)
- Add HTTPS
- Implement proper payment processing
- Add email verification
- Add more validation and security measures

## Future Enhancements

Potential features to add:
- Payment integration (Stripe, PayPal)
- Messaging between users
- Rating and review system
- Email notifications
- Photo upload for items
- Admin dashboard
- Search and filter functionality
- Mobile app

## License

MIT License - feel free to use and modify

## Support

For issues or questions, please open an issue on GitHub.
