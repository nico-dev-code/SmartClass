
import time
import json
from urllib.request import urlopen
from urllib.error import URLError

from sense_hat import SenseHat

sense = SenseHat()

API_URL = "http://127.0.0.1:5000"

current_screen = 0
last_update = 0
last_data = None
last_data_update = 0
last_animation = 0
animation_index = 0

BLACK = (0, 0, 0)
ORANGE = (255, 120, 20)
BLUE = (30, 120, 255)
PURPLE = (180, 60, 255)
GREEN = (30, 220, 80)
YELLOW = (255, 200, 0)
RED = (255, 0, 0)
WHITE = (255, 255, 255)

# Chiffres dessinés sur 3 colonnes et 5 lignes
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


def get_api_data(endpoint):
    try:
        with urlopen(API_URL + endpoint, timeout=2) as response:
            return json.loads(response.read().decode("utf-8"))
    except (URLError, TimeoutError, ValueError):
        return None


def draw_number(value, color):
    """Affiche jusqu'à deux chiffres au centre de la matrice."""

    text = str(int(round(value)))[:2].zfill(2)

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
                    pixels[py * 8 + px] = color

    sense.set_pixels(pixels)


def get_sensor_data():
    global last_data, last_data_update

    if time.time() - last_data_update >= 5:
        data = get_api_data("/api/sensors")

        if data is not None:
            last_data = data
            last_data_update = time.time()

    return last_data


def draw_page_indicator():
    """Affiche la page actuelle sur la dernière ligne."""

    pixels = sense.get_pixels()

    for x in range(5):
        pixels[56 + x] = WHITE if x == current_screen else (50, 50, 50)

    sense.set_pixels(pixels)


def show_screen():
    global animation_index, last_animation

    data = get_sensor_data()

    if data is None:
        sense.clear(RED)
        return

    if current_screen == 0:
        draw_number(data["temperature"], ORANGE)

    elif current_screen == 1:
        draw_number(data["humidity"], BLUE)

    elif current_screen == 2:
        # La pression est affichée par groupes de deux chiffres.
        pressure = int(round(data["pressure"]))
        parts = [pressure // 100, pressure % 100]

        if time.time() - last_animation >= 2:
            animation_index = (animation_index + 1) % 2
            last_animation = time.time()

        draw_number(parts[animation_index], PURPLE)

    elif current_screen == 3:
        draw_number(data["comfort"], GREEN)

    elif current_screen == 4:
        feedback = get_api_data("/api/feedback")

        if feedback is None:
            sense.clear(RED)
            return

        categories = [
            ("comfortable", GREEN),
            ("hot", ORANGE),
            ("cold", BLUE)
        ]

        if time.time() - last_animation >= 2:
            animation_index = (animation_index + 1) % 3
            last_animation = time.time()

        category, color = categories[animation_index]
        draw_number(feedback[category], color)

    draw_page_indicator()


def main():
    global current_screen, last_update

    sense.clear()
    show_screen()

    while True:
        events = sense.stick.get_events()

        for event in events:
            if event.action != "pressed":
                continue

            if event.direction == "right":
                current_screen = (current_screen + 1) % 5
                show_screen()
                last_update = time.time()

            elif event.direction == "left":
                current_screen = (current_screen - 1) % 5
                show_screen()
                last_update = time.time()

            elif event.direction == "middle":
                current_screen = 0
                show_screen()
                last_update = time.time()

        if time.time() - last_update >= 5:
            show_screen()
            last_update = time.time()

        time.sleep(0.1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sense.clear()
