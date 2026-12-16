
import time
import json
from urllib.request import urlopen
from urllib.error import URLError, HTTPError

from sense_hat import SenseHat

sense = SenseHat()

API_URL = "http://127.0.0.1:5000"

current_screen = 0

last_sensor_data = None
last_feedback_data = None

last_sensor_update = 0
last_feedback_update = 0

sensor_connected = False
feedback_connected = False

pressure_index = 0
feedback_index = 0

last_pressure_animation = 0
last_feedback_animation = 0

BLACK = (0, 0, 0)
ORANGE = (255, 120, 20)
BLUE = (30, 120, 255)
PURPLE = (180, 60, 255)
GREEN = (30, 220, 80)
YELLOW = (255, 200, 0)
RED = (255, 0, 0)
WHITE = (255, 255, 255)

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
    "9": ["111", "101", "111", "001", "111"]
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
    global last_sensor_data, last_sensor_update, sensor_connected

    if time.time() - last_sensor_update >= 5:
        data = get_api_data("/api/sensors")

        if data is not None:
            last_sensor_data = data
            sensor_connected = True
        else:
            sensor_connected = False

        last_sensor_update = time.time()

    return last_sensor_data


def update_feedback_data():
    global last_feedback_data, last_feedback_update, feedback_connected

    if time.time() - last_feedback_update >= 5:
        data = get_api_data("/api/feedback")

        if data is not None:
            last_feedback_data = data
            feedback_connected = True
        else:
            feedback_connected = False

        last_feedback_update = time.time()

    return last_feedback_data


def draw_number(value, color):
    text = str(int(round(float(value))))[-2:].zfill(2)
    pixels = [BLACK] * 64

    for digit_index, digit in enumerate(text):
        pattern = DIGITS.get(digit, DIGITS["0"])
        start_x = 1 + digit_index * 4
        start_y = 1

        for y, line in enumerate(pattern):
            for x, pixel in enumerate(line):
                if pixel == "1":
                    px = start_x + x
                    py = start_y + y

                    if px < 8 and py < 8:
                        pixels[py * 8 + px] = color

    sense.set_pixels(pixels)


def draw_smiley(pattern, color):
    pixels = []

    for line in pattern:
        for pixel in line:
            pixels.append(color if pixel == "1" else BLACK)

    sense.set_pixels(pixels)


def draw_comfort(value):
    score = float(value)

    if score >= 70:
        draw_smiley(HAPPY, GREEN)
    elif score >= 40:
        draw_smiley(NEUTRAL, YELLOW)
    else:
        draw_smiley(SAD, RED)


def draw_page_indicator():
    pixels = sense.get_pixels()

    for x in range(5):
        pixels[56 + x] = WHITE if x == current_screen else (50, 50, 50)

    connected = sensor_connected

    if current_screen == 4:
        connected = feedback_connected

    pixels[63] = GREEN if connected else RED

    sense.set_pixels(pixels)


def show_screen():
    global pressure_index, feedback_index
    global last_pressure_animation, last_feedback_animation

    data = update_sensor_data()

    if data is None:
        sense.clear(BLACK)
        draw_page_indicator()
        return

    if current_screen == 0:
        draw_number(data["temperature"], ORANGE)

    elif current_screen == 1:
        draw_number(data["humidity"], BLUE)

    elif current_screen == 2:
        pressure = int(round(float(data["pressure"])))
        parts = [pressure // 100, pressure % 100]

        if time.time() - last_pressure_animation >= 2:
            pressure_index = (pressure_index + 1) % 2
            last_pressure_animation = time.time()

        draw_number(parts[pressure_index], PURPLE)

    elif current_screen == 3:
        draw_comfort(data["comfort"])

    elif current_screen == 4:
        feedback = update_feedback_data()

        if feedback is None:
            sense.clear(BLACK)
            draw_page_indicator()
            return

        categories = [
            ("comfortable", GREEN),
            ("hot", ORANGE),
            ("cold", BLUE)
        ]

        if time.time() - last_feedback_animation >= 2:
            feedback_index = (feedback_index + 1) % 3
            last_feedback_animation = time.time()

        category, color = categories[feedback_index]
        draw_number(feedback.get(category, 0), color)

    draw_page_indicator()


def main():
    global current_screen

    sense.clear()
    show_screen()

    last_refresh = time.time()

    while True:
        events = sense.stick.get_events()

        for event in events:
            if event.action != "pressed":
                continue

            if event.direction == "right":
                current_screen = (current_screen + 1) % 5
                show_screen()
                last_refresh = time.time()

            elif event.direction == "left":
                current_screen = (current_screen - 1) % 5
                show_screen()
                last_refresh = time.time()

            elif event.direction == "middle":
                current_screen = 0
                show_screen()
                last_refresh = time.time()

        if time.time() - last_refresh >= 1:
            show_screen()
            last_refresh = time.time()

        time.sleep(0.1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sense.clear()
