
# Vehicle Rental Management System

## 1. Project Overview

The Vehicle Rental Management System is a web-based application developed using Python Flask and MySQL.

The system allows customers to view available vehicles, register accounts, make rental bookings and check their booking and payment information.

Administrators can manage vehicles, customers, staff, bookings, rentals and payments through an administrative dashboard.

## 2. Main Features

### Customer Features
- Customer registration and login
- Customer profile management
- Browse available vehicles
- View vehicle details and prices
- Create vehicle bookings
- View booking history
- Cancel eligible bookings
- View payment records

### Administrator Features
- Administrator login
- Dashboard with system information
- Add, update and manage vehicles
- Manage customer accounts
- Create and manage staff accounts
- View and update bookings
- Start vehicle rentals
- Process vehicle returns
- Record and manage payments
- View rental and payment information

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| MySQL | Database management |
| SQLAlchemy | Database operations |
| Flask-Login | User authentication |
| HTML | Web page structure |
| CSS | Website styling |
| JavaScript | Client-side interactions |
| Bootstrap | Responsive interface components |
| Pytest | Application testing |

## 4. Project Structure

```text
VehicleRentalManagementSystem/
│
├── app.py
├── config.py
├── requirements.txt
├── README.md
├── .env
├── .gitignore
│
├── database/
├── models/
├── routes/
├── templates/
├── static/
└── tests/
```

## 5. Installation Requirements

Install the following software before running the application:

- Python 3.10 or later
- MySQL Server
- MySQL Workbench
- Visual Studio Code
- Python package manager (pip)

## 6. Database Configuration

1. Open MySQL Workbench.
2. Connect to your MySQL server.
3. Create the database named `vehicle_rental_db`.
4. Check the database connection details in the `.env` file.
5. Ensure the MySQL username and password are correct.

The application uses the following database name:

```sql
CREATE DATABASE vehicle_rental_db;
```

## 7. Environment Setup

Open the project folder in Visual Studio Code.

Create and activate a virtual environment.

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

Install the required packages:

```bash
pip install -r requirements.txt
```

## 8. Running the Application

Make sure MySQL Server is running.

Start the Flask application:

```bash
python app.py
```

Open a web browser and visit:

```text
http://127.0.0.1:5000/
```

## 9. Running Tests

The project includes automated tests using Pytest.

Run the tests from the main project directory:

```bash
pytest -v
```

To run a specific test file:

```bash
pytest tests/test_auth.py -v
```

## 10. Security Considerations

- Passwords are stored using password hashing.
- User authentication is handled through Flask-Login.
- Database credentials are stored in the `.env` file.
- The `.env` file should not be uploaded to a public GitHub repository.
- Administrative pages require appropriate access permissions.
- User input should be validated before database operations.

## 11. Project Limitations

- The application records payments but does not connect to an external payment gateway.
- Vehicle images are loaded from external image URLs.
- Online payment processing is not included.
- The application requires an active MySQL database connection.

## 12. Future Improvements

- Integration with an online payment gateway.
- Email and SMS booking notifications.
- Advanced vehicle search and filtering.
- Customer reviews and ratings.
- Vehicle availability calendar.
- More detailed financial and rental reports.

## 13. Project Purpose

The purpose of this project is to develop a centralised vehicle rental platform that simplifies vehicle booking and rental administration. It provides separate customer and administrative functions to support the management of vehicles, bookings, rentals and payments.
```
