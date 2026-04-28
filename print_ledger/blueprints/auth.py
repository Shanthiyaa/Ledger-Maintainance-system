from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from database import get_db
import hashlib, os

auth_bp = Blueprint('auth', __name__)

def hash_password(password, salt=None):
    if salt is None:
        salt = os.urandom(16).hex()
    hashed = hashlib.sha256((salt + password).encode()).hexdigest()
    return f"{salt}:{hashed}"

def verify_password(stored, provided):
    try:
        salt, hashed = stored.split(':')
        return hash_password(provided, salt) == stored
    except:
        return False

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('index'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        db = get_db()
        user = db.execute(
            'SELECT * FROM users WHERE username = ?', (username,)
        ).fetchone()
        if user and verify_password(user['password_hash'], password):
            session['user_id'] = user['user_id']
            session['username'] = user['username']
            return redirect(url_for('index'))
        flash('Invalid username or password.')
    return render_template('login.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('auth.login'))

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        confirm  = request.form.get('confirm', '')
        if not username or not password:
            flash('Username and password are required.')
        elif password != confirm:
            flash('Passwords do not match.')
        else:
            db = get_db()
            existing = db.execute('SELECT 1 FROM users WHERE username = ?', (username,)).fetchone()
            if existing:
                flash('Username already taken.')
            else:
                db.execute(
                    'INSERT INTO users (username, password_hash) VALUES (?, ?)',
                    (username, hash_password(password))
                )
                db.commit()
                flash('Account created! Please log in.')
                return redirect(url_for('auth.login'))
    return render_template('login.html', register_mode=True)
