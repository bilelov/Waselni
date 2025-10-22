from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///waselni.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    phone = db.Column(db.String(20))
    is_traveler = db.Column(db.Boolean, default=False)
    trips = db.relationship('Trip', backref='traveler', lazy=True)
    requests = db.relationship('DeliveryRequest', backref='sender', lazy=True)

class Trip(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    traveler_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    from_city = db.Column(db.String(100), nullable=False)
    to_city = db.Column(db.String(100), nullable=False)
    travel_date = db.Column(db.Date, nullable=False)
    max_weight = db.Column(db.Float, nullable=False)  # in kg
    price_per_kg = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='available')  # available, booked, completed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class DeliveryRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    trip_id = db.Column(db.Integer, db.ForeignKey('trip.id'), nullable=True)
    from_city = db.Column(db.String(100), nullable=False)
    to_city = db.Column(db.String(100), nullable=False)
    item_description = db.Column(db.Text, nullable=False)
    weight = db.Column(db.Float, nullable=False)  # in kg
    max_price = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, matched, delivered
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        phone = request.form.get('phone')
        is_traveler = request.form.get('is_traveler') == 'on'

        if User.query.filter_by(username=username).first():
            flash('Username already exists')
            return redirect(url_for('register'))

        if User.query.filter_by(email=email).first():
            flash('Email already exists')
            return redirect(url_for('register'))

        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            phone=phone,
            is_traveler=is_traveler
        )
        db.session.add(user)
        db.session.commit()

        flash('Registration successful! Please login.')
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password')

    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    if current_user.is_traveler:
        trips = Trip.query.filter_by(traveler_id=current_user.id).order_by(Trip.created_at.desc()).all()
        return render_template('traveler_dashboard.html', trips=trips)
    else:
        requests = DeliveryRequest.query.filter_by(sender_id=current_user.id).order_by(DeliveryRequest.created_at.desc()).all()
        return render_template('sender_dashboard.html', requests=requests)

@app.route('/post-trip', methods=['GET', 'POST'])
@login_required
def post_trip():
    if not current_user.is_traveler:
        flash('Only travelers can post trips')
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        trip = Trip(
            traveler_id=current_user.id,
            from_city=request.form.get('from_city'),
            to_city=request.form.get('to_city'),
            travel_date=datetime.strptime(request.form.get('travel_date'), '%Y-%m-%d').date(),
            max_weight=float(request.form.get('max_weight')),
            price_per_kg=float(request.form.get('price_per_kg'))
        )
        db.session.add(trip)
        db.session.commit()

        flash('Trip posted successfully!')
        return redirect(url_for('dashboard'))

    return render_template('post_trip.html')

@app.route('/request-delivery', methods=['GET', 'POST'])
@login_required
def request_delivery():
    if current_user.is_traveler:
        flash('Travelers cannot request deliveries')
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        delivery_request = DeliveryRequest(
            sender_id=current_user.id,
            from_city=request.form.get('from_city'),
            to_city=request.form.get('to_city'),
            item_description=request.form.get('item_description'),
            weight=float(request.form.get('weight')),
            max_price=float(request.form.get('max_price'))
        )
        db.session.add(delivery_request)
        db.session.commit()

        flash('Delivery request posted successfully!')
        return redirect(url_for('dashboard'))

    return render_template('request_delivery.html')

@app.route('/browse-trips')
@login_required
def browse_trips():
    trips = Trip.query.filter_by(status='available').order_by(Trip.travel_date).all()
    return render_template('browse_trips.html', trips=trips)

@app.route('/browse-requests')
@login_required
def browse_requests():
    requests = DeliveryRequest.query.filter_by(status='pending').order_by(DeliveryRequest.created_at.desc()).all()
    return render_template('browse_requests.html', requests=requests)

@app.route('/match-request/<int:trip_id>/<int:request_id>')
@login_required
def match_request(trip_id, request_id):
    trip = Trip.query.get_or_404(trip_id)
    delivery_request = DeliveryRequest.query.get_or_404(request_id)

    if trip.traveler_id != current_user.id:
        flash('You can only match requests to your own trips')
        return redirect(url_for('browse_requests'))

    delivery_request.trip_id = trip_id
    delivery_request.status = 'matched'
    trip.status = 'booked'
    db.session.commit()

    flash('Delivery request matched to your trip!')
    return redirect(url_for('dashboard'))

@app.route('/book-trip/<int:trip_id>/<int:request_id>')
@login_required
def book_trip(trip_id, request_id):
    trip = Trip.query.get_or_404(trip_id)
    delivery_request = DeliveryRequest.query.get_or_404(request_id)

    if delivery_request.sender_id != current_user.id:
        flash('You can only book trips for your own requests')
        return redirect(url_for('browse_trips'))

    delivery_request.trip_id = trip_id
    delivery_request.status = 'matched'
    trip.status = 'booked'
    db.session.commit()

    flash('Trip booked successfully!')
    return redirect(url_for('dashboard'))

def init_db():
    with app.app_context():
        db.create_all()
        print("Database initialized!")

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
