def read_config(file_name: str) -> dict[str, str]:
    config: dict[str, str] = {}
    try:
        with open(file_name, 'r') as file:
            for line in file:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                key, value = line.split("=")
                config[key.strip()] = value.strip()
    except OSError as e:
        print(f"Error: cannot read '{file_name}': {e}")
        return {}
    except ValueError:
        print("Error: expected KEY=VALUE")
        return {}
    return config

if __name__ == "__main__":
    newdict = read_config("config.txt")
    print(".",newdict)