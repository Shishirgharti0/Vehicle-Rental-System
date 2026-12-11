
from app import db


class Staff(db.Model):

    __tablename__ = "staff"

    staff_id = db.Column(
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

    employee_id = db.Column(
        db.String(30),
        nullable=False,
        unique=True
    )

    department = db.Column(db.String(100))

    # Relationship with User
    user = db.relationship(
        "User",
        back_populates="staff"
    )

    def __repr__(self):
        return f"<Staff {self.employee_id}>"
