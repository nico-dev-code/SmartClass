import random


# =========================
# CONFIGURATION
# =========================

SIMULATION_MODE = True

sense = None

if not SIMULATION_MODE:

    from sense_hat import SenseHat

    sense = SenseHat()


# =========================
# COMFORT SCORE
# =========================

def calculate_comfort(temperature, humidity):

    score = 100

    if temperature < 19:
        score -= (19 - temperature) * 10

    if temperature > 23:
        score -= (temperature - 23) * 10

    if humidity < 40:
        score -= (40 - humidity) * 2

    if humidity > 60:
        score -= (humidity - 60) * 2

    return max(0, round(score))


# =========================
# SIMULATED SENSORS
# =========================

def get_simulated_data():

    temperature = round(random.uniform(18, 26), 1)
    humidity = round(random.uniform(35, 70), 1)
    pressure = round(random.uniform(1000, 1025), 1)

    return temperature, humidity, pressure


# =========================
# REAL SENSORS
# =========================

def get_real_data():

    temperature = round(sense.get_temperature(), 1)
    humidity = round(sense.get_humidity(), 1)
    pressure = round(sense.get_pressure(), 1)

    return temperature, humidity, pressure


# =========================
# LED MATRIX
# =========================

def update_leds(comfort):

    if SIMULATION_MODE:
        return

    if comfort >= 80:

        color = (0, 255, 0)

    elif comfort >= 50:

        color = (255, 165, 0)

    else:

        color = (255, 0, 0)

    sense.clear(color)


# =========================
# SENSOR DATA
# =========================

def get_sensor_data():

    if SIMULATION_MODE:

        temperature, humidity, pressure = get_simulated_data()

    else:

        temperature, humidity, pressure = get_real_data()

    comfort = calculate_comfort(temperature, humidity)

    update_leds(comfort)

    return {
        "temperature": temperature,
        "humidity": humidity,
        "pressure": pressure,
        "comfort": comfort,
        "simulation": SIMULATION_MODE
    }


# =========================
# DIRECT EXECUTION
# =========================

if __name__ == "__main__":

    data = get_sensor_data()

    print(data)