"""Configuration file handling for the A-Maze-ing project.

This module reads a ``KEY=VALUE`` configuration file, validates its
content and converts it into a typed :class:`Config` object.
"""

from dataclasses import dataclass

REQUIRED_KEYS = ["WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT"]
ALGORITHMS = ["dfs"]
DISPLAY_MODES = ["ascii", "mlx"]


@dataclass
class Config:
    """
    Attributes:
        width: Maze width, in number of cells.
        height: Maze height, in number of cells.
        entry: Entry cell coordinates.
        exit: Exit cell coordinates.
        output_file: Path of the file the maze is written to.
        perfect: ``True`` if the maze must be perfect.
        seed: Seed used for reproducible generation, or ``None`` for a
            random one.
        algorithm: Name of the generation algorithm.
        animate: ``True`` to animate the maze generation.
        display_mode: Rendering mode.
    """

    width: int
    height: int
    entry: tuple[int, int]
    exit: tuple[int, int]
    output_file: str
    perfect: bool
    seed: int | None = None
    algorithm: str = "dfs"
    animate: bool = False
    display_mode: str = "ascii"


def parse_point(value: str) -> tuple[int, int]:
    """Parse a coordinate string of the form ``"x,y"``.
    Args:
        value: The raw string to parse.
    Returns:
        A tuple of integers.
    Raises:
        ValueError: If the string does not contain exactly two
            comma-separated parts, or if a part is not an integer.
    """
    parts = value.split(",")
    if len(parts) != 2:
        raise ValueError(f"'{value}' must look like x,y")

    return int(parts[0].strip()), int(parts[1].strip())


def parse_config(config_dict: dict[str, str]) -> Config:
    """Build a :class:`Config` from an already validated dictionary.
    This function does not re-check the values.
    Args:
        config_dict: Mapping of configuration keys to their raw string
            values, as returned by :func:`read`.
    Returns:
        A fully populated :class:`Config` instance. Optional keys that are
        missing from ``config_dict`` keep their default values.
    """
    config = Config(
        width=int(config_dict["WIDTH"]),
        height=int(config_dict["HEIGHT"]),
        entry=parse_point(config_dict["ENTRY"]),
        exit=parse_point(config_dict["EXIT"]),
        output_file=config_dict["OUTPUT_FILE"],
        perfect=config_dict["PERFECT"] == "True",
    )

    if "SEED" in config_dict:
        config.seed = int(config_dict["SEED"])
    if "ALGORITHM" in config_dict:
        config.algorithm = config_dict["ALGORITHM"]
    if "ANIMATE" in config_dict:
        config.animate = config_dict["ANIMATE"] == "True"
    if "DISPLAY_MODE" in config_dict:
        config.display_mode = config_dict["DISPLAY_MODE"]

    return config


def read(config_file: str) -> dict[str, str] | None:
    """Read a configuration file into a dictionary.
    Empty lines and lines starting with ``#`` are ignored. Every other
    line must follow the ``KEY=VALUE`` format. Error message is printed
    on failure.
    Args:
        config_file: Path to the configuration file.
    Returns:
        A dictionary mapping each key to its stripped string value, or
        ``None`` if the file cannot be read or contains a malformed line.
    """
    config_dict: dict[str, str] = {}

    try:
        with open(config_file, "r") as file:
            for line in file:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue

                if "=" not in line:
                    print(f"Error: expected KEY=VALUE, got '{line}'")
                    return None

                key, value = line.split("=", 1)
                key = key.strip()
                if not key:
                    print(f"Error: empty key in line '{line}'")
                    return None
                if key in config_dict:
                    print(f"Error: duplicate key '{key}'")
                    return None
                config_dict[key] = value.strip()
    except (OSError, UnicodeDecodeError) as e:
        print(f"Error: cannot read '{config_file}': {e}")
        return None

    return config_dict


def validate(config_dict: dict[str, str]) -> bool:
    """Check that a configuration dictionary is complete and consistent.
    Verifies that all mandatory keys are present; ``WIDTH`` and
    ``HEIGHT`` are positive integers, ``PERFECT`` is a boolean
    string, ``ENTRY`` and ``EXIT`` are distinct points inside the
    maze, and that the optional keys (``SEED``, ``ANIMATE``,
    ``ALGORITHM``, ``DISPLAY_MODE``) hold valid values when present. An
    error message is printed for a problem found.
    Args:
        config_dict: Mapping of configuration keys to their raw string
            values, as returned by :func:`read`.
    Returns:
        ``True`` if the configuration is valid, ``False`` otherwise.
    """
    missing = [key for key in REQUIRED_KEYS if key not in config_dict]
    if missing:
        for key in missing:
            print(f"Error: {key} is not in the config file.")
        return False

    try:
        width = int(config_dict["WIDTH"])
        height = int(config_dict["HEIGHT"])
    except ValueError:
        print("Error: WIDTH and HEIGHT must be integers.")
        return False
    if width > 1000 or height > 1000:
        print("Error: WIDTH and HEIGHT must be at most 1000.")
        return False
    if width <= 0 or height <= 0:
        print("Error: WIDTH and HEIGHT must be greater than 0.")
        return False

    if config_dict["PERFECT"] not in ("True", "False"):
        print("Error: PERFECT must be True or False.")
        return False

    points: list[tuple[int, int]] = []
    for key in ("ENTRY", "EXIT"):
        try:
            x, y = parse_point(config_dict[key])
        except ValueError as e:
            print(f"Error: {key}: {e}")
            return False
        if not (0 <= x < width and 0 <= y < height):
            print(f"Error: {key} point is outside of the maze.")
            return False
        points.append((x, y))

    if points[0] == points[1]:
        print("Error: ENTRY and EXIT must be different.")
        return False

    if "SEED" in config_dict:
        try:
            int(config_dict["SEED"])
        except ValueError:
            print("Error: SEED must be an integer.")
            return False

    if "ANIMATE" in config_dict:
        if config_dict["ANIMATE"] not in ("True", "False"):
            print("Error: ANIMATE must be True or False.")
            return False

    if "ALGORITHM" in config_dict:
        if config_dict["ALGORITHM"] not in ALGORITHMS:
            print(f"Error: ALGORITHM must be one of {ALGORITHMS}.")
            return False

    if "DISPLAY_MODE" in config_dict:
        if config_dict["DISPLAY_MODE"] not in DISPLAY_MODES:
            print(f"Error: DISPLAY_MODE must be one of {DISPLAY_MODES}.")
            return False

    return True


def give_config(arg: list[str]) -> Config | None:
    """Run the full configuration pipeline from the command line.
    Checks the command-line arguments, reads the configuration file,
    validates it and converts it into a :class:`Config`. Error messages
    are printed by the helper functions on failure.
    Args:
        arg: The command-line arguments. It must
            contain exactly the script name and the config file path.
    Returns:
        A :class:`Config` instance, or ``None`` if the usage is wrong or
        the configuration is unreadable or invalid.
    """
    if len(arg) != 2:
        print("Usage: python3 a_maze_ing.py <config_file>")
        return None

    config_dict = read(arg[1])
    if config_dict is None:
        return None

    if not validate(config_dict):
        return None

    return parse_config(config_dict)
