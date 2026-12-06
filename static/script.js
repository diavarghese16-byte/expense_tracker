// Display today's date in the dashboard header.
const todayLabel = document.getElementById("today-label");
if (todayLabel) {
    todayLabel.textContent = new Intl.DateTimeFormat("en-IN", {
        day: "numeric",
        month: "short",
        year: "numeric"
    }).format(new Date());
}

// Default the new transaction date to today.
const dateInput = document.getElementById("transaction-date");
if (dateInput && !dateInput.value) {
    const now = new Date();
    const localDate = new Date(now.getTime() - now.getTimezoneOffset() * 60000)
        .toISOString().slice(0, 10);
    dateInput.value = localDate;
}
// Set the width of spending breakdown bars
document.querySelectorAll(".bar-fill[data-width]").forEach(bar => {
    const width = Number(bar.dataset.width);

    bar.style.width = `${Math.max(0, Math.min(100, width))}%`;
});
