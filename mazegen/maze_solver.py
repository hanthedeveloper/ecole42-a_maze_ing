"""Solve a maze stored in the hexadecimal output file format.

The maze is read from the output file produced by the generator, then
solved with a breadth-first flood fill that starts from the exit.

Each cell is an integer from 0 to 15. A bit set to 1 means the wall is
closed (bit 0 = North, bit 1 = East, bit 2 = South, bit 3 = West).
"""

from collections import deque


def read_maze(output_file: str) -> list[list[int]]:
    """Read the hexadecimal maze grid from an output file.

    Each line holds one row of the maze, with one hexadecimal digit per
    cell. Reading stops at the first empty line, so the entry, exit and
    path lines that follow the grid are ignored.

    Args:
        output_file: Path of the maze output file (hexadecimal format).

    Returns:
        A list of rows, indexed as [y][x]. Each cell is an integer from
        0 to 15 encoding its closed walls (bit 0 = N, bit 1 = E,
        bit 2 = S, bit 3 = W).

    Raises:
        OSError: If the file cannot be opened or read.
        ValueError: If a row contains a character that is not a
            hexadecimal digit.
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

    A direction is open when its wall bit is 0. Each direction is a
    tuple taken from DIRECTIONS: (letter, wall bit, dx, dy).

    Args:
        maze: Grid of cells, indexed as [y][x].

    Returns:
        A grid with the same shape as maze. Each cell holds the list of
        its open directions as (letter, wall bit, dx, dy) tuples.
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

    The fill spreads from the exit with a queue (breadth-first search),
    so each cell receives its shortest distance. Unreachable cells
    keep the value -1.

    Args:
        maze: Grid of cells, indexed as [y][x]. Only its dimensions
            are used.
        exit_: Exit coordinates as (x, y).
        open_walls: Open directions of every cell, as returned by
            choose_direction.

    Returns:
        A grid of distances to the exit, indexed as [y][x]. The exit
        cell is 0.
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

    The distances to the exit are computed first, then the path is
    built by moving from the entry to a neighbour that is one step
    closer to the exit, until the exit is reached.

    Args:
        maze: Grid of cells, indexed as [y][x] (for example the grid
            produced by MazeGenerator.generate()).
        entry: Entry coordinates as (x, y).
        exit_: Exit coordinates as (x, y).

    Returns:
        The moves from entry to exit, each one of "N", "E", "S", "W".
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
        The moves from entry to exit, each one of "N", "E", "S", "W".
        The list is empty if the exit cannot be reached.

    Raises:
        OSError: If the file cannot be opened or read.
        ValueError: If the file contains an invalid hexadecimal digit.
    """
    maze = read_maze(file_name)
    return solve_grid(maze, entry, exit_)
