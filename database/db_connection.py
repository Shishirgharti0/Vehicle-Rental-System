
from app import db


def init_database(app):
    """
    Initialise the database and create all registered tables.
    """

    with app.app_context():
        import models

        db.create_all()

        print("Database connected successfully.")
        print("Database tables created successfully.")


def get_database():
    """
    Return the SQLAlchemy database instance.
    """

    return db
