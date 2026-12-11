
from datetime import datetime

from app import db


class Payment(db.Model):

    __tablename__ = "payments"

    payment_id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    booking_id = db.Column(
        db.Integer,
        db.ForeignKey("bookings.booking_id"),
        nullable=False
    )

    amount = db.Column(
        db.Numeric(10, 2),
        nullable=False
    )

    payment_method = db.Column(
        db.Enum(
            "cash",
            "card",
            "bank_transfer",
            "online"
        ),
        nullable=False
    )

    payment_status = db.Column(
        db.Enum(
            "pending",
            "completed",
            "failed",
            "refunded"
        ),
        default="pending"
    )

    transaction_reference = db.Column(
        db.String(100)
    )

    payment_date = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    # Relationship with Booking
    booking = db.relationship(
        "Booking",
        back_populates="payments"
    )

    def mark_as_completed(self, transaction_reference=None):
        self.payment_status = "completed"

        if transaction_reference:
            self.transaction_reference = transaction_reference

    def mark_as_failed(self):
        self.payment_status = "failed"

    def refund_payment(self):
        if self.payment_status != "completed":
            raise ValueError(
                "Only completed payments can be refunded."
            )

        self.payment_status = "refunded"

    def __repr__(self):
        return f"<Payment {self.payment_id}>"
