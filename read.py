REQUIRED_KEYS = ["WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT"]

def read_config(file_name: str) -> dict[str, str] | None:
    config: dict[str, str] = {}

    try:
        with open(file_name, "r") as file:
            for line in file:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue

                if "=" not in line:
                    print(f"Error: expected KEY=VALUE")
                    return None

                key, value = line.split("=", 1)
                key = key.strip()
                if not key:
                    print(f"Error: empty key")
                    return None

            config[key] = value.strip()
    except OSError as e:
        print(f"Error: cannot read '{file_name}': {e}")
        return None

    return config

def parse_point(value: str) -> tuple[int, int]:
    parts = value.split(",")
    if len(parts) != 2:
        raise ValueError(f"Error: '{value}' must look like x, y")

    return int(parts[0].strip()), int(parts[1].strip())

def validate_config(config: dict[str, str]) -> bool:
    missing = [key for key in REQUIRED_KEYS if key not in config]
    if missing:
        for key in missing:
            print(f"Error: {key} is not in the config file.")
        return False

    try:
        width = int(config["WIDTH"])
        height = int(config["HEIGHT"])
    except ValueError:
        print("Error: WIDTH and HEIGHT must be integers.")
        return False
    if width <= 0 or height <= 0:
        print("Error: WIDTH and HEIGHT must be greater than 0.")
        return False

    if config["PERFECT"] not in ("True", "False"):
        print("Error: PERFECT must be True or False.")
        return False

    points: list[tuple[int, int]] = []
    for key in ("ENTRY", "EXIT"):
        try:
            x, y = parse_point(config[key])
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