from .mlx_renderer import Window

def main() -> None:
    window: Window = Window()
    window.loop()
    window.destroy()
