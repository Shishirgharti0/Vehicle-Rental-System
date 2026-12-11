
document.addEventListener("DOMContentLoaded", function () {

    // Automatically remove flash messages after a few seconds.
    const flashMessages = document.querySelectorAll(".alert");

    flashMessages.forEach(function (message) {
        setTimeout(function () {
            message.style.transition = "opacity 0.5s ease";
            message.style.opacity = "0";

            setTimeout(function () {
                message.remove();
            }, 500);

        }, 5000);
    });


    // Handle confirmation forms.
    const confirmationForms = document.querySelectorAll(
        "form[data-confirm]"
    );

    confirmationForms.forEach(function (form) {
        form.addEventListener("submit", function (event) {
            const message = form.dataset.confirm;

            if (!confirm(message)) {
                event.preventDefault();
            }
        });
    });


    // Prevent accidental double submission.
    const submitForms = document.querySelectorAll("form");

    submitForms.forEach(function (form) {
        form.addEventListener("submit", function () {

            const submitButton = form.querySelector(
                'button[type="submit"]'
            );

            if (submitButton && form.checkValidity()) {
                submitButton.dataset.originalText =
                    submitButton.textContent;

                submitButton.disabled = true;
                submitButton.textContent = "Processing...";
            }
        });
    });


    // Highlight the active navigation link.
    const currentPath = window.location.pathname;

    const navigationLinks = document.querySelectorAll(
        ".navbar-links a"
    );

    navigationLinks.forEach(function (link) {
        const linkPath = new URL(link.href).pathname;

        if (
            linkPath === currentPath &&
            currentPath !== "/"
        ) {
            link.classList.add("active");
        }
    });


    // Basic email format validation.
    const emailInputs = document.querySelectorAll(
        'input[type="email"]'
    );

    emailInputs.forEach(function (input) {
        input.addEventListener("blur", function () {

            const emailPattern =
                /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

            if (
                input.value.trim() !== "" &&
                !emailPattern.test(input.value.trim())
            ) {
                input.setCustomValidity(
                    "Please enter a valid email address."
                );
            } else {
                input.setCustomValidity("");
            }
        });
    });


    // Password confirmation validation.
    const password = document.getElementById("password");
    const confirmPassword =
        document.getElementById("confirm_password");

    if (password && confirmPassword) {

        function validatePasswords() {
            if (
                confirmPassword.value !== "" &&
                password.value !== confirmPassword.value
            ) {
                confirmPassword.setCustomValidity(
                    "Passwords do not match."
                );
            } else {
                confirmPassword.setCustomValidity("");
            }
        }

        password.addEventListener("input", validatePasswords);
        confirmPassword.addEventListener("input", validatePasswords);
    }


    // Update the copyright year automatically.
    const copyrightYear =
        document.getElementById("copyright-year");

    if (copyrightYear) {
        copyrightYear.textContent =
            new Date().getFullYear();
    }

});
