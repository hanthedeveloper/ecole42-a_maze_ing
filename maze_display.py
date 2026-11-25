"""ASCII display of the maze for the A-Maze-ing project."""

from typing import Callable

from read_validate_config import Config

NORTH = 1
EAST = 2
SOUTH = 4
WEST = 8
CLOSED = 15

RESET = "\033[0m"
WALL_COLORS: list[str] = [
    "\033[97m",  # white
    "\033[93m",  # yellow
    "\033[92m",  # green
    "\033[96m",  # cyan
    "\033[95m",  # magenta
]
ENTRY_BG = "\033[42m"
EXIT_BG = "\033[41m"
PATTERN_BG = "\033[47m"
PATH_FG = "\033[94m"
CLEAR = "\033[2J\033[3J\033[H"

MOVES: dict[str, tuple[int, int]] = {
    "N": (0, -1),
    "E": (1, 0),
    "S": (0, 1),
    "W": (-1, 0),
}

Grid = list[list[int]]
NewMaze = tuple[Grid, list[str]]


class AsciiDisplay:
    """Draw the maze, entry, exit and solution path in the terminal.

    Attributes:
        grid: Rows of cells, each an integer from 0 to 15.
        entry: Entry coordinates (x, y).
        exit: Exit coordinates (x, y).
        moves: Shortest path, each move one of N, E, S, W.
        show_path: True if the shortest path is currently displayed.
        color_index: Index of the current wall colour in WALL_COLORS.
    """

    def __init__(
        self,
        grid: Grid,
        entry: tuple[int, int],
        exit_: tuple[int, int],
        moves: list[str],
    ) -> None:
        """Store the maze and the display state.

        Args:
            grid: Rows of cells, each an integer from 0 to 15.
            entry: Entry coordinates (x, y).
            exit_: Exit coordinates (x, y).
            moves: Shortest path, each move one of N, E, S, W.
        """
        self.grid = grid
        self.entry = entry
        self.exit = exit_
        self.moves = moves
        self.show_path = False
        self.color_index = 0

    @staticmethod
    def _pause(message: str) -> None:
        """Wait for Enter; end of input or Ctrl-C just continues.

        Args:
            message: Text shown to the user while waiting.
        """
        try:
            input(message)
        except (EOFError, KeyboardInterrupt):
            pass

    def replace_maze(self, grid: Grid, moves: list[str]) -> None:
        """Replace the displayed maze with a newly generated one.

        Args:
            grid: Rows of cells of the new maze.
            moves: Shortest path of the new maze.
        """
        self.grid = grid
        self.moves = moves

    def show_shortest_path(self) -> None:
        """Show or hide the shortest path."""
        self.show_path = not self.show_path

    def wall_next_color(self) -> None:
        """Switch to the next wall colour."""
        self.color_index = (self.color_index + 1) % len(WALL_COLORS)

    def _path_cells(self) -> set[tuple[int, int]]:
        """Return the set of cells crossed by the solution path.

        Returns:
            The (x, y) coordinates of every cell on the path, entry
            included.
        """
        x, y = self.entry
        cells: set[tuple[int, int]] = {(x, y)}
        for step in self.moves:
            dx, dy = MOVES.get(step, (0, 0))
            x, y = x + dx, y + dy
            cells.add((x, y))
        return cells

    def _cell_content(
        self, x: int, y: int, cell: int, path: set[tuple[int, int]]
    ) -> str:
        """Return the 3-character interior of one cell.

        Args:
            x: Column of the cell.
            y: Row of the cell.
            cell: Wall value of the cell, from 0 to 15.
            path: Cells crossed by the solution path (empty if hidden).

        Returns:
            The text to print inside the cell: entry, exit, "42"
            pattern, path marker or blank space.
        """
        if (x, y) == self.entry:
            return f"{ENTRY_BG}   {RESET}"
        if (x, y) == self.exit:
            return f"{EXIT_BG}   {RESET}"
        if cell == CLOSED:
            return f"{PATTERN_BG}   {RESET}"
        if (x, y) in path:
            return f"{PATH_FG} * {RESET}"
        return "   "

    def build_maze_string(self) -> str:
        """Build the full maze as a string.

        Returns:
            The coloured, multi-line text representation of the maze.
        """
        color = WALL_COLORS[self.color_index]
        path = self._path_cells() if self.show_path else set()
        lines: list[str] = []

        def color_wall(text: str) -> str:
            """Wrap a wall piece in the current wall colour.

            Args:
                text: The wall characters to colour.

            Returns:
                The text surrounded by the colour and reset codes.
            """
            return f"{color}{text}{RESET}"

        for y, row in enumerate(self.grid):
            top = color_wall("+")
            mid = ""
            for x, cell in enumerate(row):
                top += color_wall("---+" if cell & NORTH else "   +")
                mid += color_wall("|" if cell & WEST else " ")
                mid += self._cell_content(x, y, cell, path)
            mid += color_wall("|" if row[-1] & EAST else " ")
            lines.extend([top, mid])

        bottom = color_wall("+")
        for cell in self.grid[-1]:
            bottom += color_wall("---+" if cell & SOUTH else "   +")
        lines.append(bottom)
        return "\n".join(lines)

    def has_pattern(self) -> bool:
        """Check whether the grid contains the fully closed "42" cells.

        Returns:
            True if at least one cell is fully closed, False otherwise.
        """
        return any(cell == CLOSED for row in self.grid for cell in row)

    def print_maze(self) -> None:
        """Clear the terminal, print the maze and the "42" notice if needed."""
        print(CLEAR + self.build_maze_string())
        if not self.has_pattern():
            print("Error: maze too small for the '42' pattern, skipped.")

    def run_menu(
        self,
        regenerate: Callable[[Config], NewMaze | None],
        cfg: Config,
    ) -> None:
        """Run the interactive menu loop.

        Args:
            regenerate: Function returning a new (grid, moves) pair,
                or None if the generation failed.
            cfg: The configuration, passed to regenerate unchanged.
        """
        while True:
            self.print_maze()
            print("=== A-Maze-ing ===")
            print("1. Re-generate a new maze")
            print("2. Show / Hide the shortest path")
            print("3. Rotate the wall colours")
            print("4. Quit")
            try:
                choice = input("Choice? (1-4): ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nKeyboard interrupted.")
                return
            if choice == "1":
                result = regenerate(cfg)
                if result is None:
                    self._pause(
                        "Generation failed, press Enter to continue..."
                    )
                else:
                    self.replace_maze(*result)
            elif choice == "2":
                self.show_shortest_path()
            elif choice == "3":
                self.wall_next_color()
            elif choice == "4":
                print("Bye!")
                return
            else:
                self._pause("Invalid choice (1-4), press Enter to continue...")
