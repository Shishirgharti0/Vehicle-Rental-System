
from datetime import datetime

from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from app import db


class User(UserMixin, db.Model):

    __tablename__ = "users"

    user_id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    full_name = db.Column(db.String(100), nullable=False)

    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False
    )

    password = db.Column(db.String(255), nullable=False)

    phone = db.Column(db.String(20))

    role = db.Column(
        db.Enum("customer", "staff", "admin"),
        nullable=False,
        default="customer"
    )

    account_status = db.Column(
        db.Enum("active", "inactive"),
        default="active"
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    # Relationships
    customer = db.relationship(
        "Customer",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan"
    )

    staff = db.relationship(
        "Staff",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan"
    )

    def set_password(self, password):
        """Hash and save the user's password."""
        self.password = generate_password_hash(password)

    def check_password(self, password):
        """Verify the entered password."""
        return check_password_hash(self.password, password)

    def get_id(self):
        """Return the user ID for Flask-Login."""
        return str(self.user_id)

    def is_active(self):
        """Check whether the account is active."""
        return self.account_status == "active"

    def __repr__(self):
        return f"<User {self.email}>"
