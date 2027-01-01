"""Writing of the maze output file."""


class OutputFile:
    """Write a maze and its solution to a file."""
    def __init__(self, file_name: str) -> None:
        """Store the destination.

        Args:
            file_name: Output file path.
        """
        self.file_name = file_name

    def output_maze(self, grid: list[list[int]], entry_pos: tuple[int, int],
                    exit_pos: tuple[int, int],
                    path: list[tuple[int, int]]) -> None:
        """Write the hex grid, entry, exit and path letters.

        Args:
            grid: Maze grid.
            entry_pos: Entry cell.
            exit_pos: Exit cell.
            path: Cells from entry to exit.

        Raises:
            OSError: If the file cannot be written.
        """
        with open(self.file_name, mode="w") as file:
            for y in range(len(grid)):
                for x in range(len(grid[0])):
                    walls = grid[y][x]
                    file.write(hex(walls)[2:])
                file.write("\n")
            file.write(f"\n{entry_pos[0]},{entry_pos[1]}\n")
            file.write(f"{exit_pos[0]},{exit_pos[1]}\n")
            for idx, (x, y) in enumerate(path):
                if idx + 1 >= len(path):
                    continue
                match (path[idx + 1][0] - x, path[idx + 1][1] - y):
                    case (0, -1):
                        file.write("N")
                    case (1, 0):
                        file.write("E")
                    case (0, 1):
                        file.write("S")
                    case (-1, 0):
                        file.write("W")
            file.write("\n")
