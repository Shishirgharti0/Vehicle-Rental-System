
from datetime import datetime

from app import db


class Maintenance(db.Model):

    __tablename__ = "maintenance"

    maintenance_id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    vehicle_id = db.Column(
        db.Integer,
        db.ForeignKey("vehicles.vehicle_id"),
        nullable=False
    )

    maintenance_type = db.Column(
        db.String(100),
        nullable=False
    )

    description = db.Column(db.Text)

    maintenance_date = db.Column(
        db.Date,
        nullable=False
    )

    cost = db.Column(
        db.Numeric(10, 2),
        default=0.00
    )

    maintenance_status = db.Column(
        db.Enum(
            "scheduled",
            "in_progress",
            "completed"
        ),
        default="scheduled"
    )

    # Relationship with Vehicle
    vehicle = db.relationship(
        "Vehicle",
        back_populates="maintenance_records"
    )

    def mark_as_completed(self):
        self.maintenance_status = "completed"

    def __repr__(self):
        return f"<Maintenance {self.maintenance_id}>"
