# routes/auth.py
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from flask_bcrypt import Bcrypt
from models.db import get_user_by_username, add_user

bcrypt = Bcrypt()
auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method=='POST':
        username = request.form['username']
        password = request.form['password']
        if get_user_by_username(username):
            flash("Tên người dùng đã tồn tại.")
            return redirect(url_for('auth.register'))
        pw_hash = bcrypt.generate_password_hash(password).decode('utf-8')
        user_id = add_user(username, pw_hash)
        session['user_id'] = user_id
        session['username'] = username
        return redirect(url_for('game.menu'))
    return render_template('register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method=='POST':
        username = request.form['username']
        password = request.form['password']
        user = get_user_by_username(username)
        if not user or not bcrypt.check_password_hash(user['password_hash'], password):
            flash("Sai tên đăng nhập hoặc mật khẩu.")
            return redirect(url_for('auth.login'))
        session['user_id'] = user['id']
        session['username'] = user['username']
        return redirect(url_for('game.menu'))
    return render_template('login.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('auth.login'))
