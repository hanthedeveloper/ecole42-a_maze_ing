from collections import deque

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

# print(read_maze("output.txt")) # lıstenın ılk elemanı dosyanın ılk satırı

DIRECTIONS = [ # yön (kuzey-g-d-b), hangı bıt 0 ıse o duvar yok ornegın kuzey duvarı yoksa 0 ıncı bıt 0)
    ("N", 0, 0, -1),
    ("E", 1, 1, 0),
    ("S", 2, 0, 1),
    ("W", 3, -1, 0),
]

def chose_direction(maze: list[list[int]]) -> list[list[list[tuple[str, int, int, int]]]]:
    len_maze = len(maze)
    len_maze_list = len(maze[0])

    result = [[[]for _ in range(len_maze_list)] for _ in range(len_maze)]
    for outside in range(len_maze):
        for inside in range(len_maze_list):
            for d in DIRECTIONS:
                direction, bit, px, py = d
                if (((maze[outside][inside]) >> bit) & 1) == 0:
                    result[outside][inside].append(d)
    return result


def fill(maze: list[list[int]], exit_: tuple[int, int]) -> list[list[int]]:
    len_maze = len(maze)
    len_maze_list = len(maze[0])

    mesafe_listesi = [[-1 for _ in range(len_maze_list)] for _ in range(len_maze)]
    mesafe_listesi[exit_[1]][exit_[0]] = 0

    open_walls = chose_direction(maze)

    queue = deque([exit_])
    while queue:
        x, y = queue.popleft()
        for d in open_walls[y][x]:
            direction, bit, px, py = d
            new_x = x + px
            new_y = y + py
            if mesafe_listesi[new_y][new_x] == -1:
                queue.append((new_x, new_y))
                mesafe_listesi[new_y][new_x] = mesafe_listesi[y][x] + 1

    return mesafe_listesi

def solve_floodfill(file_name: str, entry: tuple[int, int], exit_: tuple[int, int]) -> list[str]:
    maze = read_maze(file_name)
    open_walls = chose_direction(maze)
    filled = fill(maze, exit_)

    final_moves: list[str] = []
    x, y = entry
    if filled[y][x] == -1:
        return final_moves
    while filled[y][x] != 0:
        for d in open_walls[y][x]:
            direction, bit, px, py = d
            new_x = x + px
            new_y = y + py
            if filled[new_y][new_x] == filled[y][x] - 1:
                final_moves.append(direction)
                x = new_x
                y = new_y
                break
    return final_moves



if __name__ == "__main__":
    moves = solve_floodfill("output.txt", (1, 1), (19, 14))
    print("".join(moves), len(moves))