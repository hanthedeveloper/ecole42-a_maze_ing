"""Maze generator for the A-Maze-ing project.

Each cell is an integer from 0 to 15 whose bits mark the CLOSED
walls: 1 = North, 2 = East, 4 = South, 8 = West. The grid is
indexed as grid[y][x].
"""

import random
from .maze_solver import solve_grid


DIRECTIONS = [
    ("N", 1,  0, -1),   # north: bit 1, x unchanged, y - 1
    ("E", 2,  1,  0),   # east:  bit 2, x + 1
    ("S", 4,  0,  1),   # south: bit 4, y + 1
    ("W", 8, -1,  0),   # west:  bit 8, x - 1
]

OPPOSITE = {1: 4, 2: 8, 4: 1, 8: 2}

PATTERN = [
    "#.#.###",
    "#.#...#",
    "###.###",
    "..#.#..",
    "..#.###",
]


class MazeGenerator:
    """Generate a maze on a width x height grid of cells."""

    def __init__(
        self, width: int, height: int, entry: tuple[int, int],
        exit: tuple[int, int], perfect: bool, seed: int | None = None
    ) -> None:
        """Store the settings; the grid is built by _build_grid().

        Args:
            width: Number of columns.
            height: Number of rows.
            entry: Entry cell as (x, y).
            exit: Exit cell as (x, y).
            perfect: True for a single-path maze, False for Pac-Man mode.
            seed: Seed for reproducible generation, or None.
        """
        self.width = width
        self.height = height
        self.entry = entry
        self.exit = exit
        self.perfect = perfect
        self.seed = seed
        self.rng = random.Random(seed)

    def _build_grid(self) -> None:
        """Build a grid of fully closed cells (15) and reset visited."""
        self.grid = [[15 for _ in range(self.width)]
                     for _ in range(self.height)]
        self.visited: set[tuple[int, int]] = set()

    def _neighbors(self, x: int, y: int,) -> list[tuple[int, int, int]]:
        """Return the in-bounds neighbours of cell (x, y).

        Returns:
            A list of (neighbour_x, neighbour_y, wall_bit).
        """
        result: list[tuple[int, int, int]] = []
        for d in DIRECTIONS:
            _name, bit, dx, dy = d
            nx = x + dx
            ny = y + dy
            if 0 <= nx < self.width and 0 <= ny < self.height:
                result.append((nx, ny, bit))
        return result

    def _carve(self, x: int, y: int, nx: int, ny: int, bit: int) -> None:
        """Open the wall between (x, y) and its neighbour (nx, ny).

        Args:
            x: Column of the current cell.
            y: Row of the current cell.
            nx: Column of the neighbour.
            ny: Row of the neighbour.
            bit: Wall value on the current cell's side (1, 2, 4 or 8).
        """
        self.grid[y][x] &= ~bit
        self.grid[ny][nx] &= ~OPPOSITE[bit]

    def _place_pattern(self) -> None:
        """Mark the "42" cells as visited so the DFS never opens them."""
        if self.width < 9 or self.height < 7:
            print("Error: maze too small for the '42' pattern, skipped.")
            return
        ox = (self.width - 7) // 2
        oy = (self.height - 5) // 2
        for row_i, row in enumerate(PATTERN):
            for col_i, char in enumerate(row):
                if char == "#":
                    self.visited.add((ox + col_i, oy + row_i))
        if self.entry in self.visited or self.exit in self.visited:
            raise ValueError("ENTRY or EXIT is on the '42' pattern")

    def _dfs(self, start_x: int, start_y: int) -> None:
        """Carve a perfect maze with an iterative depth-first search."""
        self.visited.add((start_x, start_y))
        stack: list[tuple[int, int]] = [(start_x, start_y)]
        while stack:
            x, y = stack[-1]
            options = [
                (nx, ny, bit)
                for nx, ny, bit in self._neighbors(x, y)
                if (nx, ny) not in self.visited
            ]
            if not options:
                stack.pop()
                continue
            nx, ny, bit = self.rng.choice(options)
            self._carve(x, y, nx, ny, bit)
            self.visited.add((nx, ny))
            stack.append((nx, ny))

    def _open_count(self, x: int, y: int) -> int:
        """Return how many walls of cell (x, y) are open."""
        count = 0
        for _name, bit, _dx, _dy in DIRECTIONS:
            if self.grid[y][x] & bit == 0:
                count += 1
        return count

    def _dead_ends(self) -> list[tuple[int, int]]:
        """Return every cell that has exactly one open wall."""
        result: list[tuple[int, int]] = []
        for y in range(self.height):
            for x in range(self.width):
                if self._open_count(x, y) == 1:
                    result.append((x, y))
        return result

    def _braid(self) -> None:
        """Open one extra wall in each dead end to create loops."""
        for x, y in self._dead_ends():
            if self._open_count(x, y) != 1:
                continue
            walls = self._closed_walls(x, y)
            if not walls:
                continue
            self.rng.shuffle(walls)
            for nx, ny, bit in walls:
                self._carve(x, y, nx, ny, bit)
                if not self._makes_3x3(x, y):
                    break
                self.grid[y][x] |= bit
                self.grid[ny][nx] |= OPPOSITE[bit]

    def _closed_walls(self, x: int, y: int) -> list[tuple[int, int, int]]:
        """Return the neighbours of (x, y) behind a closed, breakable wall."""
        return [
            (nx, ny, bit)
            for nx, ny, bit in self._neighbors(x, y)
            if self.grid[y][x] & bit != 0
            and self.grid[ny][nx] != 15
        ]

    def _makes_3x3(self, x: int, y: int) -> bool:
        """Return True if a fully open 3x3 area contains cell (x, y)."""
        for ty in range(y - 2, y + 1):
            for tx in range(x - 2, x + 1):
                if (tx < 0 or ty < 0 or tx + 3 > self.width
                        or ty + 3 > self.height):
                    continue
                if all(not self.grid[cy][cx] & 2
                       for cy in range(ty, ty + 3)
                       for cx in range(tx, tx + 2)) and \
                   all(not self.grid[cy][cx] & 4
                       for cy in range(ty, ty + 2)
                       for cx in range(tx, tx + 3)):
                    return True
        return False

    def generate(self) -> list[list[int]]:
        """Generate a new maze and return its grid.

        Returns:
            The grid, indexed as grid[y][x], each cell 0-15.
        """
        self._build_grid()
        self._place_pattern()
        start_x, start_y = self.entry
        self._dfs(start_x, start_y)
        if not self.perfect:
            self._braid()
        return self.grid

    def solve(self) -> list[str]:
        """Return the shortest path from entry to exit.

        Call generate() first.

        Returns:
            The moves from entry to exit, each one of N, E, S, W.
        """
        return solve_grid(self.grid, self.entry, self.exit)
