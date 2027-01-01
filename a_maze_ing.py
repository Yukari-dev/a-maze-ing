"""Entry point of the A-Maze-ing program."""

try:
    from a_maze_ing import Window
except ModuleNotFoundError as e:
    print(e)
    exit(0)


def main():
    """Open the maze window, run it and clean up."""
    window = Window()
    window.loop()
    window.destroy()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        exit(0)
