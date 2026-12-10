
from app import db


class Customer(db.Model):

    __tablename__ = "customers"

    customer_id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.user_id", ondelete="CASCADE"),
        nullable=False,
        unique=True
    )

    driving_license = db.Column(
        db.String(50),
        nullable=False,
        unique=True
    )

    address = db.Column(db.Text)

    date_of_birth = db.Column(db.Date)

    # Relationship with User
    user = db.relationship(
        "User",
        back_populates="customer"
    )

    # Relationship with Bookings
    bookings = db.relationship(
        "Booking",
        back_populates="customer",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Customer {self.customer_id}>"
