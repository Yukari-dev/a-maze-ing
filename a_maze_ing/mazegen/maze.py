"""Maze generation and shortest path search."""

import random
import math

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


class MazeGenerator:
    """Generate mazes around a "42" pattern and solve them.

    A grid is a list of rows of wall bitmasks (N=1, E=2, S=4, W=8),
    indexed as ``grid[y][x]``. A set bit means the wall is closed.
    """
    def __init__(
        self, width: int, height: int, seed: int,
        entry_pos: tuple[int, int], exit_pos: tuple[int, int]
    ) -> None:
        """Store the maze settings.

        Args:
            config: Parsed configuration.
        """
        self.width = width
        self.height = height
        self.seed = seed
        self.entry_pos = entry_pos
        self.exit_pos = exit_pos
        self.blocked: set[tuple[int, int]] = set()

    def _compute_blocked(self) -> set[tuple[int, int]]:
        """Place the "42" pattern in the middle of the maze.

        Exits the program if the entry or exit lies on the pattern.

        Returns:
            Cells of the pattern, or an empty set if it does not fit.
        """
        ph = len(PATTERN_42)
        pw = len(PATTERN_42[0])

        if self.width < pw + 2 or self.height < ph + 2:
            return set()

        x_off = (self.width - pw) // 2
        y_off = (self.height - ph) // 2
        blocked: set[tuple[int, int]] = set()
        for py in range(ph):
            for px in range(pw):
                cell = (x_off + px, y_off + py)
                if PATTERN_42[py][px]:
                    if cell in (self.entry_pos, self.exit_pos):
                        print("entry/exit point cannot be inside 42 pattern")
                        exit(1)
                    blocked.add(cell)
        return blocked

    def _in_bounds(self, pos: tuple[int, int], dims: tuple[int, int]) -> bool:
        """Check that a cell is inside a grid.

        Args:
            pos: Cell as ``(x, y)``.
            dims: Grid size as ``(width, height)``.

        Returns:
            True if the cell is inside.
        """
        x, y = pos
        w, h = dims
        return 0 <= x < w and 0 <= y < h

    @staticmethod
    def _open_dirs(mask: int) -> list[int]:
        """List the open sides of a cell.

        Args:
            mask: Wall bitmask of the cell.

        Returns:
            Directions that have no wall.
        """
        return [d for d in (N, E, S, W) if not (mask & d)]

    @staticmethod
    def check_wall(grid: list[list[int]], pos: tuple[int, int],
                   direction: tuple[int, int]) -> bool:
        """Check for a wall on one side.

        Args:
            grid: Maze grid.
            pos: Cell as ``(x, y)``.
            direction: Side to check, as ``(dx, dy)``.

        Returns:
            True if that side is closed.
        """
        x, y = pos
        for d in (N, E, S, W):
            mask = grid[y][x]
            delta = DELTA[d]
            if mask & d and delta == direction:
                return True
        return False

    def check_entry_and_exit(self, entry_pos: tuple[int, int],
                             exit_pos: tuple[int, int]) -> bool:
        """Check that entry and exit are inside the maze.

        Args:
            entry_pos: Entry cell.
            exit_pos: Exit cell.

        Returns:
            True if both are inside.
        """
        dims = (self.width, self.height)
        return self._in_bounds(entry_pos, dims) and\
            self._in_bounds(exit_pos, dims)

    def create_perfect_maze(self) -> list[list[int]]:
        """Carve a perfect maze with an iterative backtracker.

        Also updates ``blocked``, whose cells stay fully closed.

        Returns:
            The maze grid.
        """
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

    def create_imperfect_maze(self, grid: list[list[int]], ratio: float = 1.0)\
            -> list[list[int]]:
        """Add loops by opening a wall in dead ends.

        The grid is modified in place.

        Args:
            grid: Grid from ``create_perfect_maze``.
            ratio: Probability of processing each dead end.

        Returns:
            The same grid.
        """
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

    def path_find_dijkstra(self, grid: list[list[int]],
                           entry: tuple[int, int],
                           exit: tuple[int, int]) -> list[tuple[int, int]]:
        """Find a shortest path with Dijkstra's algorithm.

        Args:
            grid: Maze grid.
            entry: Start cell.
            exit: Target cell.

        Returns:
            Cells from entry to exit, or an empty list if unreachable.
        """
        values = {(x, y): (math.inf, (-1, -1))
                  for x in range(self.width) for y in range(self.height)}
        values[entry] = (0, (-1, -1))
        queue = [entry]

        def walk() -> None:
            """Expand the closest queued cell and update its neighbours."""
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

        if not self._in_bounds(entry, (self.width, self.height)) or not \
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
