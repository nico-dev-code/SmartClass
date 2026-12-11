
/* =========================
   INITIALIZATION
========================= */

document.addEventListener("DOMContentLoaded", function () {

    initDashboard();
    initHistory();
    initFeedback();

});


/* =========================
   COMMON FUNCTIONS
========================= */

async function apiRequest(url, options = {}) {

    const response = await fetch(url, {
        cache: "no-store",
        ...options
    });

    if (!response.ok) {
        throw new Error("HTTP error: " + response.status);
    }

    return await response.json();
}


function setText(id, text) {

    const element = document.getElementById(id);

    if (element) {
        element.textContent = text;
    }
}


function parseDate(date) {

    // SQLite stores dates in UTC
    return new Date(date.replace(" ", "T") + "Z");
}


function getComfortStatus(score) {

    if (score >= 80) {
        return {
            text: "Excellent",
            color: "success"
        };
    }

    if (score >= 50) {
        return {
            text: "Moderate",
            color: "warning"
        };
    }

    return {
        text: "Poor",
        color: "danger"
    };
}


function setStatus(id, text, color) {

    const element = document.getElementById(id);

    if (element) {

        element.textContent = text;
        element.className = "sensor-status " + color;
    }
}


function setRecommendation(id, text, color) {

    const element = document.getElementById(id);

    if (element) {

        element.textContent = text;
        element.className = color;
    }
}


/* =========================
   CHARTS
========================= */

function createChart(id, label, color, backgroundColor) {

    const canvas = document.getElementById(id);

    if (!canvas || typeof Chart === "undefined") {
        return null;
    }

    return new Chart(canvas, {

        type: "line",

        data: {
            labels: [],
            datasets: [{
                label: label,
                data: [],
                borderColor: color,
                backgroundColor: backgroundColor,
                borderWidth: 2,
                fill: true,
                tension: 0.3,
                pointRadius: 3
            }]
        },

        options: {

            responsive: true,
            maintainAspectRatio: false,

            plugins: {
                legend: {
                    display: false
                }
            },

            scales: {

                x: {
                    grid: {
                        display: false
                    },

                    ticks: {
                        maxTicksLimit: 6
                    }
                },

                y: {
                    beginAtZero: false
                }
            }
        }
    });
}


function updateChart(chart, time, value) {

    if (!chart) {
        return;
    }

    chart.data.labels.push(time);
    chart.data.datasets[0].data.push(value);

    if (chart.data.labels.length > 20) {

        chart.data.labels.shift();
        chart.data.datasets[0].data.shift();
    }

    chart.update();
}


/* =========================
   DASHBOARD
========================= */

function initDashboard() {

    const temperature = document.getElementById("temperature");

    if (!temperature) {
        return;
    }

    let lastMeasurementId = null;

    const temperatureChart = createChart(
        "temperatureChart",
        "Temperature (°C)",
        "#e67e22",
        "rgba(230, 126, 34, 0.1)"
    );

    const humidityChart = createChart(
        "humidityChart",
        "Humidity (%)",
        "#3498db",
        "rgba(52, 152, 219, 0.1)"
    );


    async function updateSensors() {

        try {

            const data = await apiRequest("/api/sensors");

            setText(
                "temperature",
                data.temperature.toFixed(1) + " °C"
            );

            setText(
                "humidity",
                data.humidity.toFixed(1) + " %"
            );

            setText(
                "pressure",
                data.pressure.toFixed(0) + " hPa"
            );

            setText(
                "comfort",
                data.comfort + "/100"
            );

            setText(
                "deviceStatus",
                data.simulation
                    ? "Simulation mode"
                    : "Sense HAT connected"
            );

            updateTemperature(data.temperature);
            updateHumidity(data.humidity);
            updateComfort(data.comfort);

            // Avoid adding the same measurement twice

            if (data.id !== lastMeasurementId) {

                const time = parseDate(data.created_at)
                    .toLocaleTimeString("en-GB");

                updateChart(
                    temperatureChart,
                    time,
                    data.temperature
                );

                updateChart(
                    humidityChart,
                    time,
                    data.humidity
                );

                lastMeasurementId = data.id;
            }

        } catch (error) {

            console.error("Sensor error:", error);

            setText("deviceStatus", "Connection lost");

        } finally {

            setTimeout(updateSensors, 5000);
        }
    }

    updateSensors();
}


