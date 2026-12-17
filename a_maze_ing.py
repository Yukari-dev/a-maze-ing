from a_maze_ing import *
import faulthandler

faulthandler.enable()

if __name__ == "__main__":
    window: Window = Window()
    window.loop()
    window.destroy()
