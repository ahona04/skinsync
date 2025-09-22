from flask import Flask, render_template, request, redirect, url_for, session, flash, send_from_directory
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
from ingredients import ingredients_bp

app = Flask(__name__)
app.register_blueprint(ingredients_bp)

app.secret_key = 'your_secret_key'  # Change this to a secure random key

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    conn = sqlite3.connect('skinsync.db')
    cursor = conn.cursor()
    cursor.execute('SELECT id, email FROM users WHERE id = ?', (user_id,))
    user_data = cursor.fetchone()
    conn.close()
    if user_data:
        return User(user_data[0], user_data[1])
    return None

class User(UserMixin):
    def __init__(self, id, email):
        self.id = id
        self.email = email
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # Process login form submission
        email = request.form.get('email')
        password = request.form.get('password')

        # Connect to database and check credentials
        conn = sqlite3.connect('skinsync.db')
        cursor = conn.cursor()
        cursor.execute('SELECT id, email, password_hash FROM users WHERE email = ?', (email,))
        user_data = cursor.fetchone()
        conn.close()

        # Check if user exists and password matches the hash for that email
        if user_data and check_password_hash(user_data[2], password):
            user = User(user_data[0], user_data[1])
            login_user(user)
            return redirect(url_for('skinsync'))
        else:
            flash('Invalid email or password', 'danger')
            return render_template('login.html', email=email)
    # Show login form for GET request
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        # Process signup form submission
        email = request.form.get('email')
        password = request.form.get('password')

        # Connect to database and check credentials
        conn = sqlite3.connect('skinsync.db')
        cursor = conn.cursor()
        
        # Check if email already exists
        cursor.execute('SELECT id FROM users WHERE email = ?', (email,))
        if cursor.fetchone():
            conn.close()
            flash('Email already exists. Please use a different email or login.', 'danger')
            return render_template('signup.html', email=email)
        
        # Insert new user
        cursor.execute('INSERT INTO users (email, password_hash) VALUES (?, ?)', (email, generate_password_hash(password)))
        conn.commit()
        conn.close()
        
        flash('Account created successfully! Please log in.', 'success')
        return redirect(url_for('login'))
    # Show signup form for GET request
    return render_template('signup.html')

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/skinsync')
def skinsync():
    return render_template('SkinSync.html')

@app.route('/ingredients-decoder')
def ingredients_decoder():
    return render_template('IngredientsDecoder.html')

@app.route('/routine-tracker')
def routine_tracker():
    return render_template('RoutineTracker.html')

@app.route('/expiry-tracker')
def expiry_tracker():
    return render_template('ExpiryDateTracker.html')

if __name__ == '__main__':
    app.run(debug=True, port=5000)
