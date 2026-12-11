
document.addEventListener("DOMContentLoaded", function () {

    const pickupDate = document.getElementById("pickup_date");
    const returnDate = document.getElementById("return_date");

    const dailyRate = document.getElementById("daily_rate");
    const totalDays = document.getElementById("total_days");
    const totalAmount = document.getElementById("total_amount");

    const today = new Date();
    today.setHours(0, 0, 0, 0);

    // Set the earliest selectable pickup date.
    if (pickupDate && !pickupDate.min) {
        pickupDate.min = formatDate(today);
    }

    // Calculate the booking duration and estimated price.
    function calculateBooking() {

        if (!pickupDate || !returnDate) {
            return;
        }

        const pickup = new Date(pickupDate.value + "T00:00:00");
        const returning = new Date(returnDate.value + "T00:00:00");

        if (
            !pickupDate.value ||
            !returnDate.value ||
            Number.isNaN(pickup.getTime()) ||
            Number.isNaN(returning.getTime())
        ) {
            updateSummary(0, 0);
            return;
        }

        const difference = returning - pickup;
        const days = Math.ceil(
            difference / (1000 * 60 * 60 * 24)
        );

        if (days <= 0) {
            updateSummary(0, 0);
            return;
        }

        let rate = 0;

        if (dailyRate) {
            rate = parseFloat(
                dailyRate.value ||
                dailyRate.dataset.rate ||
                "0"
            );
        }

        if (Number.isNaN(rate) || rate < 0) {
            rate = 0;
        }

        const amount = days * rate;

        updateSummary(days, amount);
    }


    // Update the booking summary.
    function updateSummary(days, amount) {

        if (totalDays) {
            totalDays.textContent = days;
        }

        if (totalAmount) {
            totalAmount.textContent = amount.toFixed(2);
        }

        const daysInput = document.getElementById("rental_days");

        if (daysInput) {
            daysInput.value = days;
        }

        const amountInput = document.getElementById("estimated_amount");

        if (amountInput) {
            amountInput.value = amount.toFixed(2);
        }
    }


    // Format a date as YYYY-MM-DD.
    function formatDate(date) {

        const year = date.getFullYear();

        const month = String(
            date.getMonth() + 1
        ).padStart(2, "0");

        const day = String(
            date.getDate()
        ).padStart(2, "0");

        return `${year}-${month}-${day}`;
    }


    // Validate the pickup date.
    if (pickupDate) {

        pickupDate.addEventListener("change", function () {

            if (returnDate) {
                returnDate.min = pickupDate.value;

                if (
                    returnDate.value &&
                    returnDate.value <= pickupDate.value
                ) {
                    returnDate.value = "";
                }
            }

            calculateBooking();
        });
    }


    // Validate the return date.
    if (returnDate) {

        returnDate.addEventListener("change", function () {

            if (
                pickupDate &&
                pickupDate.value &&
                returnDate.value <= pickupDate.value
            ) {
                alert("Return date must be after the pickup date.");
                returnDate.value = "";
            }

            calculateBooking();
        });
    }


    // Recalculate when the daily rental rate changes.
    if (dailyRate) {
        dailyRate.addEventListener("input", calculateBooking);
    }


    // Validate the booking form before submission.
    const bookingForm = document.getElementById("booking-form");

    if (bookingForm) {

        bookingForm.addEventListener("submit", function (event) {

            if (
                !pickupDate ||
                !returnDate ||
                !pickupDate.value ||
                !returnDate.value
            ) {
                event.preventDefault();
                alert("Please select both pickup and return dates.");
                return;
            }

            if (returnDate.value <= pickupDate.value) {
                event.preventDefault();
                alert("Return date must be after pickup date.");
                return;
            }

            const selectedPickup =
                new Date(pickupDate.value + "T00:00:00");

            if (selectedPickup < today) {
                event.preventDefault();
                alert("Pickup date cannot be in the past.");
            }
        });
    }


    // Calculate the initial booking summary.
    calculateBooking();

});
