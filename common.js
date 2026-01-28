// Fade-in animation for tables
document.addEventListener("DOMContentLoaded", () => {
    const tables = document.querySelectorAll("table");
    tables.forEach(table => {
        table.style.opacity = 0;
        setTimeout(() => {
            table.style.transition = "opacity 1s ease-in";
            table.style.opacity = 1;
        }, 100);
    });
});

// Flash message auto-dismiss
setTimeout(() => {
    const flashMessages = document.querySelectorAll(".flash-messages p");
    flashMessages.forEach(msg => msg.style.display = "none");
}, 5000);