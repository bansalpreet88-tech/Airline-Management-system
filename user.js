document.addEventListener("DOMContentLoaded", () => {
    document.getElementById("refresh-status")?.addEventListener("click", () => {
        fetch("/flight_status")
            .then(response => response.json())
            .then(data => {
                const tbody = document.querySelector("#flight-status-table tbody");
                tbody.innerHTML = "";
                data.forEach(flight => {
                    const row = document.createElement("tr");
                    row.innerHTML = `
                        <td>${flight[0]}</td>
                        <td>${flight[1]}</td>
                        <td>${flight[2]}</td>
                        <td>${flight[3]}</td>
                        <td class="flight-status-${flight[4].toLowerCase()}">${flight[4]}</td>
                    `;
                    tbody.appendChild(row);
                });
            })
            .catch(error => console.error("Error refreshing status:", error));
    });
});