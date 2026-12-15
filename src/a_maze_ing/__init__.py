from .Cell import Grid
import random


walls = [
	".",  # 0000 0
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

def print_grid(grid: Grid, width_scale: int = 2, wrap: bool = False):
	if width_scale <= 0:
		raise ValueError("Invalid width scale")

	cell_width = width_scale + (2 if wrap else 0)
	inner_width = (grid.width * cell_width) - (width_scale - 1)

	print("╔", end="")
	print("═" * inner_width, end="")
	print("╗")

	for y in range(grid.height):
		print("║", end="")
		for x in range(grid.width):
			edge = x == grid.width - 1
			if wrap:
				print("[", end="")
			if not grid[x, y].wall:
				print(" " * (width_scale if not edge else 1), end="")
			elif edge:
				print(walls[grid[x, y].kind], end="")
			else:
				match grid[x, y].kind:
					case 0 | 1 | 4 | 5 | 8 | 9 | 12 | 13:
						print(walls[grid[x, y].kind] + (" " * (width_scale - 1)), end="")
					case _:
						print(walls[grid[x, y].kind] + (walls[10] * (width_scale - 1)), end="")
			if wrap:
				print("]", end="")
		print("║")
	print("╚", end="")
	print("═" * inner_width, end="")
	print("╝")

def randomize(grid: Grid) -> None:
	for x in range(grid.width):
		for y in range(grid.height):
			if random.random() <= 0.3:
				grid[x, y].wall = True

def join(grid: Grid) -> None:
	def is_wall(x:int, y:int) -> bool:
		if x < 0 or x >= grid.width or y < 0 or y >= grid.height:
			return False
		return grid[x, y].wall

	for x in range(grid.width):
		for y in range(grid.height):
			if not grid[x, y].wall:
				continue
			i = 0
			if is_wall(x, y - 1):
				i |= (1 << 0)
			if is_wall(x + 1, y):
				i |= (1 << 1)
			if is_wall(x, y + 1):
				i |= (1 << 2)
			if is_wall(x - 1, y):
				i |= (1 << 3)
			grid[x, y].kind = i

def main() -> None:
	grid = Grid(10, 10)
	randomize(grid)
	join(grid)
	print_grid(grid, 2)