function updateTemperature(temp) {

    if (temp < 19) {

        setStatus(
            "temperature-status",
            "Too cold",
            "warning"
        );

        setRecommendation(
            "temperature-recommendation",
            "The classroom is too cold. Check the heating system.",
            "warning"
        );

    } else if (temp > 23) {

        setStatus(
            "temperature-status",
            "Too hot",
            "warning"
        );

        setRecommendation(
            "temperature-recommendation",
            "The classroom is too warm. Consider reducing heating or using shading.",
            "warning"
        );

    } else {

        setStatus(
            "temperature-status",
            "Optimal",
            "success"
        );

        setRecommendation(
            "temperature-recommendation",
            "The classroom temperature is comfortable.",
            "success"
        );
    }
}


function updateHumidity(humidity) {

    if (humidity < 40) {

        setStatus(
            "humidity-status",
            "Too dry",
            "warning"
        );

        setRecommendation(
            "humidity-recommendation",
            "The humidity level is too low.",
            "warning"
        );

    } else if (humidity > 60) {

        setStatus(
            "humidity-status",
            "Too humid",
            "warning"
        );

        setRecommendation(
            "humidity-recommendation",
            "The humidity level is too high. Check ventilation.",
            "warning"
        );

    } else {

        setStatus(
            "humidity-status",
            "Optimal",
            "success"
        );

        setRecommendation(
            "humidity-recommendation",
            "Humidity is within the target range.",
            "success"
        );
    }
}


function updateComfort(score) {

    const status = getComfortStatus(score);

    setStatus(
        "comfort-status",
        status.text,
        status.color
    );

    document.getElementById("comfort").className =
        "sensor-value " + status.color;
}


/* =========================
   HISTORY
========================= */

function initHistory() {

    const historyBody = document.getElementById("historyBody");

    if (!historyBody) {
        return;
    }

    let measurements = [];
    let requestId = 0;

    const buttons = document.querySelectorAll(".filter-button");
    const exportButton = document.getElementById("exportCSV");


    async function loadHistory(days) {

        const currentRequest = ++requestId;

        exportButton.disabled = true;

        setText("historyCount", "Loading measurements...");

        try {

            const data = await apiRequest(
                "/api/history?days=" + days
            );

            if (currentRequest !== requestId) {
                return;
            }

            measurements = data;

            displayHistory();
            updateStatistics();

        } catch (error) {

            if (currentRequest !== requestId) {
                return;
            }

            console.error("History error:", error);

            measurements = [];
            historyBody.innerHTML = "";

            updateStatistics();

            setText(
                "historyCount",
                "Unable to load measurements."
            );

        } finally {

            if (currentRequest === requestId) {
                exportButton.disabled = measurements.length === 0;
            }
        }
    }


    function displayHistory() {

        historyBody.innerHTML = "";

        const fragment = document.createDocumentFragment();

        // Display only the latest 200 measurements

        measurements.slice(0, 200).forEach(function (data) {

            const date = parseDate(data.created_at);

            const status = getComfortStatus(data.comfort);

            const row = document.createElement("tr");

            row.innerHTML = `
                <td>${date.toLocaleDateString("en-GB")}</td>
                <td>${date.toLocaleTimeString("en-GB")}</td>
                <td>${data.temperature.toFixed(1)} °C</td>
                <td>${data.humidity.toFixed(1)} %</td>
                <td>${data.pressure.toFixed(0)} hPa</td>
                <td class="${status.color}">
                    ${data.comfort}/100
                </td>
            `;

            fragment.appendChild(row);
        });

        historyBody.appendChild(fragment);

        setText(
            "historyCount",
            "Showing " +
            Math.min(measurements.length, 200) +
            " of " +
            measurements.length +
            " measurements"
        );
    }


    function updateStatistics() {

        if (measurements.length === 0) {

            setText("averageTemperature", "-- °C");
            setText("minTemperature", "-- °C");
            setText("maxTemperature", "-- °C");
            setText("averageHumidity", "-- %");

            return;
        }

        let totalTemp = 0;
        let totalHumidity = 0;

        let minTemp = Infinity;
        let maxTemp = -Infinity;

        measurements.forEach(function (data) {

            totalTemp += data.temperature;
            totalHumidity += data.humidity;

            minTemp = Math.min(minTemp, data.temperature);
            maxTemp = Math.max(maxTemp, data.temperature);
        });

        setText(
            "averageTemperature",
            (totalTemp / measurements.length).toFixed(1) + " °C"
        );

        setText(
            "minTemperature",
            minTemp.toFixed(1) + " °C"
        );

        setText(
            "maxTemperature",
            maxTemp.toFixed(1) + " °C"
        );

        setText(
            "averageHumidity",
            (totalHumidity / measurements.length).toFixed(1) + " %"
        );
    }


    // Period filters

    buttons.forEach(function (button) {

        button.addEventListener("click", function () {

            buttons.forEach(function (btn) {
                btn.classList.remove("active");
            });

            button.classList.add("active");

            loadHistory(Number(button.dataset.period));
        });
    });


    // CSV export

    exportButton.addEventListener("click", function () {

        let csv = "Date;Time;Temperature;Humidity;Pressure;Comfort\n";

        measurements.forEach(function (data) {

            const date = parseDate(data.created_at);

            csv += [

                date.toLocaleDateString("en-GB"),
                date.toLocaleTimeString("en-GB"),
                data.temperature,
                data.humidity,
                data.pressure,
                data.comfort

            ].join(";") + "\n";
        });

        const blob = new Blob(
            ["\uFEFF" + csv],
            { type: "text/csv;charset=utf-8;" }
        );

        const url = URL.createObjectURL(blob);

        const link = document.createElement("a");

        link.href = url;
        link.download = "smartclass-history.csv";

        document.body.appendChild(link);

        link.click();
        link.remove();

        setTimeout(() => URL.revokeObjectURL(url), 1000);
    });


    loadHistory(1);
}


