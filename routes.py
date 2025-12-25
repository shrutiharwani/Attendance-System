from flask import render_template, redirect, url_for, request, flash, Blueprint
from models import db, User, Attendance
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.exc import IntegrityError


routes = Blueprint('routes', __name__)

@routes.route('/')
def index():
    return render_template('index.html')

@routes.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username'].strip().lower()  # Trim spaces & convert to lowercase
        password = generate_password_hash(request.form['password'])

        # Check if username already exists (case-insensitive)
        existing_user = User.query.filter(db.func.lower(User.username) == username).first()
        if existing_user:
            flash('Username already exists! Please choose a different one.', 'danger')
            return redirect(url_for('routes.register'))

        # Create and save new user
        new_user = User(username=username, password=password)
        db.session.add(new_user)

        try:
            db.session.commit()
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('routes.login'))
        except IntegrityError:
            db.session.rollback()
            flash('An error occurred. Please try again.', 'danger')
            return redirect(url_for('routes.register'))

    return render_template('register.html')


@routes.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('routes.attendance'))

        flash('Invalid credentials!', 'danger')

    return render_template('login.html')

@routes.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully!', 'info')
    return redirect(url_for('routes.login'))

@routes.route('/attendance')
@login_required
def attendance():
    user_attendance = Attendance.query.filter_by(user_id=current_user.id).all()
    return render_template('attendance.html', attendance_records=user_attendance)

@routes.route('/mark_attendance', methods=['POST'])
@login_required
def mark_attendance():
    new_attendance = Attendance(user_id=current_user.id)
    db.session.add(new_attendance)
    db.session.commit()
    flash('Attendance marked successfully!', 'success')
    return redirect(url_for('routes.attendance'))
