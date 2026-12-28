install:
	uv sync

run:
	python3 a_maze_ing.py config.txt

debug:


clean:
	rm -rf .mypy_cache __pycache__ a_maze_ing/__pycache__ a_maze_ing/maze_system/__pycache__ a_maze_ing/mlx_renderer/__pycache__

lint:
	flake8 . --exclude=.venv
	mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	flake8 . --exclude=.venv
	mypy . --strict
