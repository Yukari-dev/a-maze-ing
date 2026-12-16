from collections.abc import Callable
from typing import Any
import sys

def config_int(arg:str) -> int:
    return int(arg)

def config_coords(arg: str) -> tuple[int, int]:
	x, y = arg.split(",")
	return (int(x), int(y))

def config_str(arg: str) -> str:
    return arg

def config_bool(arg: str) -> bool:
	val = arg.lower()
	if val == "true":
		return True
	if val == "false":
		return False
	raise ValueError(f"Invalid boolean value: {arg}")

options: dict[str, tuple[Callable[[str], Any], Any]] = {
	"WIDTH": (config_int, 20),
	"HEIGHT": (config_int, 15),
	"ENTRY": (config_coords, (0, 0)),
	"EXIT": (config_coords, (19,14)),
	"OUTPUT_FILE": (config_str, "maze.txt"),
	"PERFECT": (config_bool, True)
}

def parse(file_name: str) -> dict[str, Any]:
	with open(file_name) as file:
		lines = [line.strip() for line in file.read().splitlines() if line.strip()]
		for line in lines:
			if line[0] == "#":
				continue
			args = line.split("=")
			if len(args) != 2:
				print(f"Syntax error in config file {file.name}: expected syntax: <key>=<value>", file=sys.stderr)
				exit(1)
			name, arg = args
			if name == "" or arg == "":
				print(f"Syntax error in config file {file.name}: expected syntax: <key>=<value>", file=sys.stderr)
				exit(1)
			if name in options.keys():
				func = options[name][0]
				try:
					options[name] = (func, options[name][0](arg))
				except Exception:
					print(f"Invalid value for '{name}' in config file {file.name}: '{arg}'", file=sys.stderr)
					exit(1)
			else:
				print(f"Invalid key in config file {file.name}: '{name}'", file=sys.stderr)
				exit(1)
		return { k: v[1] for k, v in options.items() }
