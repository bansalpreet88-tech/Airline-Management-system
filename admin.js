// Real-time form validation for Add Employee
document.addEventListener("DOMContentLoaded", () => {
    const addEmployeeForm = document.getElementById("add-employee-form");
    if (addEmployeeForm) {
        const submitBtn = addEmployeeForm.querySelector("input[type='submit']");
        
        addEmployeeForm.addEventListener("input", () => {
            const empId = addEmployeeForm.querySelector("input[name='emp_id']").value;
            const name = addEmployeeForm.querySelector("input[name='name']").value;
            const email = addEmployeeForm.querySelector("input[name='email']").value;
            const phone = addEmployeeForm.querySelector("input[name='phone_no']").value;
            const salary = addEmployeeForm.querySelector("input[name='salary']").value;

            const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
            const allFilled = empId && name && email && phone && salary;
            const valid = allFilled && emailRegex.test(email) && !isNaN(salary) && salary > 0;

            submitBtn.disabled = !valid;
            submitBtn.style.background = valid ? "linear-gradient(90deg, #ff6f61, #ffafbd)" : "grey";
        });

        // Ensure form submits
        addEmployeeForm.addEventListener("submit", (e) => {
            console.log("Add Employee form submitted");
        });
    }

    const assignCrewForm = document.getElementById("assign-crew-form");
    if (assignCrewForm) {
        const submitBtn = assignCrewForm.querySelector("input[type='submit']");
        
        assignCrewForm.addEventListener("input", () => {
            const flightId = assignCrewForm.querySelector("input[name='flight_id']").value;
            const empId = assignCrewForm.querySelector("input[name='emp_id']").value;

            const valid = flightId && empId;
            submitBtn.disabled = !valid;
            submitBtn.style.background = valid ? "linear-gradient(90deg, #ff6f61, #ffafbd)" : "grey";
        });

        // Ensure form submits
        assignCrewForm.addEventListener("submit", (e) => {
            console.log("Assign Crew form submitted");
        });
    }
});