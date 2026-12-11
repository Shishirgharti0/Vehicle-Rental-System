
from datetime import datetime, date

from app import db


class Booking(db.Model):

    __tablename__ = "bookings"

    booking_id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    customer_id = db.Column(
        db.Integer,
        db.ForeignKey("customers.customer_id"),
        nullable=False
    )

    vehicle_id = db.Column(
        db.Integer,
        db.ForeignKey("vehicles.vehicle_id"),
        nullable=False
    )

    pickup_date = db.Column(
        db.Date,
        nullable=False
    )

    return_date = db.Column(
        db.Date,
        nullable=False
    )

    pickup_location = db.Column(
        db.String(255)
    )

    total_amount = db.Column(
        db.Numeric(10, 2),
        nullable=False
    )

    booking_status = db.Column(
        db.Enum(
            "pending",
            "confirmed",
            "cancelled",
            "completed"
        ),
        default="pending"
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    # Relationships
    customer = db.relationship(
        "Customer",
        back_populates="bookings"
    )

    vehicle = db.relationship(
        "Vehicle",
        back_populates="bookings"
    )

    rental = db.relationship(
        "Rental",
        back_populates="booking",
        uselist=False
    )

    payments = db.relationship(
        "Payment",
        back_populates="booking"
    )

    @property
    def rental_days(self):
        return (self.return_date - self.pickup_date).days

    @property
    def is_valid_date_range(self):
        return (
            self.pickup_date >= date.today()
            and self.return_date > self.pickup_date
        )

    def __repr__(self):
        return f"<Booking {self.booking_id}>"
