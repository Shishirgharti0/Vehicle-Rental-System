
from datetime import datetime

from app import db


class Rental(db.Model):

    __tablename__ = "rentals"

    rental_id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    booking_id = db.Column(
        db.Integer,
        db.ForeignKey("bookings.booking_id"),
        nullable=False,
        unique=True
    )

    actual_pickup_date = db.Column(
        db.DateTime
    )

    actual_return_date = db.Column(
        db.DateTime
    )

    starting_mileage = db.Column(
        db.Integer
    )

    ending_mileage = db.Column(
        db.Integer
    )

    additional_charges = db.Column(
        db.Numeric(10, 2),
        default=0.00
    )

    rental_status = db.Column(
        db.Enum(
            "not_started",
            "active",
            "returned",
            "overdue"
        ),
        default="not_started"
    )

    # Relationship with Booking
    booking = db.relationship(
        "Booking",
        back_populates="rental"
    )

    @property
    def distance_travelled(self):
        if (
            self.starting_mileage is not None
            and self.ending_mileage is not None
        ):
            return self.ending_mileage - self.starting_mileage

        return None

    def mark_as_returned(self, ending_mileage):
        if self.starting_mileage is not None:
            if ending_mileage < self.starting_mileage:
                raise ValueError(
                    "Ending mileage cannot be less than starting mileage."
                )

        self.ending_mileage = ending_mileage
        self.actual_return_date = datetime.utcnow()
        self.rental_status = "returned"

    def __repr__(self):
        return f"<Rental {self.rental_id}>"
