from .cell import Grid, Cell
import random

def gen_maze(grid: Grid, entry: tuple[int, int], exit: tuple[int, int]) -> None:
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



def path_find(grid: Grid, entry: tuple[int, int], exit: tuple[int, int]) -> list[tuple[int, int]]:
	queue = [entry]
	came_from: dict[tuple[int, int], tuple[int, int]] = {entry: (-1, -1)}
	def is_valid(x: int, y: int):
		return x >= 0 and x < grid.width and y >= 0 and y < grid.height and (x, y) not in came_from.keys()

	def walk() -> bool:
		front = queue.pop(0)
		if front == exit:
			return True
		x, y = front[0], front[1]
		walls = grid[x, y].walls
		if not walls & 1 and is_valid(x, y - 1):
			queue.append((x, y - 1))
			came_from[x, y - 1] = (x, y)
		if not walls & 2 and is_valid(x + 1, y):
			queue.append((x + 1, y))
			came_from[x + 1, y] = (x, y)
		if not walls & 4 and is_valid(x, y + 1):
			queue.append((x, y + 1))
			came_from[x, y + 1] = (x, y)
		if not walls & 8 and is_valid(x - 1, y):
			queue.append((x - 1, y))
			came_from[x - 1, y] = (x, y)
		return False

	while queue:
		if walk():
			break

	ret = []
	selected: tuple[int, int] = exit
	while selected != entry:
		if came_from[selected] != (-1, -1):
			ret.append(came_from[selected])
			selected = came_from[selected]
	ret.append(entry)
	ret.reverse()
	return ret