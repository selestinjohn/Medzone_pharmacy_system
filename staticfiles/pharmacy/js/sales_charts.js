document.addEventListener("DOMContentLoaded", function () {
    const ctx = document.getElementById("salesChart").getContext("2d");

    new Chart(ctx, {
        type: "line",
        data: {
            labels: ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
            datasets: [{
                label: "Weekly Sales",
                data: [120, 150, 180, 200, 170, 220, 250],
                borderColor: "teal",
                backgroundColor: "rgba(0, 128, 128, 0.2)",
                tension: 0.4,
                fill: true,
                pointBackgroundColor: "teal"
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { position: "top" },
                title: {
                    display: true,
                    text: "Weekly Sales Overview",
                    font: { size: 18 }
                }
            }
        }
    });
});
