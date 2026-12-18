
import time
import json
from urllib.request import urlopen
from urllib.error import URLError, HTTPError

from sense_hat import SenseHat

sense = SenseHat()

API_URL = "http://127.0.0.1:5000"

UPDATE_INTERVAL = 5

# Couleurs
BLACK = (0, 0, 0)
ORANGE = (255, 120, 20)
BLUE = (30, 120, 255)
PURPLE = (180, 60, 255)
GREEN = (30, 220, 80)
YELLOW = (255, 200, 0)
RED = (255, 0, 0)
WHITE = (255, 255, 255)
GREY = (40, 40, 40)

# Navigation
current_screen = 0

# Sous-pages manuelles
pressure_index = 0
feedback_index = 0

# Données
last_sensor_data = None
last_feedback_data = None

last_sensor_update = 0
last_feedback_update = 0

sensor_connected = False
feedback_connected = False

# Chiffres 3x5
DIGITS = {
    "0": ["111", "101", "101", "101", "111"],
    "1": ["010", "110", "010", "010", "111"],
    "2": ["111", "001", "111", "100", "111"],
    "3": ["111", "001", "111", "001", "111"],
    "4": ["101", "101", "111", "001", "001"],
    "5": ["111", "100", "111", "001", "111"],
    "6": ["111", "100", "111", "101", "111"],
    "7": ["111", "001", "001", "001", "001"],
    "8": ["111", "101", "111", "101", "111"],
    "9": ["111", "101", "111", "001", "111"],
    "-": ["000", "000", "111", "000", "000"]
}

# Icônes de la première ligne
ICONS = {
    "temperature": [(3, 0), (3, 1), (2, 1), (4, 1)],
    "humidity": [(3, 0), (2, 1), (4, 1), (2, 2), (3, 3), (4, 2)],
    "pressure": [(1, 2), (2, 1), (3, 0), (4, 1), (5, 2)],
    "comfort": [(2, 1), (4, 1), (2, 2), (4, 2)],
    "feedback": [(2, 1), (4, 1), (1, 2), (5, 2), (2, 3), (4, 3), (3, 4)]
}

HAPPY = [
    "00000000",
    "01100110",
    "01100110",
    "00000000",
    "10000001",
    "01000010",
    "00111100",
    "00000000"
]

NEUTRAL = [
    "00000000",
    "01100110",
    "01100110",
    "00000000",
    "00000000",
    "01111110",
    "00000000",
    "00000000"
]

SAD = [
    "00000000",
    "01100110",
    "01100110",
    "00000000",
    "00111100",
    "01000010",
    "10000001",
    "00000000"
]


def get_api_data(endpoint):
    try:
        with urlopen(API_URL + endpoint, timeout=2) as response:
            return json.loads(response.read().decode("utf-8"))

    except (URLError, HTTPError, TimeoutError, ValueError, OSError):
        return None


def update_sensor_data():
    global last_sensor_data
    global last_sensor_update, sensor_connected

    now = time.time()

    if now - last_sensor_update >= UPDATE_INTERVAL:
        data = get_api_data("/api/sensors")

        required = ("temperature", "humidity", "pressure", "comfort")

        if isinstance(data, dict) and all(key in data for key in required):
            last_sensor_data = data
            sensor_connected = True
        else:
            sensor_connected = False

        last_sensor_update = now

    return last_sensor_data


def update_feedback_data():
    global last_feedback_data
    global last_feedback_update, feedback_connected

    now = time.time()

    if now - last_feedback_update >= UPDATE_INTERVAL:
        data = get_api_data("/api/feedback")

        if isinstance(data, dict):
            last_feedback_data = data
            feedback_connected = True
        else:
            feedback_connected = False

        last_feedback_update = now

    return last_feedback_data


def draw_icon(name, color):
    pixels = [BLACK] * 64

    for x, y in ICONS[name]:
        pixels[y * 8 + x] = color

    sense.set_pixels(pixels)


