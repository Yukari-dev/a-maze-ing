*This project has been created as part of the 42 curriculum by maoulad, ibelkaid.*

# A-Maze-ing

## Description
A maze generator written in Python. It reads a configuration file, builds a maze containing a "42" pattern, writes it to a file in hexadecimal, and shows it in a MiniLibX window.

## Instructions
Requires Python 3.10+ and MLX. <TODO: how to get/install MLX>

```sh
make install
python3 a_maze_ing.py config.txt   # or: make run
make lint
```

| Key | Action |
|-----|--------|
| `1` | Regenerate the maze |
| `2` | Show / hide the shortest path |
| `3` | Change colors |
| `4` / `Esc` | Quit |
| `W` `A` `S` `D` | Move the player |

## Configuration file
One `KEY=VALUE` per line. Lines starting with `#` are ignored.

| Key | Required | Format | Example |
|-----|----------|--------|---------|
| `WIDTH` | yes | integer >= 1 | `WIDTH=20` |
| `HEIGHT` | yes | integer >= 1 | `HEIGHT=15` |
| `ENTRY` | yes | `x,y` | `ENTRY=0,0` |
| `EXIT` | yes | `x,y` | `EXIT=19,14` |
| `OUTPUT_FILE` | yes | file path | `OUTPUT_FILE=maze.txt` |
| `PERFECT` | yes | `True` / `False` | `PERFECT=True` |
| `SEED` | no | integer | `SEED=42` |

## Output file
One hex digit per cell, one row per line. Bits: North=1, East=2, South=4,
West=8 (set means closed). After an empty line: entry, exit, and the shortest
path as `N`, `E`, `S`, `W`.

## Algorithm
Generation uses an iterative recursive backtracker (depth-first search with a stack). With `PERFECT=False`, walls are then opened at dead ends to create loops. The shortest path is found with Dijkstra's algorithm.

**Why these algorithms:**
The iterative backtracker is simple to understand and implement, and fast. It connects each new cell to the maze exactly once, so every open cell is reachable and there are no loops, which makes a perfect maze. Being iterative, it also avoids Python's recursion limit. For `PERFECT=False`, we then open extra walls at dead ends to create loops.
Dijkstra was chosen because it guarantees the shortest path. Dijkstra would additionally handle weighted cells.

## Reusable module: `mazegen`
<TODO: make the example match your constructor and method names>

```python
from mazegen import MazeGenerator

maze = MazeGenerator(width=20, height=15, seed=42,
                     entry=(0, 0), exit=(19, 14))
grid = maze.create_perfect_maze()        # grid[y][x] is a wall bitmask
maze.create_imperfect_maze(grid)         # optional: add loops
path = maze.path_find_dijkstra(grid, (0, 0), (19, 14))  # list of (x, y)
```



Build the package:

```sh
python3 -m venv venv && . venv/bin/activate
pip install build
python3 -m build
```

The result is in `dist/`. License: see `LICENSE.md`.

## Team and project management
- *maoulad*: responsible for creating and managing the window, generating the maze, adding player control, and configuring the project libraries. 
- *ibelkaid*: the better looking more handsome fella responsible for making the parser, the output file, the path finding algorithm, refining the structure, fixing bugs, handling flake8 and mypy errors, making the Makefile and filling this README file

- **Planning:** We started by splitting the work: *ibelkaid* took the parser and terminal printer, and *maoulad* took MLX and window display.
- **How it evolved:** We eventually agreed on MLX as the display, and kept splitting tasks between us.
- **Worked well:** The parser, maze generation, path finding, window display and user input are cleanly implemented.
- **Could be improved:** The structure of some parts of the project, and additional features would have made the final result better.
- **Tools:** Git, uv, flake8, mypy

## Resources
- [Maze generation algorithm (Wikipedia)](https://en.wikipedia.org/wiki/Maze_generation_algorithm)
- [Dijkstra's algorithm (Wikipedia)](https://en.wikipedia.org/wiki/Dijkstra%27s_algorithm)
- [Python packaging tutorial](https://packaging.python.org/en/latest/tutorials/packaging-projects/)

**AI usage:** Claude was used to review the code for bugs, write docstrings, and draft this README template.