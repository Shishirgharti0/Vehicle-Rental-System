
import uuid


PASSWORD = "James@12345"


def register_customer(client):
    """Register a unique test customer."""

    email = f"customer_{uuid.uuid4().hex[:8]}@example.com"

    response = client.post(
        "/register",
        data={
            "full_name": "James Smith",
            "email": email,
            "phone": "07700900123",
            "driving_license": f"SMITH{uuid.uuid4().hex[:10].upper()}",
            "address": "25 Oxford Street, Manchester, M1 4EA",
            "password": PASSWORD,
            "confirm_password": PASSWORD
        },
        follow_redirects=True
    )

    return email, response


def login_customer(client, email):
    """Log in a registered customer."""

    return client.post(
        "/login",
        data={
            "email": email,
            "password": PASSWORD
        },
        follow_redirects=True
    )


def create_logged_in_customer(client):
    """Register and log in a customer for protected-page tests."""

    email, registration_response = register_customer(client)

    assert registration_response.status_code == 200

    login_response = login_customer(client, email)

    assert login_response.status_code == 200

    return email


# TEST 1: Homepage loads successfully
def test_homepage(client):
    response = client.get("/")

    assert response.status_code == 200


# TEST 2: Registration page loads successfully
def test_registration_page(client):
    response = client.get("/register")

    assert response.status_code == 200


# TEST 3: Customer registration succeeds
def test_customer_registration(client, app):
    from app import db
    from models.user import User

    email, response = register_customer(client)

    assert response.status_code == 200

    with app.app_context():
        registered_user = User.query.filter_by(email=email).first()

        assert registered_user is not None
        assert registered_user.email == email


# TEST 4: Login page loads successfully
def test_login_page(client):
    response = client.get("/login")

    assert response.status_code == 200


# TEST 5: Customer login succeeds
def test_customer_login(client):
    email, registration_response = register_customer(client)

    assert registration_response.status_code == 200

    response = login_customer(client, email)

    assert response.status_code == 200

    dashboard_response = client.get(
        "/customer/dashboard",
        follow_redirects=True
    )

    assert dashboard_response.status_code == 200
    assert dashboard_response.request.path == "/customer/dashboard"


# TEST 6: Customer dashboard loads successfully
def test_customer_dashboard(client):
    create_logged_in_customer(client)

    response = client.get(
        "/customer/dashboard",
        follow_redirects=True
    )

    assert response.status_code == 200
    assert response.request.path == "/customer/dashboard"


# TEST 7: Vehicle listing loads successfully
def test_vehicle_listing(client):
    create_logged_in_customer(client)

    response = client.get(
        "/customer/vehicles",
        follow_redirects=True
    )

    assert response.status_code == 200
    assert response.request.path == "/customer/vehicles"
