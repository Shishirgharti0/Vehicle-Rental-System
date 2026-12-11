
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from app import db
from models.user import User
from models.customer import Customer
from models.staff import Staff
from models.vehicle import Vehicle
from models.booking import Booking
from models.rental import Rental
from models.payment import Payment

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


# Check administrator access
def admin_required():
    return (
        current_user.is_authenticated
        and current_user.role == "admin"
    )


# Administrator dashboard
@admin_bp.route("/dashboard")
@login_required
def dashboard():

    if not admin_required():
        return render_template("errors/403.html"), 403

    total_customers = Customer.query.count()
    total_staff = Staff.query.count()
    total_vehicles = Vehicle.query.count()
    total_bookings = Booking.query.count()

    available_vehicles = Vehicle.query.filter_by(
        availability_status="available"
    ).count()

    active_rentals = Rental.query.filter_by(
        rental_status="active"
    ).count()

    completed_payments = Payment.query.filter_by(
        payment_status="completed"
    ).all()

    total_revenue = sum(
        float(payment.amount)
        for payment in completed_payments
    )

    recent_bookings = Booking.query.order_by(
        Booking.created_at.desc()
    ).limit(5).all()

    return render_template(
        "admin/dashboard.html",
        total_customers=total_customers,
        total_staff=total_staff,
        total_vehicles=total_vehicles,
        total_bookings=total_bookings,
        available_vehicles=available_vehicles,
        active_rentals=active_rentals,
        total_revenue=total_revenue,
        recent_bookings=recent_bookings
    )


# Manage customers
@admin_bp.route("/customers")
@login_required
def manage_customers():

    if not admin_required():
        return render_template("errors/403.html"), 403

    customers = Customer.query.all()

    return render_template(
        "admin/manage_customers.html",
        customers=customers
    )


# Manage staff
@admin_bp.route("/staff")
@login_required
def manage_staff():

    if not admin_required():
        return render_template("errors/403.html"), 403

    staff_members = Staff.query.all()

    return render_template(
        "admin/manage_staff.html",
        staff_members=staff_members
    )


# Add staff member
@admin_bp.route("/staff/add", methods=["GET", "POST"])
@login_required
def add_staff():

    if not admin_required():
        return render_template("errors/403.html"), 403

    if request.method == "POST":

        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        employee_id = request.form.get("employee_id", "").strip()
        department = request.form.get("department", "").strip()

        if not all([
            full_name,
            email,
            password,
            employee_id
        ]):
            flash("Please complete all required fields.", "danger")
            return redirect(url_for("admin.add_staff"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "danger")
            return redirect(url_for("admin.add_staff"))

        if User.query.filter_by(email=email).first():
            flash("Email address already exists.", "danger")
            return redirect(url_for("admin.add_staff"))

        if Staff.query.filter_by(employee_id=employee_id).first():
            flash("Employee ID already exists.", "danger")
            return redirect(url_for("admin.add_staff"))

        try:
            user = User(
                full_name=full_name,
                email=email,
                phone=phone,
                role="staff",
                account_status="active"
            )

            user.set_password(password)

            db.session.add(user)
            db.session.flush()

            staff = Staff(
                user_id=user.user_id,
                employee_id=employee_id,
                department=department
            )

            db.session.add(staff)
            db.session.commit()

            flash("Staff member added successfully.", "success")
            return redirect(url_for("admin.manage_staff"))

        except Exception:
            db.session.rollback()
            flash("Unable to add staff member.", "danger")

    return render_template("admin/add_staff.html")


# Activate or deactivate user account
@admin_bp.route("/users/<int:user_id>/status", methods=["POST"])
@login_required
def update_user_status(user_id):

    if not admin_required():
        return render_template("errors/403.html"), 403

    user = User.query.get_or_404(user_id)

    if user.user_id == current_user.user_id:
        flash("You cannot change your own account status.", "danger")
        return redirect(request.referrer or url_for("admin.dashboard"))

    if user.account_status == "active":
        user.account_status = "inactive"
    else:
        user.account_status = "active"

    try:
        db.session.commit()
        flash("Account status updated successfully.", "success")
    except Exception:
        db.session.rollback()
        flash("Unable to update account status.", "danger")

    return redirect(request.referrer or url_for("admin.dashboard"))
