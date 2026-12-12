import threading
import time
from PIL import Image, ImageDraw
import pystray
import server
import os
import sys

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

def stop_server(icon):
    icon.stop()

def image_to_draw(image):
    draw = ImageDraw.Draw(image)
    return image

def main():
    running_server = server.Server()
    threading.Thread(target=running_server.run, daemon=True).start()

    menu = pystray.Menu(
        pystray.MenuItem(
            "Остановить сервер",
            stop_server,
            default=True,  # срабатывает по двойному клику на иконке
        ),
    )

    icon = pystray.Icon(
        "logicTestServer",
        image_to_draw(Image.open(resource_path("icon.png"))),
        "logicTestServer",
        menu,
    )
    icon.run()

if __name__ == "__main__":
    main()