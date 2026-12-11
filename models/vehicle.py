
from datetime import datetime

from app import db


class Vehicle(db.Model):

    __tablename__ = "vehicles"

    vehicle_id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    registration_number = db.Column(
        db.String(30),
        unique=True,
        nullable=False
    )

    brand = db.Column(
        db.String(60),
        nullable=False
    )

    model = db.Column(
        db.String(60),
        nullable=False
    )

    vehicle_type = db.Column(db.String(50))

    year = db.Column(db.Integer)

    colour = db.Column(db.String(30))

    fuel_type = db.Column(db.String(30))

    transmission = db.Column(db.String(30))

    seating_capacity = db.Column(
        db.Integer,
        default=5
    )

    daily_rate = db.Column(
        db.Numeric(10, 2),
        nullable=False
    )

    description = db.Column(db.Text)

    image = db.Column(db.String(255))

    availability_status = db.Column(
        db.Enum(
            "available",
            "booked",
            "rented",
            "maintenance"
        ),
        default="available"
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    # Relationship with bookings
    bookings = db.relationship(
        "Booking",
        back_populates="vehicle"
    )

    # Relationship with maintenance records
    maintenance_records = db.relationship(
        "Maintenance",
        back_populates="vehicle"
    )

    @property
    def display_name(self):
        return f"{self.brand} {self.model}"

    def __repr__(self):
        return f"<Vehicle {self.registration_number}>"
