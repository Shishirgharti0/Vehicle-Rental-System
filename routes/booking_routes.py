
from datetime import date
from decimal import Decimal, InvalidOperation

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from app import db
from models.customer import Customer
from models.vehicle import Vehicle
from models.booking import Booking

booking_bp = Blueprint("booking", __name__, url_prefix="/bookings")


def customer_required():
    return (
        current_user.is_authenticated
        and current_user.role == "customer"
    )


def admin_required():
    return (
        current_user.is_authenticated
        and current_user.role == "admin"
    )


# Check whether a vehicle is available for the requested dates
def check_vehicle_availability(vehicle_id, pickup_date, return_date):

    overlapping_booking = Booking.query.filter(
        Booking.vehicle_id == vehicle_id,
        Booking.booking_status.in_(["pending", "confirmed"]),
        Booking.pickup_date < return_date,
        Booking.return_date > pickup_date
    ).first()

    return overlapping_booking is None


# Create a vehicle booking
@booking_bp.route("/create/<int:vehicle_id>", methods=["GET", "POST"])
@login_required
def create_booking(vehicle_id):

    if not customer_required():
        return render_template("errors/403.html"), 403

    vehicle = Vehicle.query.get_or_404(vehicle_id)

    if request.method == "POST":

        try:
            pickup_date = date.fromisoformat(
                request.form.get("pickup_date", "")
            )

            return_date = date.fromisoformat(
                request.form.get("return_date", "")
            )

        except ValueError:
            flash("Please enter valid pickup and return dates.", "danger")
            return redirect(
                url_for("booking.create_booking", vehicle_id=vehicle_id)
            )

        pickup_location = request.form.get(
            "pickup_location", ""
        ).strip()

        if pickup_date < date.today():
            flash("Pickup date cannot be in the past.", "danger")
            return redirect(
                url_for("booking.create_booking", vehicle_id=vehicle_id)
            )

        if return_date <= pickup_date:
            flash("Return date must be after the pickup date.", "danger")
            return redirect(
                url_for("booking.create_booking", vehicle_id=vehicle_id)
            )

        if vehicle.availability_status != "available":
            flash("This vehicle is currently unavailable.", "danger")
            return redirect(
                url_for("customer.vehicle_details", vehicle_id=vehicle_id)
            )

        if not check_vehicle_availability(
            vehicle_id,
            pickup_date,
            return_date
        ):
            flash("This vehicle is already booked for those dates.", "danger")
            return redirect(
                url_for("booking.create_booking", vehicle_id=vehicle_id)
            )

        customer = Customer.query.filter_by(
            user_id=current_user.user_id
        ).first()

        if not customer:
            flash("Customer profile not found.", "danger")
            return redirect(url_for("customer.dashboard"))

        rental_days = (return_date - pickup_date).days

        total_amount = (
            Decimal(str(vehicle.daily_rate)) * rental_days
        )

        booking = Booking(
            customer_id=customer.customer_id,
            vehicle_id=vehicle.vehicle_id,
            pickup_date=pickup_date,
            return_date=return_date,
            pickup_location=pickup_location,
            total_amount=total_amount,
            booking_status="pending"
        )

        try:
            db.session.add(booking)
            db.session.commit()

            flash("Booking request submitted successfully.", "success")

            return redirect(url_for("booking.booking_details",
                                    booking_id=booking.booking_id))

        except Exception:
            db.session.rollback()
            flash("Unable to create booking. Please try again.", "danger")

    return render_template(
        "customer/create_booking.html",
        vehicle=vehicle,
        today=date.today().isoformat()
    )


# Display booking details
@booking_bp.route("/details/<int:booking_id>")
@login_required
def booking_details(booking_id):

    booking = Booking.query.get_or_404(booking_id)

    if current_user.role == "customer":
        customer = Customer.query.filter_by(
            user_id=current_user.user_id
        ).first()

        if not customer or booking.customer_id != customer.customer_id:
            return render_template("errors/403.html"), 403

    elif current_user.role not in ["admin", "staff"]:
        return render_template("errors/403.html"), 403

    return render_template(
        "customer/booking_details.html",
        booking=booking
    )


# Display all bookings for a customer
@booking_bp.route("/my-bookings")
@login_required
def my_bookings():

    if not customer_required():
        return render_template("errors/403.html"), 403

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


# Cancel a customer booking
@booking_bp.route("/cancel/<int:booking_id>", methods=["POST"])
@login_required
def cancel_booking(booking_id):

    booking = Booking.query.get_or_404(booking_id)

    if current_user.role == "customer":

        customer = Customer.query.filter_by(
            user_id=current_user.user_id
        ).first()

        if not customer or booking.customer_id != customer.customer_id:
            return render_template("errors/403.html"), 403

    elif current_user.role not in ["admin", "staff"]:
        return render_template("errors/403.html"), 403

    if booking.booking_status not in ["pending", "confirmed"]:
        flash("This booking cannot be cancelled.", "danger")
        return redirect(
            url_for("booking.booking_details",
                    booking_id=booking.booking_id)
        )

    try:
        booking.booking_status = "cancelled"
        db.session.commit()

        flash("Booking cancelled successfully.", "success")

    except Exception:
        db.session.rollback()
        flash("Unable to cancel booking.", "danger")

    if current_user.role == "customer":
        return redirect(url_for("customer.my_bookings"))

    return redirect(url_for("booking.booking_details",
                            booking_id=booking.booking_id))


# Administrator booking management
@booking_bp.route("/manage")
@login_required
def manage_bookings():

    if not admin_required():
        return render_template("errors/403.html"), 403

    bookings = Booking.query.order_by(
        Booking.created_at.desc()
    ).all()

    return render_template(
        "admin/manage_bookings.html",
        bookings=bookings
    )


# Administrator confirms or rejects a booking
@booking_bp.route("/update-status/<int:booking_id>", methods=["POST"])
@login_required
def update_booking_status(booking_id):

    if not admin_required():
        return render_template("errors/403.html"), 403

    booking = Booking.query.get_or_404(booking_id)

    new_status = request.form.get("booking_status")

    allowed_statuses = [
        "pending",
        "confirmed",
        "cancelled",
        "completed"
    ]

    if new_status not in allowed_statuses:
        flash("Invalid booking status.", "danger")
        return redirect(url_for("booking.manage_bookings"))

    if booking.booking_status in ["cancelled", "completed"]:
        flash("This booking can no longer be changed.", "danger")
        return redirect(url_for("booking.manage_bookings"))

    if new_status == "confirmed":
        if not check_vehicle_availability(
            booking.vehicle_id,
            booking.pickup_date,
            booking.return_date
        ):
            flash("The vehicle is already reserved for these dates.", "danger")
            return redirect(url_for("booking.manage_bookings"))

    try:
        booking.booking_status = new_status
        db.session.commit()

        flash("Booking status updated successfully.", "success")

    except Exception:
        db.session.rollback()
        flash("Unable to update booking status.", "danger")

    return redirect(url_for("booking.manage_bookings"))
