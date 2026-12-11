
from datetime import datetime
from decimal import Decimal, InvalidOperation

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from app import db
from models.booking import Booking
from models.rental import Rental
from models.vehicle import Vehicle

rental_bp = Blueprint("rental", __name__, url_prefix="/rentals")


def staff_required():
    return (
        current_user.is_authenticated
        and current_user.role in ["admin", "staff"]
    )


# Display all rental records
@rental_bp.route("/manage")
@login_required
def manage_rentals():

    if not staff_required():
        return render_template("errors/403.html"), 403

    rentals = Rental.query.order_by(
        Rental.rental_id.desc()
    ).all()

    return render_template(
        "admin/manage_rentals.html",
        rentals=rentals
    )


# Start a vehicle rental
@rental_bp.route("/start/<int:booking_id>", methods=["GET", "POST"])
@login_required
def start_rental(booking_id):

    if not staff_required():
        return render_template("errors/403.html"), 403

    booking = Booking.query.get_or_404(booking_id)

    if booking.booking_status != "confirmed":
        flash("Only confirmed bookings can start a rental.", "danger")
        return redirect(url_for("booking.manage_bookings"))

    existing_rental = Rental.query.filter_by(
        booking_id=booking_id
    ).first()

    if existing_rental:
        flash("A rental record already exists.", "danger")
        return redirect(url_for("rental.manage_rentals"))

    vehicle = db.session.get(Vehicle, booking.vehicle_id)

    if not vehicle or vehicle.availability_status != "available":
        flash("This vehicle is not currently available.", "danger")
        return redirect(url_for("booking.manage_bookings"))

    if request.method == "POST":

        try:
            starting_mileage = int(
                request.form.get("starting_mileage", "")
            )

            if starting_mileage < 0:
                raise ValueError

        except ValueError:
            flash("Enter a valid starting mileage.", "danger")
            return redirect(
                url_for("rental.start_rental", booking_id=booking_id)
            )

        rental = Rental(
            booking_id=booking_id,
            actual_pickup_date=datetime.utcnow(),
            starting_mileage=starting_mileage,
            rental_status="active"
        )

        try:
            vehicle.availability_status = "rented"

            db.session.add(rental)
            db.session.commit()

            flash("Rental started successfully.", "success")
            return redirect(url_for("rental.manage_rentals"))

        except Exception:
            db.session.rollback()
            flash("Unable to start the rental.", "danger")

    return render_template(
        "admin/start_rental.html",
        booking=booking
    )


# Return a rented vehicle
@rental_bp.route("/return/<int:rental_id>", methods=["GET", "POST"])
@login_required
def return_vehicle(rental_id):

    if not staff_required():
        return render_template("errors/403.html"), 403

    rental = Rental.query.get_or_404(rental_id)

    if rental.rental_status != "active":
        flash("This rental is not currently active.", "danger")
        return redirect(url_for("rental.manage_rentals"))

    booking = rental.booking
    vehicle = booking.vehicle

    if request.method == "POST":

        try:
            ending_mileage = int(
                request.form.get("ending_mileage", "")
            )

            additional_charges = Decimal(
                request.form.get("additional_charges", "0")
            )

            if ending_mileage < rental.starting_mileage:
                raise ValueError

            if additional_charges < 0:
                raise ValueError

        except (ValueError, InvalidOperation):
            flash("Please enter valid return information.", "danger")
            return redirect(
                url_for("rental.return_vehicle", rental_id=rental_id)
            )

        try:
            rental.mark_as_returned(ending_mileage)

            rental.additional_charges = additional_charges

            vehicle.availability_status = "available"
            booking.booking_status = "completed"

            db.session.commit()

            flash("Vehicle returned successfully.", "success")
            return redirect(url_for("rental.manage_rentals"))

        except Exception:
            db.session.rollback()
            flash("Unable to complete the vehicle return.", "danger")

    return render_template(
        "admin/return_vehicle.html",
        rental=rental,
        booking=booking,
        vehicle=vehicle
    )


# View rental details
@rental_bp.route("/details/<int:rental_id>")
@login_required
def rental_details(rental_id):

    if not staff_required():
        return render_template("errors/403.html"), 403

    rental = Rental.query.get_or_404(rental_id)

    return render_template(
        "admin/rental_details.html",
        rental=rental
    )
