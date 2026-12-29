install:
	uv sync

run:
	uv run python3 a_maze_ing.py config.txt

debug:
	uv run python3 -m pdb a_maze_ing.py config.txt

clean:
	rm -rf .mypy_cache __pycache__ a_maze_ing/__pycache__ a_maze_ing/maze_system/__pycache__ a_maze_ing/mlx_renderer/__pycache__

lint:
	uv run flake8 . --exclude=.venv
	uv run mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	uv run flake8 . --exclude=.venv
	uv run mypy . --strict

.PHONY: install run debug clean lint lint-strict
