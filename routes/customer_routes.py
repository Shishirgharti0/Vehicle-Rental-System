
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from app import db
from models.user import User
from models.customer import Customer
from models.vehicle import Vehicle
from models.booking import Booking

customer_bp = Blueprint("customer", __name__, url_prefix="/customer")


# Check customer access
def customer_required():
    return (
        current_user.is_authenticated
        and current_user.role == "customer"
    )


# Customer dashboard
@customer_bp.route("/dashboard")
@login_required
def dashboard():

    if not customer_required():
        return redirect(url_for("index"))

    customer = Customer.query.filter_by(
        user_id=current_user.user_id
    ).first()

    if not customer:
        flash("Customer profile not found.", "danger")
        return redirect(url_for("auth.logout"))

    total_bookings = Booking.query.filter_by(
        customer_id=customer.customer_id
    ).count()

    active_bookings = Booking.query.filter(
        Booking.customer_id == customer.customer_id,
        Booking.booking_status.in_(["pending", "confirmed"])
    ).count()

    available_vehicles = Vehicle.query.filter_by(
        availability_status="available"
    ).count()

    recent_bookings = Booking.query.filter_by(
        customer_id=customer.customer_id
    ).order_by(
        Booking.created_at.desc()
    ).limit(5).all()

    return render_template(
        "customer/dashboard.html",
        customer=customer,
        total_bookings=total_bookings,
        active_bookings=active_bookings,
        available_vehicles=available_vehicles,
        recent_bookings=recent_bookings
    )


# Customer profile
@customer_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():

    if not customer_required():
        return redirect(url_for("index"))

    customer = Customer.query.filter_by(
        user_id=current_user.user_id
    ).first()

    if not customer:
        flash("Customer profile not found.", "danger")
        return redirect(url_for("customer.dashboard"))

    if request.method == "POST":

        full_name = request.form.get("full_name", "").strip()
        phone = request.form.get("phone", "").strip()
        address = request.form.get("address", "").strip()

        if not full_name:
            flash("Full name is required.", "danger")
            return redirect(url_for("customer.profile"))

        current_user.full_name = full_name
        current_user.phone = phone
        customer.address = address

        try:
            db.session.commit()
            flash("Profile updated successfully.", "success")
        except Exception:
            db.session.rollback()
            flash("Unable to update profile.", "danger")

        return redirect(url_for("customer.profile"))

    return render_template(
        "customer/profile.html",
        customer=customer
    )


# Available vehicles
@customer_bp.route("/vehicles")
@login_required
def vehicles():

    if not customer_required():
        return redirect(url_for("index"))

    search = request.args.get("search", "").strip()
    vehicle_type = request.args.get("vehicle_type", "").strip()

    query = Vehicle.query.filter_by(
        availability_status="available"
    )

    if search:
        query = query.filter(
            db.or_(
                Vehicle.brand.ilike(f"%{search}%"),
                Vehicle.model.ilike(f"%{search}%"),
                Vehicle.registration_number.ilike(f"%{search}%")
            )
        )

    if vehicle_type:
        query = query.filter_by(
            vehicle_type=vehicle_type
        )

    vehicle_list = query.order_by(
        Vehicle.daily_rate.asc()
    ).all()

    return render_template(
        "customer/vehicles.html",
        vehicles=vehicle_list,
        search=search,
        vehicle_type=vehicle_type
    )


# Vehicle details
@customer_bp.route("/vehicles/<int:vehicle_id>")
@login_required
def vehicle_details(vehicle_id):

    if not customer_required():
        return redirect(url_for("index"))

    vehicle = Vehicle.query.get_or_404(vehicle_id)

    return render_template(
        "customer/vehicle_details.html",
        vehicle=vehicle
    )


# Customer booking history
@customer_bp.route("/my-bookings")
@login_required
def my_bookings():

    if not customer_required():
        return redirect(url_for("index"))

    customer = Customer.query.filter_by(
        user_id=current_user.user_id
    ).first()

    if not customer:
        flash("Customer profile not found.", "danger")
        return redirect(url_for("customer.dashboard"))

    bookings = Booking.query.filter_by(
        customer_id=customer.customer_id
    ).order_by(
        Booking.created_at.desc()
    ).all()

    return render_template(
        "customer/my_bookings.html",
        bookings=bookings
    )
