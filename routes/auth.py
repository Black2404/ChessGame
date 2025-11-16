import os
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from flask_bcrypt import Bcrypt
from models.db import get_user_by_username, add_user

# GOOGLE OAUTH
from google_auth_oauthlib.flow import Flow
import google.oauth2.id_token
from pip._vendor import cachecontrol
import google.auth.transport.requests
import requests

auth_bp = Blueprint('auth', __name__)
bcrypt = Bcrypt()

GOOGLE_CLIENT_ID = "292841069530-tg2o850ltvo780n5p3ea040vehql5c7c.apps.googleusercontent.com"
  # <<== BẮT BUỘC THAY BẰNG GOOGLE CLIENT ID
os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"  # cho phép http

# ------------------- REGISTER -------------------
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

# ------------------- LOGIN -------------------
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

# ------------------- LOGOUT -------------------
@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('auth.login'))

# ------------------- GOOGLE LOGIN -------------------
@auth_bp.route("/auth/google")
def google_auth():
    flow = Flow.from_client_secrets_file(
        "client_secret.json",
        scopes=[
            "https://www.googleapis.com/auth/userinfo.profile",
            "https://www.googleapis.com/auth/userinfo.email",
            "openid"
        ],
        redirect_uri="https://extendable-dortha-gibingly.ngrok-free.dev/auth/google/callback"
    )
    auth_url, state = flow.authorization_url()
    session["state"] = state
    return redirect(auth_url)


@auth_bp.route("/auth/google/callback")
def google_callback():
    state = session["state"]
    flow = Flow.from_client_secrets_file(
        "client_secret.json",
        scopes=[
            "https://www.googleapis.com/auth/userinfo.profile",
            "https://www.googleapis.com/auth/userinfo.email",
            "openid"
        ],
        redirect_uri="https://extendable-dortha-gibingly.ngrok-free.dev/auth/google/callback"
    )

    flow.fetch_token(authorization_response=request.url)
    credentials = flow.credentials

    request_session = requests.session()
    cached_session = cachecontrol.CacheControl(request_session)
    token_request = google.auth.transport.requests.Request(session=cached_session)

    id_info = google.oauth2.id_token.verify_oauth2_token(
        credentials._id_token, token_request, GOOGLE_CLIENT_ID
    )

    google_email = id_info["email"]

    user = get_user_by_username(google_email)

    if not user:
        pw_hash = bcrypt.generate_password_hash("google_oauth").decode("utf-8")
        user_id = add_user(google_email, pw_hash)
    else:
        user_id = user["id"]

    session["user_id"] = user_id
    session["username"] = google_email

    return redirect(url_for("game.menu"))
