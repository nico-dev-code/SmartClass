from flask import Flask, render_template, jsonify, request

from threading import Thread
from time import sleep

from database import (
    init_database,
    save_measurement,
    get_latest_measurement,
    get_measurements,
    save_feedback,
    get_feedback_statistics
)

from sensors import (
    get_sensor_data,
    SIMULATION_MODE
)


app = Flask(__name__)

init_database()

MEASUREMENT_INTERVAL = 5


# =========================
# AUTOMATIC DATA COLLECTION
# =========================

def collect_measurements():

    while True:

        try:

            data = get_sensor_data()

            save_measurement(
                data["temperature"],
                data["humidity"],
                data["pressure"],
                data["comfort"]
            )

        except Exception as error:

            app.logger.error(
                "Sensor collection error: %s", error
            )

        sleep(MEASUREMENT_INTERVAL)


# =========================
# WEB PAGES
# =========================

@app.route("/")
def index():

    return render_template("index.html")


@app.route("/history")
def history():

    return render_template("history.html")


@app.route("/feedback")
def feedback():

    return render_template("feedback.html")


@app.route("/about")
def about():

    return render_template("about.html")


# =========================
# SENSORS API
# =========================

@app.route("/api/sensors", methods=["GET"])
def api_sensors():

    measurement = get_latest_measurement()

    if measurement is None:

        return jsonify({
            "error": "No measurement available"
        }), 503

    measurement["simulation"] = SIMULATION_MODE

    return jsonify(measurement)


# =========================
# HISTORY API
# =========================

@app.route("/api/history", methods=["GET"])
def api_history():

    days = request.args.get(
        "days",
        default=1,
        type=int
    )

    if days not in (1, 7, 30):

        return jsonify({
            "error": "Invalid period"
        }), 400

    measurements = get_measurements(days)

    return jsonify(measurements)


# =========================
# FEEDBACK API
# =========================

@app.route("/api/feedback", methods=["GET"])
def api_feedback():

    statistics = get_feedback_statistics()

    total = sum(statistics.values())

    satisfaction = 0

    if total > 0:

        satisfaction = round(
            statistics["comfortable"] / total * 100
        )

    return jsonify({
        "cold": statistics["cold"],
        "comfortable": statistics["comfortable"],
        "hot": statistics["hot"],
        "total": total,
        "satisfaction": satisfaction
    })


@app.route("/api/feedback", methods=["POST"])
def api_submit_feedback():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "error": "Invalid request"
        }), 400

    vote = data.get("vote")

    if vote not in ("cold", "comfortable", "hot"):

        return jsonify({
            "error": "Invalid vote"
        }), 400

    save_feedback(vote)

    return jsonify({
        "success": True,
        "message": "Thank you for your feedback!"
    }), 201


# =========================
# APPLICATION START
# =========================

if __name__ == "__main__":

    collector = Thread(
        target=collect_measurements,
        daemon=True
    )

    collector.start()

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False,
        use_reloader=False
    )