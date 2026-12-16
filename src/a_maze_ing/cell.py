class Cell:
    x: int
    y: int
    walls: int

    def __init__(self, x: int, y: int, walls = 15) -> None:
        self.x = x
        self.y = y
        self.walls = walls


class Grid:
    width: int
    height: int
    cells: list[list[Cell]]

    def __init__(self, width: int, height: int) -> None:
        self.width = width
        self.height = height
        self.cells = []
        for x in range(width):
            col = []
            for y in range(height):
                col.append(Cell(x, y))
            self.cells.append(col)

    def __getitem__(self, coords:tuple[int, int]) -> Cell:
        return self.cells[coords[0]][coords[1]]