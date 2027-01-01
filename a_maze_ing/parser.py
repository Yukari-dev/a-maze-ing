"""Parsing of the configuration file."""

from collections.abc import Callable
from typing import Any, NoReturn
import sys


class ConfigMethods:
    """Converters from config text to Python values."""
    @staticmethod
    def config_int(arg: str) -> int:
        """Convert a value to an integer.

        Args:
            arg: Raw value.

        Raises:
            ValueError: If the value is invalid.

        Returns:
            The integer.
        """
        return int(arg)

    @staticmethod
    def config_coords(arg: str) -> tuple[int, int]:
        """Convert ``x,y`` to coordinates.

        Args:
            arg: Raw value.

        Raises:
            ValueError: If the value is invalid.

        Returns:
            ``(x, y)``.
        """
        x, y = arg.split(",")
        return (int(x), int(y))

    @staticmethod
    def config_str(arg: str) -> str:
        """Keep a value as a string.

        Args:
            arg: Raw value.

        Returns:
            The same string.
        """
        return arg

    @staticmethod
    def config_bool(arg: str) -> bool:
        """Convert ``true`` or ``false``, any case.

        Args:
            arg: Raw value.

        Raises:
            ValueError: If the value is invalid.

        Returns:
            The boolean.
        """
        val = arg.lower()
        if val == "true":
            return True
        if val == "false":
            return False
        raise ValueError(f"Invalid boolean value: {arg}")


class Config:
    """Configuration options, accessed by key."""
    _options: dict[str, Any]
    name: str

    def __init__(self, options: dict[str, Any], name: str) -> None:
        """Store the options.

        Args:
            options: Values by key.
            name: Config file name.
        """
        self._options = options
        self.name = name

    def __getitem__(self, key: str) -> Any:
        """Get an option.

        Args:
            key: Option name.

        Returns:
            The stored value.
        """
        return self._options[key]


class Parser:
    """Build a ``Config`` from the command line file."""

    @staticmethod
    def _err(kind: str, name: str, msg: str) -> NoReturn:
        """Print a config error and exit.

        Args:
            kind: Error category, such as "Syntax" or "Key".
            name: Config file name.
            msg: What went wrong.
        """
        print(f"{kind} error in config file {name}: {msg}.", file=sys.stderr)
        exit(1)

    @staticmethod
    def make_template() -> Config:
        """Create the table of known keys.

        Returns:
            Config mapping each key to ``(converter, default)``.
        """
        options: dict[str, tuple[Callable[[str], Any], Any]] = {
            "WIDTH": (ConfigMethods.config_int, None),
            "HEIGHT": (ConfigMethods.config_int, None),
            "ENTRY": (ConfigMethods.config_coords, None),
            "EXIT": (ConfigMethods.config_coords, None),
            "OUTPUT_FILE": (ConfigMethods.config_str, None),
            "PERFECT": (ConfigMethods.config_bool, None),
            "SEED": (ConfigMethods.config_int, None)
        }
        return Config(options, "config.txt")

    @staticmethod
    def parse() -> Config:
        """Read the config file named on the command line.

        Exits the program on a usage, syntax, key or value error,
        or if the file is not found.

        Returns:
            The parsed configuration.
        """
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
                        Parser._err("Syntax", file.name,
                                    "expected syntax: <key>=<value>")
                    name, arg = args
                    if name == "" or arg == "":
                        Parser._err("Syntax", file.name,
                                    "expected syntax: <key>=<value>")
                    if name in config._options.keys():
                        func = config[name][0]
                        try:
                            config._options[name] =\
                                (func, config[name][0](arg))
                        except Exception:
                            Parser._err("Value", file.name,
                                        f"Invalid value for {name}: '{arg}'")
                    else:
                        Parser._err("Key", file.name, f"Invalid key: {name}")
                        exit(1)
                conf = Config({k: v[1] for k, v in config._options.items()},
                              sys.argv[1])
                missing = [k for k in ("WIDTH", "HEIGHT", "ENTRY",
                           "EXIT", "OUTPUT_FILE", "PERFECT")
                           if conf[k] is None]
                if missing:
                    Parser._err("Key", file.name,
                                "Missing mandatory keys: "
                                f"{', '.join(missing)}")
                if conf["WIDTH"] < 1:
                    Parser._err("Value", file.name,
                                "Width must be greater than 0")
                if conf["HEIGHT"] < 1:
                    Parser._err("Value", file.name,
                                "Height must be greater than 0")
                return conf

        except Exception as e:
            Parser._err("File", file_name, f"{e}")
