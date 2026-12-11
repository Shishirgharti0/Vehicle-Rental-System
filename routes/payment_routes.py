
from decimal import Decimal, InvalidOperation

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from flask_login import login_required, current_user

from app import db
from models.payment import Payment
from models.booking import Booking
from models.customer import Customer


payment_bp = Blueprint(
    "payment",
    __name__,
    url_prefix="/payments"
)


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def staff_required():
    return (
        current_user.is_authenticated
        and current_user.role in ["admin", "staff"]
    )


def get_customer():
    return Customer.query.filter_by(
        user_id=current_user.user_id
    ).first()


def get_outstanding_amount(booking):
    """Calculate the remaining amount after completed payments."""

    completed_amount = sum(
        (
            Decimal(str(payment.amount))
            for payment in booking.payments
            if payment.payment_status == "completed"
        ),
        Decimal("0.00")
    )

    total_amount = Decimal(str(booking.total_amount))

    return max(
        Decimal("0.00"),
        total_amount - completed_amount
    )


# ==========================================
# ADMIN: DISPLAY PAYMENT RECORDS
# ==========================================

@payment_bp.route("/manage")
@login_required
def manage_payments():

    if not staff_required():
        return render_template("errors/403.html"), 403

    payments = Payment.query.order_by(
        Payment.payment_date.desc()
    ).all()

    return render_template(
        "admin/manage_payments.html",
        payments=payments
    )


# ==========================================
# ADMIN: RECORD PAYMENT
# ==========================================

@payment_bp.route(
    "/record/<int:booking_id>",
    methods=["GET", "POST"]
)
@login_required
def record_payment(booking_id):

    if not staff_required():
        return render_template("errors/403.html"), 403

    booking = Booking.query.get_or_404(booking_id)

    if booking.booking_status not in ["confirmed", "completed"]:
        flash(
            "Payment can only be recorded for confirmed or completed bookings.",
            "danger"
        )
        return redirect(url_for("booking.manage_bookings"))

    outstanding = get_outstanding_amount(booking)

    if outstanding <= 0:
        flash(
            "This booking has already been fully paid.",
            "warning"
        )
        return redirect(url_for("payment.manage_payments"))

    if request.method == "POST":

        try:
            amount = Decimal(
                request.form.get("amount", "0")
            )

            if not amount.is_finite() or amount <= 0:
                raise ValueError

            if amount > outstanding:
                flash(
                    f"Payment cannot exceed the outstanding balance of {outstanding:.2f}.",
                    "danger"
                )
                return redirect(
                    url_for(
                        "payment.record_payment",
                        booking_id=booking_id
                    )
                )

        except (ValueError, InvalidOperation):
            flash(
                "Please enter a valid payment amount.",
                "danger"
            )
            return redirect(
                url_for(
                    "payment.record_payment",
                    booking_id=booking_id
                )
            )

        payment_method = request.form.get("payment_method")

        allowed_methods = [
            "cash",
            "card",
            "bank_transfer",
            "online"
        ]

        if payment_method not in allowed_methods:
            flash(
                "Please select a valid payment method.",
                "danger"
            )
            return redirect(
                url_for(
                    "payment.record_payment",
                    booking_id=booking_id
                )
            )

        transaction_reference = request.form.get(
            "transaction_reference",
            ""
        ).strip()

        payment = Payment(
            booking_id=booking.booking_id,
            amount=amount,
            payment_method=payment_method,
            payment_status="completed",
            transaction_reference=transaction_reference or None
        )

        try:
            db.session.add(payment)
            db.session.commit()

            flash(
                "Payment recorded successfully.",
                "success"
            )

            return redirect(
                url_for("payment.manage_payments")
            )

        except Exception:
            db.session.rollback()

            flash(
                "Unable to record payment.",
                "danger"
            )

    return render_template(
        "admin/record_payment.html",
        booking=booking,
        outstanding=outstanding
    )


# ==========================================
# CUSTOMER: INITIATE PAYMENT
# ==========================================

