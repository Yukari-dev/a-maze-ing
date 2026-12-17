from .cell import Grid

def output_maze(grid:Grid, entry: tuple[int, int], exit:tuple[int, int], path:list[tuple[int, int]], file_name: str):
	with open(file_name, mode="w") as file:
		for y in range(grid.height):
			for x in range(grid.width):
				file.write(hex(grid[x, y].walls)[2:])
			file.write("\n")
		file.write(f"\n{entry[0]},{entry[1]}\n")
		file.write(f"{exit[0]},{exit[1]}\n")
		while len(path) > 1:
			x, y = path.pop(0)
			match (path[0][0] - x, path[0][1] - y):
				case (0, -1):
					file.write("N")
				case (1, 0):
					file.write("E")
				case (0, 1):
					file.write("S")
				case (-1, 0):
					file.write("W")
		file.write("\n")