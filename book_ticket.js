document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("book-ticket-form");
    if (form) {
        const nameInput = form.querySelector("input[name='name']");
        const ageInput = form.querySelector("input[name='age']");
        const genderSelect = form.querySelector("select[name='gender']");
        const emailInput = form.querySelector("input[name='email']");
        const phoneInput = form.querySelector("input[name='phone']");
        const addressInput = form.querySelector("textarea[name='address']");
        const flightSelect = form.querySelector("select[name='flight_id']");
        const classSelect = form.querySelector("select[name='class']");
        const submitBtn = form.querySelector("input[type='submit']");
        const priceDisplay = document.getElementById("price-display");

        const validateForm = () => {
            const name = nameInput.value.trim();
            const age = parseInt(ageInput.value) || 0; // Parse age
            const gender = genderSelect.value;
            const email = emailInput.value.trim();
            const phone = phoneInput.value.trim();
            const address = addressInput.value.trim();
            const flightId = flightSelect.value;
            const ticketClass = classSelect.value;

            const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
            const phoneRegex = /^\d{10}$/;
            // Relaxed validations for testing
            const isValid = name.length >= 1 && // Changed from >= 3
                           age > 0 &&
                           gender &&
                           emailRegex.test(email) &&
                           phone.length >= 1 && // Changed from phoneRegex
                           address.length >= 1 && // Changed from > 5
                           flightId &&
                           ticketClass;

            // Debug each condition
            console.log("Validation:", {
                name: name.length >= 1,
                age: age > 0,
                gender: !!gender,
                email: emailRegex.test(email),
                phone: phone.length >= 1,
                address: address.length >= 1,
                flightId: !!flightId,
                ticketClass: !!ticketClass,
                isValid
            });

            let finalPrice = 0;
            if (flightId && ticketClass) {
                const selectedFlight = flightSelect.selectedOptions[0];
                const basePrice = selectedFlight ? parseFloat(selectedFlight.getAttribute("data-price")) || 0 : 0;
                const priceMultipliers = { 'Economy': 1.0, 'Business': 1.5, 'First': 2.0 };
                finalPrice = basePrice * (priceMultipliers[ticketClass] || 1.0);
            }

            submitBtn.disabled = !isValid;
            submitBtn.style.background = isValid ? "linear-gradient(90deg, #ff6f61, #ffafbd)" : "grey";
            priceDisplay.textContent = finalPrice ? `Price: Rs. ${finalPrice.toFixed(2)}` : "Price: Select a flight and class";
        };

        nameInput.addEventListener("input", validateForm);
        ageInput.addEventListener("input", validateForm);
        genderSelect.addEventListener("change", validateForm);
        emailInput.addEventListener("input", validateForm);
        phoneInput.addEventListener("input", validateForm);
        addressInput.addEventListener("input", validateForm);
        flightSelect.addEventListener("change", validateForm);
        classSelect.addEventListener("change", validateForm);

        form.addEventListener("submit", (e) => {
            console.log("Form submit attempted");
            const name = nameInput.value;
            const flight = flightSelect.selectedOptions[0]?.text || "Unknown";
            const ticketClass = classSelect.value;
            const price = priceDisplay.textContent;
            if (!confirm(`Confirm booking for ${name} on ${flight} (${ticketClass}) for ${price}?`)) {
                e.preventDefault();
                console.log("Booking cancelled");
            } else {
                console.log("Booking confirmed");
            }
        });

        submitBtn.addEventListener("click", () => {
            console.log("Book button clicked");
        });

        validateForm();
    } else {
        console.error("Form not found");
    }
});