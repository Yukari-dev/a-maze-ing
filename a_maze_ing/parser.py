from collections.abc import Callable
from typing import Any
import sys


class ConfigMethods:
    @staticmethod
    def config_int(arg: str) -> int:
        return int(arg)

    @staticmethod
    def config_coords(arg: str) -> tuple[int, int]:
        x, y = arg.split(",")
        return (int(x), int(y))

    @staticmethod
    def config_str(arg: str) -> str:
        return arg

    @staticmethod
    def config_bool(arg: str) -> bool:
        val = arg.lower()
        if val == "true":
            return True
        if val == "false":
            return False
        raise ValueError(f"Invalid boolean value: {arg}")


class Config:
    _options: dict[str, Any]
    name: str

    def __init__(self, options: dict[str, Any], name: str) -> None:
        self._options = options
        self.name = name

    def __getitem__(self, key: str) -> Any:
        return self._options[key]


class Parser:
    @staticmethod
    def make_template() -> Config:
        options: dict[str, tuple[Callable[[str], Any], Any]] = {
            "WIDTH": (ConfigMethods.config_int, 20),
            "HEIGHT": (ConfigMethods.config_int, 15),
            "CELL_WIDTH": (ConfigMethods.config_int, 32),
            "CELL_HEIGHT": (ConfigMethods.config_int, 32),
            "ENTRY": (ConfigMethods.config_coords, (0, 0)),
            "EXIT": (ConfigMethods.config_coords, None),
            "OUTPUT_FILE": (ConfigMethods.config_str, "maze.txt"),
            "PERFECT": (ConfigMethods.config_bool, False),
            "SEED": (ConfigMethods.config_int, None)
        }
        return Config(options, "config.txt")

    @staticmethod
    def parse() -> Config:
        if len(sys.argv) != 2:
            print(f"Usage: python3 {sys.argv[0]} <config_file>")
            exit(1)
        file_name: str = sys.argv[1]
        config = Parser.make_template()
        try:
            with open(file_name) as file:
                lines = [line.strip() for line in file.read().splitlines()
                         if line.strip()]
                for line in lines:
                    if line[0] == "#":
                        continue
                    args = line.split("=")
                    if len(args) != 2:
                        print(f"Syntax error in config file {file.name}: \
expected syntax: <key>=<value>", file=sys.stderr)
                        exit(1)
                    name, arg = args
                    if name == "" or arg == "":
                        print(f"Syntax error in config file {file.name}: \
expected syntax: <key>=<value>", file=sys.stderr)
                        exit(1)
                    if name in config._options.keys():
                        func = config[name][0]
                        try:
                            config._options[name] =\
                                (func, config[name][0](arg))
                        except Exception:
                            print(f"Invalid value for '{name}' in config file \
{file.name}: '{arg}'", file=sys.stderr)
                            exit(1)
                    else:
                        print(f"Invalid key in config file {file.name}: \
'{name}'", file=sys.stderr)
                        exit(1)
                conf = Config({k: v[1] for k, v in config._options.items()},
                              sys.argv[1])
                if conf["EXIT"] is None:
                    conf._options["EXIT"] = (conf["WIDTH"] - 1,
                                             conf["HEIGHT"] - 1)
                return conf

        except FileNotFoundError as e:
            print(f"Config error: {e}")
            exit(1)
