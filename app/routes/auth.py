"""Auth Routes"""
from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from app.models.user import User
from app.extensions import limiter

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


@auth_bp.route('/login', methods=['GET', 'POST'])
@limiter.limit("10 per minute")
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    if request.method == 'POST':
        data = request.get_json() or request.form
        email = data.get('email', '').strip()
        password = data.get('password', '')
        user = User.get_by_email(email)
        if user and user.check_password(password) and user.is_active:
            login_user(user, remember=True)
            user.update_last_login()
            if request.is_json:
                return jsonify({'success': True, 'redirect': url_for('main.dashboard')})
            return redirect(url_for('main.dashboard'))
        if request.is_json:
            return jsonify({'success': False, 'error': 'Invalid email or password'}), 401
        flash('Invalid email or password', 'danger')
    return render_template('auth/login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
@limiter.limit("5 per minute")
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    if request.method == 'POST':
        data = request.get_json() or request.form
        email = data.get('email', '').strip()
        username = data.get('username', '').strip()
        password = data.get('password', '')
        first_name = data.get('first_name', '').strip()
        last_name = data.get('last_name', '').strip()
        school = data.get('school', '').strip()
        grade_level = data.get('grade_level', '').strip()

        if len(password) < 8:
            if request.is_json:
                return jsonify({'success': False, 'error': 'Password must be at least 8 characters'}), 400
            flash('Password must be at least 8 characters', 'danger')
            return render_template('auth/register.html')

        user = User.create_user(email, username, password, first_name, last_name, school, grade_level)
        if not user:
            if request.is_json:
                return jsonify({'success': False, 'error': 'Email or username already exists'}), 400
            flash('Email or username already registered', 'danger')
            return render_template('auth/register.html')

        login_user(user)
        if request.is_json:
            return jsonify({'success': True, 'redirect': url_for('main.dashboard')})
        flash('Welcome to LabVirtuoso! Start exploring experiments.', 'success')
        return redirect(url_for('main.dashboard'))
    return render_template('auth/register.html')


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('main.index'))


@auth_bp.route('/profile')
@login_required
def profile():
    return render_template('auth/profile.html', user=current_user)
