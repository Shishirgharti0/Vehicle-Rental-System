
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from sqlalchemy.exc import IntegrityError

from app import db
from models.vehicle import Vehicle
from models.booking import Booking
from models.rental import Rental

vehicle_bp = Blueprint("vehicle", __name__, url_prefix="/vehicles")


def admin_required():
    return (
        current_user.is_authenticated
        and current_user.role == "admin"
    )


# Display all vehicles for administrators
@vehicle_bp.route("/manage")
@login_required
def manage_vehicles():

    if not admin_required():
        return render_template("errors/403.html"), 403

    vehicles = Vehicle.query.order_by(
        Vehicle.created_at.desc()
    ).all()

    return render_template(
        "admin/manage_vehicles.html",
        vehicles=vehicles
    )


# Add a new vehicle
@vehicle_bp.route("/add", methods=["GET", "POST"])
@login_required
def add_vehicle():

    if not admin_required():
        return render_template("errors/403.html"), 403

    if request.method == "POST":

        registration_number = request.form.get(
            "registration_number", ""
        ).strip().upper()

        brand = request.form.get("brand", "").strip()
        model = request.form.get("model", "").strip()
        vehicle_type = request.form.get("vehicle_type", "").strip()
        colour = request.form.get("colour", "").strip()
        fuel_type = request.form.get("fuel_type", "").strip()
        transmission = request.form.get("transmission", "").strip()
        description = request.form.get("description", "").strip()
        image = request.form.get("image", "").strip()

        try:
            year = int(request.form.get("year", "0"))
            seating_capacity = int(
                request.form.get("seating_capacity", "5")
            )
            daily_rate = float(request.form.get("daily_rate", "0"))

            if year < 1900 or year > 2100:
                raise ValueError

            if seating_capacity < 1:
                raise ValueError

            if daily_rate <= 0:
                raise ValueError

        except ValueError:
            flash("Please enter valid vehicle specifications and price.", "danger")
            return redirect(url_for("vehicle.add_vehicle"))

        if not registration_number or not brand or not model:
            flash("Registration number, brand and model are required.", "danger")
            return redirect(url_for("vehicle.add_vehicle"))

        existing_vehicle = Vehicle.query.filter_by(
            registration_number=registration_number
        ).first()

        if existing_vehicle:
            flash("This registration number already exists.", "danger")
            return redirect(url_for("vehicle.add_vehicle"))

        vehicle = Vehicle(
            registration_number=registration_number,
            brand=brand,
            model=model,
            vehicle_type=vehicle_type,
            year=year,
            colour=colour,
            fuel_type=fuel_type,
            transmission=transmission,
            seating_capacity=seating_capacity,
            daily_rate=daily_rate,
            description=description,
            image=image,
            availability_status="available"
        )

        try:
            db.session.add(vehicle)
            db.session.commit()

            flash("Vehicle added successfully.", "success")
            return redirect(url_for("vehicle.manage_vehicles"))

        except IntegrityError:
            db.session.rollback()
            flash("Vehicle registration number already exists.", "danger")

        except Exception:
            db.session.rollback()
            flash("Unable to add vehicle.", "danger")

    return render_template("admin/add_vehicle.html")


# Edit vehicle details
@vehicle_bp.route("/edit/<int:vehicle_id>", methods=["GET", "POST"])
@login_required
def edit_vehicle(vehicle_id):

    if not admin_required():
        return render_template("errors/403.html"), 403

    vehicle = Vehicle.query.get_or_404(vehicle_id)

    if request.method == "POST":

        vehicle.registration_number = request.form.get(
            "registration_number", ""
        ).strip().upper()

        vehicle.brand = request.form.get("brand", "").strip()
        vehicle.model = request.form.get("model", "").strip()
        vehicle.vehicle_type = request.form.get("vehicle_type", "").strip()
        vehicle.colour = request.form.get("colour", "").strip()
        vehicle.fuel_type = request.form.get("fuel_type", "").strip()
        vehicle.transmission = request.form.get("transmission", "").strip()
        vehicle.description = request.form.get("description", "").strip()
        vehicle.image = request.form.get("image", "").strip()

        try:
            vehicle.year = int(request.form.get("year", "0"))
            vehicle.seating_capacity = int(
                request.form.get("seating_capacity", "5")
            )
            vehicle.daily_rate = float(
                request.form.get("daily_rate", "0")
            )

            if not 1900 <= vehicle.year <= 2100:
                raise ValueError

            if vehicle.seating_capacity < 1 or vehicle.daily_rate <= 0:
                raise ValueError

            db.session.commit()

            flash("Vehicle updated successfully.", "success")
            return redirect(url_for("vehicle.manage_vehicles"))

        except ValueError:
            db.session.rollback()
            flash("Please enter valid vehicle details.", "danger")

        except IntegrityError:
            db.session.rollback()
            flash("Registration number is already in use.", "danger")

        except Exception:
            db.session.rollback()
            flash("Unable to update vehicle.", "danger")

    return render_template(
        "admin/add_vehicle.html",
        vehicle=vehicle,
        editing=True
    )


# Update vehicle availability
@vehicle_bp.route("/status/<int:vehicle_id>", methods=["POST"])
@login_required
def update_vehicle_status(vehicle_id):

    if not admin_required():
        return render_template("errors/403.html"), 403

    vehicle = Vehicle.query.get_or_404(vehicle_id)

    new_status = request.form.get("availability_status")

    allowed_statuses = [
        "available",
        "booked",
        "rented",
        "maintenance"
    ]

    if new_status not in allowed_statuses:
        flash("Invalid vehicle status.", "danger")
        return redirect(url_for("vehicle.manage_vehicles"))

    # Do not make an actively rented vehicle available
    active_rental = Rental.query.join(Booking).filter(
        Booking.vehicle_id == vehicle_id,
        Rental.rental_status == "active"
    ).first()

    if active_rental and new_status != "rented":
        flash("This vehicle has an active rental.", "danger")
        return redirect(url_for("vehicle.manage_vehicles"))

    vehicle.availability_status = new_status

    try:
        db.session.commit()
        flash("Vehicle status updated successfully.", "success")

    except Exception:
        db.session.rollback()
        flash("Unable to update vehicle status.", "danger")

    return redirect(url_for("vehicle.manage_vehicles"))


# Delete vehicle
@vehicle_bp.route("/delete/<int:vehicle_id>", methods=["POST"])
@login_required
def delete_vehicle(vehicle_id):

    if not admin_required():
        return render_template("errors/403.html"), 403

    vehicle = Vehicle.query.get_or_404(vehicle_id)

    # Prevent deletion if booking records exist
    existing_booking = Booking.query.filter_by(
        vehicle_id=vehicle_id
    ).first()

    if existing_booking:
        flash(
            "This vehicle cannot be deleted because booking records exist.",
            "danger"
        )
        return redirect(url_for("vehicle.manage_vehicles"))

    try:
        db.session.delete(vehicle)
        db.session.commit()

        flash("Vehicle deleted successfully.", "success")

    except Exception:
        db.session.rollback()
        flash("Unable to delete vehicle.", "danger")

    return redirect(url_for("vehicle.manage_vehicles"))
