
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, current_user
from werkzeug.security import check_password_hash

from app import db
from models.user import User
from models.customer import Customer

auth_bp = Blueprint("auth", __name__)


# Customer registration
@auth_bp.route("/register", methods=["GET", "POST"])
def register():

    if current_user.is_authenticated:
        return redirect(url_for("customer.dashboard"))

    if request.method == "POST":

        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        driving_license = request.form.get("driving_license", "").strip()
        address = request.form.get("address", "").strip()

        # Validate required fields
        if not all([
            full_name,
            email,
            password,
            confirm_password,
            driving_license
        ]):
            flash("Please complete all required fields.", "danger")
            return redirect(url_for("auth.register"))

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return redirect(url_for("auth.register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "danger")
            return redirect(url_for("auth.register"))

        # Check existing email
        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            flash("An account with this email already exists.", "danger")
            return redirect(url_for("auth.register"))

        # Check existing driving licence
        existing_license = Customer.query.filter_by(
            driving_license=driving_license
        ).first()

        if existing_license:
            flash("This driving licence is already registered.", "danger")
            return redirect(url_for("auth.register"))

        try:
            # Create user account
            user = User(
                full_name=full_name,
                email=email,
                phone=phone,
                role="customer",
                account_status="active"
            )

            user.set_password(password)

            db.session.add(user)
            db.session.flush()

            # Create customer profile
            customer = Customer(
                user_id=user.user_id,
                driving_license=driving_license,
                address=address
            )

            db.session.add(customer)
            db.session.commit()

            flash("Registration successful. Please log in.", "success")

            return redirect(url_for("auth.login"))

        except Exception:
            db.session.rollback()
            flash("Registration failed. Please try again.", "danger")

    return render_template("register.html")


# User login
@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    if current_user.is_authenticated:
        return redirect(url_for("customer.dashboard"))

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or not password:
            flash("Please enter your email and password.", "danger")
            return redirect(url_for("auth.login"))

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):

            if user.account_status != "active":
                flash("Your account is inactive. Contact the administrator.", "danger")
                return redirect(url_for("auth.login"))

            login_user(user)

            flash("Login successful.", "success")

            if user.role == "admin":
                return redirect(url_for("admin.dashboard"))

            elif user.role == "staff":
                return redirect(url_for("admin.dashboard"))

            return redirect(url_for("customer.dashboard"))

        flash("Invalid email or password.", "danger")

    return render_template("login.html")


# User logout
@auth_bp.route("/logout")
def logout():

    if current_user.is_authenticated:
        logout_user()
        flash("You have been logged out successfully.", "success")

    return redirect(url_for("auth.login"))
