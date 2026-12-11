
import time
import json
from urllib.request import urlopen
from urllib.error import URLError

from sense_hat import SenseHat

sense = SenseHat()

API_URL = "http://127.0.0.1:5000"

current_screen = 0

def get_api_data(endpoint):
    try:
        with urlopen(API_URL + endpoint, timeout=3) as response:
            return json.loads(response.read().decode("utf-8"))
    except (URLError, TimeoutError, ValueError):
        return None


def show_screen():
    global current_screen

    if current_screen == 4:
        data = get_api_data("/api/feedback")

        if data is None:
            sense.show_message("NO DATA")
            return

        message = f"OK:{data['comfortable']} HOT:{data['hot']} COLD:{data['cold']}"

    else:
        data = get_api_data("/api/sensors")

        if data is None:
            sense.show_message("NO DATA")
            return

        if current_screen == 0:
            message = f"T:{data['temperature']:.1f}C"

        elif current_screen == 1:
            message = f"H:{data['humidity']:.0f}%"

        elif current_screen == 2:
            message = f"P:{data['pressure']:.0f}hPa"

        else:
            message = f"SCORE:{data['comfort']}" 

    sense.show_message(message, scroll_speed=0.08)


def main():
    global current_screen

    sense.clear()
    sense.show_message("SMARTCLASS")

    show_screen()

    last_update = time.time()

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
