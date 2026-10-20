from dataclasses import dataclass
import sys

REQUIRED_KEYS = ["WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT"]

@dataclass
class Config:
    width: int
    height: int
    entry: tuple[int, int]
    exit: tuple[int, int]
    output_file: str
    perfect: bool
    seed: int | None = None
    algorithm: str = ""
    animate: bool = False

def parse_config(config_dict: dict[str, str]) -> Config:
    w = int(config_dict["WIDTH"])
    h = int(config_dict["HEIGHT"])
    ent = parse_point(config_dict["ENTRY"])
    ex = parse_point(config_dict["EXIT"])
    of = config_dict["OUTPUT_FILE"]
    p = config_dict["PERFECT"] == "True"

    s: int | None = None
    if "SEED" in config_dict:
        s = int(config_dict["SEED"])
    else:
        s = None

    return Config(
        width=w,
        height=h,
        entry=ent,
        exit=ex,
        output_file=of,
        perfect=p,
        seed=s
    )

def read(file_name: str) -> dict[str, str] | None:
    config_dict: dict[str, str] = {}

    try:
        with open(file_name, "r") as file:
            for line in file:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue

                if "=" not in line:
                    print("Error: expected KEY=VALUE")
                    return None

                key, value = line.split("=", 1)
                key = key.strip()
                if not key:
                    print("Error: empty key")
                    return None
                config_dict[key] = value.strip()
    except OSError as e:
        print(f"Error: cannot read '{file_name}': {e}")
        return None

    return config_dict

def parse_point(value: str) -> tuple[int, int]:
    parts = value.split(",")
    if len(parts) != 2:
        raise ValueError(f"Error: '{value}' must look like x, y")

    return int(parts[0].strip()), int(parts[1].strip())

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
        print("Error: ENTRY and EXIT must be different from e/o.")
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