def draw_number(value, color, icon):
    pixels = [BLACK] * 64

    # Icône en haut
    for x, y in ICONS[icon]:
        pixels[y * 8 + x] = color

    # Préparation du nombre
    try:
        number = int(round(float(value)))

        if number < 0:
            text = "-" + str(abs(number) % 10)
        else:
            text = str(number).zfill(2)[-2:]

    except (ValueError, TypeError):
        text = "--"

    # Chiffres centrés
    for digit_index, digit in enumerate(text):
        pattern = DIGITS.get(digit, DIGITS["-"])
        start_x = 1 + digit_index * 4
        start_y = 2

        for y, line in enumerate(pattern):
            for x, pixel in enumerate(line):
                if pixel == "1":
                    px = start_x + x
                    py = start_y + y

                    if py < 7:
                        pixels[py * 8 + px] = color

    sense.set_pixels(pixels)


def draw_smiley(pattern, color):
    pixels = []

    for line in pattern:
        for pixel in line:
            pixels.append(color if pixel == "1" else BLACK)

    sense.set_pixels(pixels)


def draw_comfort(value):
    try:
        score = float(value)
    except (ValueError, TypeError):
        draw_number(None, WHITE, "comfort")
        return

    if score >= 70:
        draw_smiley(HAPPY, GREEN)
    elif score >= 40:
        draw_smiley(NEUTRAL, YELLOW)
    else:
        draw_smiley(SAD, ORANGE)


def draw_page_indicator():
    pixels = sense.get_pixels()

    # Cinq points pour les cinq pages
    for x in range(5):
        pixels[56 + x] = WHITE if x == current_screen else GREY

    # État de connexion
    if current_screen == 4:
        connected = feedback_connected
    else:
        connected = sensor_connected

    pixels[63] = GREEN if connected else RED

    sense.set_pixels(pixels)


def draw_page_indicator():
    pixels = sense.get_pixels()

    for x in range(5):
        if x == current_screen:
            pixels[56 + x] = WHITE
        else:
            pixels[56 + x] = (70, 70, 70)

    sense.set_pixels(pixels)


def show_screen():
    data = update_sensor_data()

    if current_screen == 0:
        if data is not None:
            draw_number(data["temperature"], ORANGE, "temperature")
        else:
            draw_number(None, WHITE, "temperature")
        draw_page_indicator()

    elif current_screen == 1:
        if data is not None:
            draw_number(data["humidity"], BLUE, "humidity")
        else:
            draw_number(None, WHITE, "humidity")
        draw_page_indicator()

    elif current_screen == 2:
        if data is not None:
            pressure = int(round(float(data["pressure"])))

            # Pression affichée en deux parties.
            parts = [pressure // 100, pressure % 100]

            draw_number(parts[pressure_index], PURPLE, "pressure")
        else:
            draw_number(None, WHITE, "pressure")
        draw_page_indicator()

    elif current_screen == 3:
        if data is not None:
            draw_comfort(data["comfort"])
        else:
            draw_number(None, WHITE, "comfort")

        draw_page_indicator()

    elif current_screen == 4:
        feedback = update_feedback_data()

        categories = [
            ("comfortable", GREEN),
            ("hot", ORANGE),
            ("cold", BLUE)
        ]

        if feedback is not None:
            category, color = categories[feedback_index]
            draw_number(feedback.get(category, 0), color, "feedback")
        else:
            draw_number(None, WHITE, "feedback")

        draw_page_indicator()


def handle_joystick(event):
    global current_screen
    global pressure_index, feedback_index

    if event.action != "pressed":
        return

    if event.direction == "right":
        current_screen = (current_screen + 1) % 5

    elif event.direction == "left":
        current_screen = (current_screen - 1) % 5

    elif event.direction == "middle":
        current_screen = 0

    elif event.direction == "up":
        if current_screen == 2:
            pressure_index = (pressure_index + 1) % 2

        elif current_screen == 4:
            feedback_index = (feedback_index + 1) % 3

    elif event.direction == "down":
        if current_screen == 2:
            pressure_index = (pressure_index - 1) % 2

        elif current_screen == 4:
            feedback_index = (feedback_index - 1) % 3

    else:
        return

    show_screen()


def main():
    sense.clear()

    show_screen()
    last_refresh = time.time()

    while True:
        events = sense.stick.get_events()

        for event in events:
            handle_joystick(event)

        # Actualisation des données sans changer de page
        if time.time() - last_refresh >= 1:
            show_screen()
            last_refresh = time.time()

        time.sleep(0.1)


if __name__ == "__main__":
    try:
        main()

    except KeyboardInterrupt:
        sense.clear()
        print("Affichage arrêté.")

    except Exception as error:
        sense.clear()
        print("Erreur :", error)
