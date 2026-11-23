from collections import deque


def read_maze(output_file: str) -> list[list[int]]:
    """Read the hexadecimal maze grid from an output file.
    Reading stops at the first empty line.
    Args:
        output_file: Maze that converted to hex format.
    Returns:
        A rows of cells where each cell is an integer from 0 to 15
        encoding its closed walls (bit 0=N, 1=E, 2=S, 3=W as
        subject.pdf provides).
    """
    maze_list: list[list[int]] = []
    with open(output_file) as f:
        for line in f:
            line = line.strip()
            if not line:
                break
            maze_list.append([int(i, 16) for i in line])
    return maze_list


DIRECTIONS = [
    ("N", 0, 0, -1),
    ("E", 1, 1, 0),
    ("S", 2, 0, 1),
    ("W", 3, -1, 0),
]


def choose_direction(
    maze: list[list[int]]
) -> list[list[list[tuple[str, int, int, int]]]]:
    """List the open directions of every cell.
    A direction is open when its wall bit is 0.
    Args:
        maze: Grid of cells.
    Returns:
        A grid with the same shape as maze. Each cell holds the list of
        open directions as tuples.
    """
    len_maze = len(maze)
    len_maze_list = len(maze[0])

    result: list[list[list[tuple[str, int, int, int]]]] = [
        [[] for _ in range(len_maze_list)] for _ in range(len_maze)
    ]
    for outside in range(len_maze):
        for inside in range(len_maze_list):
            for d in DIRECTIONS:
                direction, bit, px, py = d
                if (((maze[outside][inside]) >> bit) & 1) == 0:
                    result[outside][inside].append(d)
    return result


def fill(
    maze: list[list[int]],
    exit_: tuple[int, int],
    open_walls: list[list[list[tuple[str, int, int, int]]]],
) -> list[list[int]]:
    """Compute the distance from every cell to the exit.
    The fill spreads from the exit with a queue, so each
    cell receives its shortest distance. Unreachable cells keep -1.
    Args:
        maze: Grid of cells.
        exit_: Exit coordinates as (x, y).
        open_walls: Open directions of every cell, from choose_direction.
    Returns:
        A grid of distances to the exit, indexed as [y][x].
    """
    len_maze = len(maze)
    len_maze_list = len(maze[0])

    distances = [
        [-1 for _ in range(len_maze_list)] for _ in range(len_maze)
    ]
    distances[exit_[1]][exit_[0]] = 0

    queue = deque([exit_])
    while queue:
        x, y = queue.popleft()
        for d in open_walls[y][x]:
            direction, bit, px, py = d
            new_x = x + px
            new_y = y + py
            if distances[new_y][new_x] == -1:
                queue.append((new_x, new_y))
                distances[new_y][new_x] = distances[y][x] + 1

    return distances


def solve_grid(maze: list[list[int]], entry: tuple[int, int],
               exit_: tuple[int, int]) -> list[str]:
    """Find the shortest path from entry to exit on a grid.

    Args:
        maze: Grid of cells as returned by MazeGenerator.generate(),
            indexed as [y][x].
        entry: Entry coordinates as (x, y).
        exit_: Exit coordinates as (x, y).

    Returns:
        The moves from entry to exit, each one of N, E, S, W.
        The list is empty if the exit cannot be reached.
    """
    open_walls = choose_direction(maze)
    filled = fill(maze, exit_, open_walls)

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


def solve_floodfill(file_name: str, entry: tuple[int, int],
                    exit_: tuple[int, int]) -> list[str]:
    """Read a maze output file and solve it.

    Args:
        file_name: Path of the maze output file.
        entry: Entry coordinates as (x, y).
        exit_: Exit coordinates as (x, y).

    Returns:
        The moves from entry to exit, each one of N, E, S, W.
        The list is empty if the exit cannot be reached.
    """
    maze = read_maze(file_name)
    return solve_grid(maze, entry, exit_)
