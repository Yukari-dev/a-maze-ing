from .cell import Grid, Cell
from .algo import path_find
from .parser import Parser
import sys

walls_ascii = [
	"+",  # 0000 0
	"╹",  # 0001 1
	"╺",  # 0010 2
	"┗",  # 0011 3
	"╻",  # 0100 4
	"┃",  # 0101 5
	"┏",  # 0110 6
	"┣",  # 0111 7
	"╸",  # 1000 8
	"┛",  # 1001 9
	"━",  # 1010 10
	"┻",  # 1011 11
	"┓",  # 1100 12
	"┫",  # 1101 13
	"┳",  # 1110 14
	"╋",  # 1111 15
]

def print_grid(grid: Grid, width_scale: int = 3) -> None:
	width = grid.width
	height = grid.height
	def take_corner(x: int, y: int):
		mask = 0
		if 0 <= y - 1 < height and grid[x, y - 1].walls & 8:
			mask |= 1
		if grid[x, y].walls & 1:
			mask |= 2
		if grid[x, y].walls & 8:
			mask |= 4
		if 0 <= x - 1 < width and grid[x - 1, y].walls & 1:
			mask |= 8
		return walls_ascii[mask]

	def take_corner_right(x: int, y: int):
		mask = 0
		if 0 <= y - 1 < height and grid[x, y - 1].walls & 2:
			mask |= 1
		if grid[x, y].walls & 2:
			mask |= 4
		if grid[x, y].walls & 1:
			mask |= 8
		return walls_ascii[mask]

	def take_corner_down(x: int, y: int):
		mask = 0
		if grid[x, y].walls & 8:
			mask |= 1
		if grid[x, y].walls & 4:
			mask |= 2
		if 0 <= x - 1 < width and grid[x - 1, y].walls & 4:
			mask |= 8
		return walls_ascii[mask]
  
	for y in range(height):
		top = ""
		middle = ""
		for x in range(width):
			walls = grid[x, y].walls
			top += take_corner(x, y) + (walls_ascii[10] if walls & 1 else " ") * width_scale
			middle += (walls_ascii[5] if walls & 8 else " ") + " " * width_scale
		print(top + take_corner_right(width - 1, y))
		print(middle + (walls_ascii[5] if grid[width - 1, y].walls & 2 else " "))
	bottom = ""
	for x in range(width):
		bottom += take_corner_down(x, height - 1)
		bottom += (walls_ascii[10] if grid[x, height - 1].walls & 4 else " ") * width_scale
	print(bottom, end=(walls_ascii[9] if grid[width - 1, height - 1].walls & 2 else " ") + "\n")



def main() -> None:
	config = Parser.parse(sys.argv[1])
	grid = Grid(config["WIDTH"], config["HEIGHT"])
	path_find(grid, config["ENTRY"], config["EXIT"])
	print_grid(grid, 3)
