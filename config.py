
import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()


class Config:
    SECRET_KEY = os.getenv(
        "SECRET_KEY",
        "vehicle-rental-secret-key"
    )

    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "mysql+pymysql://root:Root%402002@localhost/vehicle_rental_db"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