@payment_bp.route(
    "/initiate/<int:booking_id>",
    methods=["POST"]
)
@login_required
def initiate_payment(booking_id):

    if current_user.role != "customer":
        return render_template("errors/403.html"), 403

    customer = get_customer()

    if not customer:
        flash(
            "Customer profile not found.",
            "danger"
        )
        return redirect(
            url_for("customer.dashboard")
        )

    booking = Booking.query.get_or_404(booking_id)

    # Verify booking ownership
    if booking.customer_id != customer.customer_id:
        return render_template("errors/403.html"), 403

    # Check booking status
    if booking.booking_status not in ["confirmed", "completed"]:
        flash(
            "Payment is only available for confirmed or completed bookings.",
            "danger"
        )
        return redirect(
            url_for(
                "booking.booking_details",
                booking_id=booking_id
            )
        )

    outstanding = get_outstanding_amount(booking)

    if outstanding <= 0:
        flash(
            "This booking has already been fully paid.",
            "info"
        )
        return redirect(
            url_for("payment.my_payments")
        )

    # Prevent duplicate pending payment requests
    existing_pending = Payment.query.filter_by(
        booking_id=booking.booking_id,
        payment_status="pending"
    ).first()

    if existing_pending:
        flash(
            "A payment request is already pending for this booking.",
            "warning"
        )
        return redirect(
            url_for("payment.my_payments")
        )

    payment_method = request.form.get("payment_method")

    allowed_methods = [
        "cash",
        "card",
        "bank_transfer",
        "online"
    ]

    if payment_method not in allowed_methods:
        flash(
            "Please select a valid payment method.",
            "danger"
        )
        return redirect(
            url_for(
                "booking.booking_details",
                booking_id=booking_id
            )
        )

    payment = Payment(
        booking_id=booking.booking_id,
        amount=outstanding,
        payment_method=payment_method,
        payment_status="pending"
    )

    try:
        db.session.add(payment)
        db.session.commit()

        flash(
            "Payment request submitted successfully. Awaiting verification.",
            "success"
        )

    except Exception:
        db.session.rollback()

        flash(
            "Unable to submit your payment request.",
            "danger"
        )

    return redirect(
        url_for("payment.my_payments")
    )


# ==========================================
# ADMIN: UPDATE PAYMENT STATUS
# ==========================================

@payment_bp.route(
    "/update-status/<int:payment_id>",
    methods=["POST"]
)
@login_required
def update_payment_status(payment_id):

    if not staff_required():
        return render_template("errors/403.html"), 403

    payment = Payment.query.get_or_404(payment_id)

    new_status = request.form.get("payment_status")

    allowed_statuses = [
        "pending",
        "completed",
        "failed",
        "refunded"
    ]

    if new_status not in allowed_statuses:
        flash(
            "Invalid payment status.",
            "danger"
        )
        return redirect(
            url_for("payment.manage_payments")
        )

    if payment.payment_status == "refunded":
        flash(
            "A refunded payment cannot be changed.",
            "danger"
        )
        return redirect(
            url_for("payment.manage_payments")
        )

    if new_status == "refunded":

        if payment.payment_status != "completed":
            flash(
                "Only completed payments can be refunded.",
                "danger"
            )
            return redirect(
                url_for("payment.manage_payments")
            )

    # Do not allow a payment to be completed
    # if it would exceed the booking balance.
    if new_status == "completed":

        booking = payment.booking

        other_completed = sum(
            (
                Decimal(str(p.amount))
                for p in booking.payments
                if p.payment_status == "completed"
                and p.payment_id != payment.payment_id
            ),
            Decimal("0.00")
        )

        total_amount = Decimal(str(booking.total_amount))

        if other_completed + Decimal(str(payment.amount)) > total_amount:
            flash(
                "Completing this payment would exceed the booking amount.",
                "danger"
            )
            return redirect(
                url_for("payment.manage_payments")
            )

    try:
        payment.payment_status = new_status

        db.session.commit()

        flash(
            "Payment status updated successfully.",
            "success"
        )

    except Exception:
        db.session.rollback()

        flash(
            "Unable to update payment status.",
            "danger"
        )

    return redirect(
        url_for("payment.manage_payments")
    )


# ==========================================
# CUSTOMER: MY PAYMENT HISTORY
# ==========================================

@payment_bp.route("/my-payments")
@login_required
def my_payments():

    if current_user.role != "customer":
        return render_template("errors/403.html"), 403

    customer = get_customer()

    if not customer:
        flash(
            "Customer profile not found.",
            "danger"
        )
        return redirect(
            url_for("customer.dashboard")
        )

    payments = Payment.query.join(
        Booking,
        Payment.booking_id == Booking.booking_id
    ).filter(
        Booking.customer_id == customer.customer_id
    ).order_by(
        Payment.payment_date.desc()
    ).all()

    total_paid = sum(
        (
            Decimal(str(payment.amount))
            for payment in payments
            if payment.payment_status == "completed"
        ),
        Decimal("0.00")
    )

    pending_amount = sum(
        (
            Decimal(str(payment.amount))
            for payment in payments
            if payment.payment_status == "pending"
        ),
        Decimal("0.00")
    )

    return render_template(
        "customer/my_payments.html",
        payments=payments,
        total_paid=total_paid,
        pending_amount=pending_amount
    )


# ==========================================
# VIEW PAYMENT DETAILS
# ==========================================

@payment_bp.route("/details/<int:payment_id>")
@login_required
def payment_details(payment_id):

    payment = Payment.query.get_or_404(payment_id)

    if current_user.role == "customer":

        customer = get_customer()

        if (
            not customer
            or payment.booking.customer_id != customer.customer_id
        ):
            return render_template("errors/403.html"), 403

        return render_template(
            "customer/payment_details.html",
            payment=payment
        )

    elif current_user.role not in ["admin", "staff"]:

        return render_template("errors/403.html"), 403

    return render_template(
        "admin/payment_details.html",
        payment=payment
    )
