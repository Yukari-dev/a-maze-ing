import random
import math
from collections import deque
from .cell import Cell
from ..parser import Config

N, E, S, W = 1, 2, 4, 8
OPPOSITE = {N: S, S: N, E: W, W: E}
DELTA: dict[int, tuple[int, int]] = {
    N: (0, -1),
    E: (1, 0),
    S: (0, 1),
    W: (-1, 0),
}

PATTERN_42 = [
    [1, 0, 1, 0, 1, 1, 1],
    [1, 0, 1, 0, 0, 0, 1],
    [1, 1, 1, 0, 1, 1, 1],
    [0, 0, 1, 0, 1, 0, 0],
    [0, 0, 1, 0, 1, 1, 1]
]


class Maze:
    def __init__(self, config: Config) -> None:
        self._config = config
        self.width = config["WIDTH"]
        self.height = config["HEIGHT"]
        self.seed = config["SEED"]
        self.blocked: set[tuple[int, int]] = set()

    def _compute_blocked(self) -> set[tuple[int, int]]:
        ph = len(PATTERN_42)
        pw = len(PATTERN_42[0])

        if self.width < pw + 2 or self.height < ph + 2:
            return set()

        x_off = (self.width - pw) // 2
        y_off = (self.height - ph) // 2
        blocked: set[tuple[int, int]] = set()
        s = self._config["ENTRY"]
        e = self._config["EXIT"]
        for py in range(ph):
            for px in range(pw):
                cell = (x_off + px, y_off + py)
                if PATTERN_42[py][px]:
                    if cell in (s, e):
                        print(f"entry/exit point inside 42 pattern in config \
file {self._config.name}")
                        exit(1)
                    blocked.add(cell)
        return blocked

    def _in_bounds(self, pos: tuple[int, int], dims: tuple[int, int]) -> bool:
        x, y = pos
        w, h = dims
        return 0 <= x < w and 0 <= y < h

    @staticmethod
    def _open_dirs(mask: int) -> list[int]:
        return [d for d in (N, E, S, W) if not (mask & d)]

    @staticmethod
    def check_wall(grid: list[list[int]], pos: tuple[int, int],
                   direction: tuple[int, int]) -> bool:
        x, y = pos
        for d in (N, E, S, W):
            mask = grid[y][x]
            delta = DELTA[d]
            if mask & d and delta == direction:
                return True
        return False

    def check_entry_and_exit(self, entry_pos: tuple[int, int],
                             exit_pos: tuple[int, int]) -> bool:
        dims = (self.width, self.height)
        return self._in_bounds(entry_pos, dims) and\
            self._in_bounds(exit_pos, dims)

    def create_perfect_maze(self) -> list[list[int]]:
        rng = random.Random(self.seed)

        grid: list[list[int]] = [[
                N | E | S | W for _ in range(self.width)
            ] for _ in range(self.height)]
        visited: list[list[bool]] = [[
                False for _ in range(self.width)
            ] for _ in range(self.height)]

        self.blocked = self._compute_blocked()
        for (bx, by) in self.blocked:
            visited[by][bx] = True

        start = None
        for y in range(self.height):
            for x in range(self.width):
                if not visited[y][x]:
                    start = (x, y)
                    break
            if start:
                break

        if start is None:
            return grid

        start = (0, 0)
        visited[start[1]][start[0]] = True
        stack: list[tuple[int, int]] = [start]

        while stack:
            x, y = stack[-1]
            candidates: list[tuple[int, int, int]] = []
            for direction, (dx, dy) in DELTA.items():
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.width and 0 <= ny < self.height and not\
                        visited[ny][nx]:
                    candidates.append((direction, nx, ny))

            if candidates:
                direction, nx, ny = rng.choice(candidates)
                grid[y][x] &= ~direction
                grid[ny][nx] &= ~OPPOSITE[direction]
                visited[ny][nx] = True
                stack.append((nx, ny))
            else:
                stack.pop()
        return grid

    def create_imperfect_maze(self, grid: list[list[int]], ratio: float = 0.4)\
            -> list[list[int]]:
        rng = random.Random(self.seed)
        blocked = self.blocked

        dead_ends: list[tuple[int, int]] = []
        for y in range(self.height):
            for x in range(self.width):
                if (x, y) in blocked:
                    continue
                if len(self._open_dirs(grid[y][x])) == 1:
                    dead_ends.append((x, y))

        rng.shuffle(dead_ends)
        for (x, y) in dead_ends:
            if rng.random() > ratio:
                continue

            mask = grid[y][x]
            candidates: list[tuple[int, int, int]] = []
            for d in (N, E, S, W):
                if mask & d:
                    dx, dy = DELTA[d]
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < self.width and 0 <= ny < self.height and\
                            (nx, ny) not in blocked:
                        candidates.append((d, nx, ny))
            if not candidates:
                continue

            d, nx, ny = rng.choice(candidates)
            grid[y][x] &= ~d
            grid[ny][nx] &= ~OPPOSITE[d]

        return grid

    def path_finding(self, grid: list[list[int]], entry_pos: tuple[int, int],
                     exit_pos: tuple[int, int]) -> list[tuple[int, int]]:
        height = len(grid)
        width = len(grid[0]) if height else 0
        if not (0 <= entry_pos[0] < width and 0 <= entry_pos[1] < height):
            return []
        if not (0 <= exit_pos[0] < width and 0 <= exit_pos[1] < height):
            return []

        queue: deque[tuple[int, int]] = deque([entry_pos])
        came_from: dict[tuple[int, int], tuple[int, int] | None] =\
            {entry_pos: None}

        while queue:
            x, y = queue.popleft()
            if (x, y) == exit_pos:
                break

            mask = grid[y][x]
            for d in (N, E, S, W):
                dx, dy = DELTA[d]
                nx, ny = x + dx, y + dy
                nxt = (nx, ny)
                if 0 <= nx < width and 0 <= ny < height and\
                        nxt not in came_from:
                    if not (mask & d):
                        came_from[nxt] = (x, y)
                        queue.append(nxt)

        if exit_pos not in came_from:
            return []

        path: list[tuple[int, int]] = []
        cur: tuple[int, int] | None = exit_pos
        while cur is not None:
            path.append(cur)
            cur = came_from[cur]
        path.reverse()
        return path

    def convert_mask_to_cells(self, grid: list[list[int]]) -> list[Cell]:
        cells: list[Cell] = []
        for y in range(self.height):
            for x in range(self.width):
                cell: Cell = Cell(x, y, grid[y][x])
                cell.set_neighbors(grid)
                cells.append(cell)
        return cells

    def path_find_dijkstra(self, grid: list[list[int]],
                           entry: tuple[int, int],
                           exit: tuple[int, int]) -> list[tuple[int, int]]:
        values = {
            (x, y): (
                math.inf, (-1, -1)
                ) for x in range(self.width) for y in range(self.height)}
        values[entry] = (0, (-1, -1))
        queue = [entry]

        def is_valid(x: int, y: int) -> bool:
            return 0 <= x < self.width and 0 <= y < self.height

        def walk() -> None:
            v = math.inf
            idx = -1
            for i, q in enumerate(queue):
                if values[q][0] < v:
                    v = values[q][0]
                    idx = i
            x, y = queue.pop(idx)

            walls = grid[y][x]
            neighbors = []
            for d in (N, S, E, W):
                dx, dy = DELTA[d]
                nx, ny = x + dx, y + dy
                if not (walls & d) and\
                        self._in_bounds((nx, ny), (self.width, self.height)):
                    neighbors.append((nx, ny))
            if not neighbors:
                return
            for n in neighbors:
                if v + 1 < values[n][0]:
                    queue.append(n)
                    values[n] = (v + 1, (x, y))

        while queue:
            walk()

        if not self._in_bounds(entry, (self.width, self.height)) or not\
                self._in_bounds(exit, (self.width, self.height)):
            return []
        if values[exit][0] == math.inf:
            return []

        path: list[tuple[int, int]] = []
        cur: tuple[int, int] | None = exit
        while cur is not None and cur != (-1, -1):
            path.append(cur)
            cur = values[cur][1]
        path.reverse()
        return path
