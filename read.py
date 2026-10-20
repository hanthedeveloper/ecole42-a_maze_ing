from dataclasses import dataclass
import sys

REQUIRED_KEYS = ["WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT"]
ALGORITHMS = ["dfs"]
DISPLAY_MODES = ["ascii", "mlx"]


@dataclass
class Config:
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
    parts = value.split(",")
    if len(parts) != 2:
        raise ValueError(f"'{value}' must look like x,y")

    return int(parts[0].strip()), int(parts[1].strip())


def parse_config(config_dict: dict[str, str]) -> Config:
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
                config_dict[key] = value.strip()
    except OSError as e:
        print(f"Error: cannot read '{config_file}': {e}")
        return None

    return config_dict


def validate(config_dict: dict[str, str]) -> bool:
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


def doitall(arg: list[str]) -> Config | None:
    if len(arg) != 2:
        print("Usage: python3 a_maze_ing.py <config_file>")
        return None

    config_dict = read(arg[1])
    if config_dict is None:
        return None

    if not validate(config_dict):
        return None

    return parse_config(config_dict)


if __name__ == "__main__":
    cfg = doitall(sys.argv)
    if cfg is None:
        sys.exit(1)
    else:
        print(cfg)