/* =========================
   FEEDBACK
========================= */

function initFeedback() {

    const submitButton = document.getElementById("submitFeedback");

    if (!submitButton) {
        return;
    }

    const options = document.querySelectorAll(".feedback-option");

    let selectedVote = null;
    let submitting = false;
    let feedbackChart = null;

    const canvas = document.getElementById("feedbackChart");


    // Create feedback chart

    if (canvas && typeof Chart !== "undefined") {

        feedbackChart = new Chart(canvas, {

            type: "doughnut",

            data: {

                labels: [
                    "Too cold",
                    "Comfortable",
                    "Too hot"
                ],

                datasets: [{
                    data: [0, 0, 0],

                    backgroundColor: [
                        "#3498db",
                        "#27845b",
                        "#e67e22"
                    ],

                    borderWidth: 0,
                    hoverOffset: 8
                }]
            },

            options: {

                responsive: true,
                maintainAspectRatio: false,
                cutout: "70%",

                plugins: {
                    legend: {
                        position: "bottom"
                    }
                }
            }
        });
    }


    // Retrieve statistics from Flask

    async function loadFeedback() {

        try {

            const data = await apiRequest("/api/feedback");

            setText(
                "totalResponses",
                data.total
            );

            setText(
                "satisfaction",
                data.total === 0
                    ? "--"
                    : data.satisfaction + "%"
            );

            if (feedbackChart) {

                feedbackChart.data.datasets[0].data = [
                    data.cold,
                    data.comfortable,
                    data.hot
                ];

                feedbackChart.update();
            }

        } catch (error) {

            console.error("Feedback error:", error);

            setText("totalResponses", "--");
            setText("satisfaction", "--");
        }
    }


    // Select an option

    options.forEach(function (option) {

        option.addEventListener("click", function () {

            if (submitting) {
                return;
            }

            options.forEach(function (btn) {
                btn.classList.remove("selected");
            });

            option.classList.add("selected");

            selectedVote = option.dataset.vote;

            submitButton.disabled = false;

            setText("feedbackMessage", "");
        });
    });


    // Send feedback to Flask

    submitButton.addEventListener("click", async function () {

        if (!selectedVote || submitting) {
            return;
        }

        submitting = true;
        submitButton.disabled = true;

        try {

            await apiRequest("/api/feedback", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    vote: selectedVote
                })
            });

            setText(
                "feedbackMessage",
                "Thank you for your feedback!"
            );

            options.forEach(function (option) {
                option.classList.remove("selected");
            });

            selectedVote = null;

            await loadFeedback();

        } catch (error) {

            console.error("Submission error:", error);

            setText(
                "feedbackMessage",
                "Unable to submit feedback. Please try again."
            );

        } finally {

            submitting = false;
            submitButton.disabled = !selectedVote;
        }
    });


    // Automatically refresh feedback statistics

    async function refreshFeedback() {

        if (!submitting) {
            await loadFeedback();
        }

        setTimeout(refreshFeedback, 5000);
    }

    refreshFeedback();
}
    