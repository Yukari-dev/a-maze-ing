N, E, S, W = 1, 2, 4, 8

DIR_NAMES: dict[int, str] = {
    N: "N",
    E: "E",
    S: "S",
    W: "W",
}

DIR_DELTA: dict[int, tuple[int, int]] = {
    N: (0, -1),
    E: (1, 0),
    S: (0, 1),
    W: (-1, 0),
}


class Cell:
    def __init__(self, x: int, y: int, mask: int):
        self.x: int = x
        self.y: int = y
        self.mask: int = mask
        self.neighbors: list[tuple[int, int, int]] = []

    def has_wall(self, direction: int) -> bool:
        return bool(self.mask & direction)

    @staticmethod
    def directions_to_str(directions: list[int]) -> str:
        if not directions:
            return "NONE"
        return ", ".join(DIR_NAMES[d] for d in directions if d in DIR_NAMES)

    def open_directions(self) -> list[int]:
        return [d for d in (N, E, W, S) if not self.has_wall(d)]

    def set_neighbors(self, grid: list[list[int]]) -> None:
        height = len(grid)
        width = len(grid[0]) if height else 0
        for direction in self.open_directions():
            dx, dy = DIR_DELTA[direction]
            nx, ny = self.x + dx, self.y + dy
            if 0 <= nx < width and 0 <= ny < height:
                self.neighbors.append((direction, nx, ny))
