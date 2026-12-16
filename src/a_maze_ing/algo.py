from .cell import Grid, Cell
import random

def path_find(grid: Grid, entry: tuple[int, int], exit: tuple[int, int]) -> None:
	stack = [entry]
	visited = {entry}

	def is_valid(x: int, y: int):
		return x >= 0 and x < grid.width and y >= 0 and y < grid.height and (x, y) not in visited

	def walk():
		top = stack[len(stack) - 1]
		x, y = top[0], top[1]
		neighbors = []
		if is_valid(x, y - 1):
			neighbors.append(((x, y - 1), 1))
		if is_valid(x + 1, y):
			neighbors.append(((x + 1, y), 2))
		if is_valid(x, y + 1):
			neighbors.append(((x, y + 1), 4))
		if is_valid(x - 1, y):
			neighbors.append(((x - 1, y), 8))
		if len(neighbors) == 0:
			stack.pop()
			return
		(next_x, next_y), direction = random.choice(neighbors)
		grid[x, y].walls &= ~direction
		grid[next_x, next_y].walls &= ~(((direction << 2) | (direction >> 2)) & 0xF)
		stack.append((next_x, next_y))
		visited.add((next_x, next_y))

	while stack:
		walk()
  
	def unmask_entrence(x: int, y: int):
		mask = grid[x, y].walls
		if y == 0:
			mask &= ~1
		elif x == grid.width - 1:
			mask &= ~2
		elif y == grid.height - 1:
			mask &= ~4
		else:
			mask &= ~8
		grid[x, y].walls = mask
	
	unmask_entrence(entry[0], entry[1])
	unmask_entrence(exit[0], exit[1])
