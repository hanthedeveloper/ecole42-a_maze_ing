"""Main program of the A-Maze-ing project.

Flow: read config -> generate maze -> write hex grid -> solve ->
append the solution to the output file -> display / menu.
"""

import random
import sys

from maze_display import AsciiDisplay, NewMaze
from mazegen import MazeGenerator
from read_validate_config import Config, give_config
from mazegen.maze_solver import solve_floodfill


def generate_maze(cfg: Config, seed: int | None) -> list[list[int]]:
    """Generate a maze grid from the configuration and a seed.
        Args:
            cfg: The validated configuration.
            seed: Seed for reproducible generation, or None.
        Returns:
            The maze grid, indexed as grid[y][x].
    """
    generator = MazeGenerator(
        cfg.width, cfg.height, cfg.entry, cfg.exit, cfg.perfect, seed
    )
    return generator.generate()


def regenerate_maze(cfg: Config) -> NewMaze | None:
    """Generate a new maze with a fresh seed, save and solve it.

    Args:
        cfg: The validated configuration.
    Returns:
        The new (grid, moves) pair, or None on failure.
    """
    seed = random.randrange(2**32)
    try:
        grid = generate_maze(cfg, seed)
        write_maze(grid, cfg.output_file)
    except (OSError, ValueError) as e:
        print(f"Error: {e}")
        return None
    moves = solve_and_save(cfg)
    if moves is None:
        return None
    return grid, moves


def write_maze(grid: list[list[int]], output_file: str) -> None:
    """Write the maze grid as one hexadecimal digit per cell.
    The file is opened in "w" mode, so it starts clean on every call.
    The entry, exit and path lines are added later by write_solution.
    Args:
        grid: Rows of cells.
        output_file: Path of the output file.
    """
    with open(output_file, "w") as maze_file:
        for row in grid:
            maze_file.write("".join(format(cell, "x") for cell in row) + "\n")


def write_solution(output_file: str, entry: tuple[int, int],
                   exit_: tuple[int, int], moves_to_solve: list[str]) -> None:
    """Append the entry, exit and solution path to an output file.
    Args:
        output_file: Path of the maze output file.
        entry: Entry coordinates as (x, y).
        exit_: Exit coordinates as (x, y).
        moves_to_solve: Moves from entry to exit, each one of N, E, S, W.
    """
    with open(output_file, "a") as maze_file:
        maze_file.write("\n")
        maze_file.write(f"{entry[0]},{entry[1]}\n")
        maze_file.write(f"{exit_[0]},{exit_[1]}\n")
        maze_file.write("".join(moves_to_solve) + "\n")


def solve_and_save(cfg: Config) -> list[str] | None:
    """Solve the maze stored in the output file and append the path.
    Args:
        cfg: The validated configuration.
    Returns:
        The moves from entry to exit, or None if solving failed.
    """
    try:
        moves = solve_floodfill(cfg.output_file, cfg.entry, cfg.exit)
        if not moves:
            print("Error: no path between entry and exit.")
            return None
        write_solution(cfg.output_file, cfg.entry, cfg.exit, moves)
    except (OSError, ValueError, IndexError) as e:
        print(f"Error: cannot solve '{cfg.output_file}': {e}")
        return None
    return moves


def run_display(cfg: Config, grid: list[list[int]],
                moves: list[str]) -> None:
    """Draw the maze and run the interactive menu.

    Args:
        cfg: The validated configuration.
        grid: The maze grid.
        moves: The solution path, shown or hidden on request.
    """
    if cfg.display_mode != "ascii":
        print("MLX display is not available yet, using ASCII.")
    display = AsciiDisplay(grid, cfg.entry, cfg.exit, moves)
    display.run_menu(regenerate_maze, cfg)


def main(argv: list[str]) -> int:
    """Run the whole program.
    Args:
        argv: The command-line arguments (sys.argv).
    Returns:
        0 on success, 1 on error.
    """
    cfg = give_config(argv)
    if cfg is None:
        return 1

    try:
        grid = generate_maze(cfg, cfg.seed)
        write_maze(grid, cfg.output_file)
    except (OSError, ValueError) as e:
        print(f"Error: {e}")
        return 1

    moves = solve_and_save(cfg)
    if moves is None:
        return 1

    run_display(cfg, grid, moves)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except KeyboardInterrupt:
        print("\nInterrupted.")
        sys.exit(130)
