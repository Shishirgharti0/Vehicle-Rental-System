
document.addEventListener("DOMContentLoaded", function () {

    // Validate required text fields.
    const requiredFields = document.querySelectorAll(
        "[data-required='true']"
    );

    requiredFields.forEach(function (field) {

        field.addEventListener("blur", function () {

            if (field.value.trim() === "") {
                showError(field, "This field is required.");
            } else {
                clearError(field);
            }

        });

    });


    // Validate email addresses.
    const emailFields = document.querySelectorAll(
        'input[type="email"]'
    );

    emailFields.forEach(function (field) {

        field.addEventListener("blur", function () {

            const emailPattern =
                /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

            if (
                field.value.trim() !== "" &&
                !emailPattern.test(field.value.trim())
            ) {
                showError(field, "Enter a valid email address.");
            } else {
                clearError(field);
            }

        });

    });


    // Validate phone numbers.
    const phoneFields = document.querySelectorAll(
        'input[type="tel"]'
    );

    phoneFields.forEach(function (field) {

        field.addEventListener("blur", function () {

            const phonePattern = /^[0-9+\-\s()]{7,20}$/;

            if (
                field.value.trim() !== "" &&
                !phonePattern.test(field.value.trim())
            ) {
                showError(field, "Enter a valid phone number.");
            } else {
                clearError(field);
            }

        });

    });


    // Validate password length.
    const passwordFields = document.querySelectorAll(
        'input[type="password"]'
    );

    passwordFields.forEach(function (field) {

        field.addEventListener("blur", function () {

            if (
                field.value !== "" &&
                field.value.length < 8
            ) {
                showError(
                    field,
                    "Password must contain at least 8 characters."
                );
            } else {
                clearError(field);
            }

        });

    });


    // Validate password confirmation.
    const password = document.getElementById("password");

    const confirmPassword =
        document.getElementById("confirm_password");

    if (password && confirmPassword) {

        function checkPasswordMatch() {

            if (
                confirmPassword.value !== "" &&
                password.value !== confirmPassword.value
            ) {
                showError(
                    confirmPassword,
                    "Passwords do not match."
                );
            } else {
                clearError(confirmPassword);
            }

        }

        password.addEventListener("input", checkPasswordMatch);

        confirmPassword.addEventListener(
            "input",
            checkPasswordMatch
        );

    }


    // Validate positive numerical values.
    const positiveNumberFields = document.querySelectorAll(
        "[data-positive-number]"
    );

    positiveNumberFields.forEach(function (field) {

        field.addEventListener("blur", function () {

            const value = parseFloat(field.value);

            if (
                field.value.trim() !== "" &&
                (!Number.isFinite(value) || value <= 0)
            ) {
                showError(field, "Enter a number greater than zero.");
            } else {
                clearError(field);
            }

        });

    });


    // Validate non-negative numerical values.
    const nonNegativeFields = document.querySelectorAll(
        "[data-non-negative]"
    );

    nonNegativeFields.forEach(function (field) {

        field.addEventListener("blur", function () {

            const value = Number(field.value);

            if (
                field.value.trim() !== "" &&
                (!Number.isFinite(value) || value < 0)
            ) {
                showError(field, "Value cannot be negative.");
            } else {
                clearError(field);
            }

        });

    });


    // Display validation messages.
    function showError(field, message) {

        clearError(field);

        field.classList.add("input-error");
        field.setAttribute("aria-invalid", "true");

        const error = document.createElement("small");

        error.className = "error-message";
        error.textContent = message;

        field.insertAdjacentElement("afterend", error);

    }


    // Remove validation messages.
    function clearError(field) {

        field.classList.remove("input-error");
        field.removeAttribute("aria-invalid");

        const nextElement = field.nextElementSibling;

        if (
            nextElement &&
            nextElement.classList.contains("error-message")
        ) {
            nextElement.remove();
        }

    }


    // Validate forms before submission.
    const forms = document.querySelectorAll(
        "form[data-validate='true']"
    );

    forms.forEach(function (form) {

        form.addEventListener("submit", function (event) {

            let valid = true;

            const fields = form.querySelectorAll(
                "input[required], select[required], textarea[required]"
            );

            fields.forEach(function (field) {

                if (!field.value.trim()) {
                    showError(field, "This field is required.");
                    valid = false;
                }

            });

            if (!valid) {
                event.preventDefault();
            }

        });

    });

});
