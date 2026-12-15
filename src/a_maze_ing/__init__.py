import os
from mlx import Mlx
from .window_manager import Window

WIDTH = 1920
HEIGHT = 1080

def main() -> None:
    window: Window = Window(WIDTH, HEIGHT, "a-maze-ing")

    window.loop()

    window.destroy()
