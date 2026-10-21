def read_maze(output_file: str) -> list[list[int]]:
    maze_list: list[list[int]] = []
    with open(output_file) as f:
        for line in f:
            line = line.strip()
            if not line:
                break
            maze_list.append([int(i, 16) for i in line])
    return maze_list


def write_solution(output_file: str, entry: tuple[int, int],
                   exit_: tuple[int, int], moves_to_solve: list[str]) -> None:
    with open(output_file, "a") as f:
        f.write("\n")
        f.write(f"{entry[0]},{entry[1]}\n")
        f.write(f"{exit_[0]},{exit_[1]}\n")
        f.write("".join(moves_to_solve) + "\n")


def solve_floodfill():
    