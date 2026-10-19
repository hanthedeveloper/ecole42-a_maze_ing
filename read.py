def read_config(file_name: str) -> dict[str, str] | None:
    config: dict[str, str] = {}
    try:
        with open(file_name, 'r') as file:
            for line in file:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                key, value = line.split("=", 1)
                config[key.strip()] = value.strip()
    except OSError as e:
        print(f"Error: cannot read '{file_name}': {e}")
        return None
    except ValueError:
        print("Error: expected KEY=VALUE")
        return None
    return config

def validate_config(config: dict[str, str]) -> bool:
    key_list = ["WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT"]
    missings: list[str] = []
    for i in key_list:
        if i not in config:
            missings.append(i)
    if not missings:
        return True
    else:
        for i in missings:
            print("Error:", i, "is not in the config file.")
        return False

if __name__ == "__main__":
    newdict = read_config("config.txt")
    print(".")
    ret = validate_config(newdict)
    print(ret)