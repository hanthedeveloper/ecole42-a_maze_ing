*This project has been created as part of the 42 curriculum by <login1>[, <login2>[, <login3>]].*

# A-Maze-ing

## Description

A-Maze-ing is a maze generator written in Python 3.10+. It reads a plain-text
configuration file, generates a random (and reproducible) maze, writes it to a
file using a hexadecimal wall encoding, computes the shortest path between the
entry and the exit, and displays the result in the terminal with a small
interactive menu.

Main features:

- Random generation with seed-based reproducibility.
- Two modes, selected with the `PERFECT` flag:
  - `PERFECT=True`: a perfect maze (exactly one path between any two cells, no loops).
  - `PERFECT=False`: a "Pac-Man-like" board, fully connected, with several
    independent routes (loops) and no real dead-ends.
- A visible "42" pattern made of fully closed cells (omitted, with an error
  message, when the maze is too small).
- Shortest-path solver (flood fill / BFS) whose result is appended to the output file.
- Terminal (ASCII) display with colours and interactive actions.
- A reusable `mazegen` package containing the generator class.

## Instructions

### Requirements

- Python 3.10 or later
- `flake8` and `mypy` (for linting)

### Installation

```bash
make install
```

### Run

```bash
python3 a_maze_ing.py config.txt
# or
make run
```

### Other Makefile rules

| Rule          | Description                                                  |
|---------------|--------------------------------------------------------------|
| `install`     | Install the project dependencies (`flake8`, `mypy`).        |
| `run`         | Run the main script with `config.txt`.                       |
| `debug`       | Run the main script under `pdb`.                             |
| `clean`       | Remove `__pycache__` and `.mypy_cache`.                      |
| `lint`        | Run `flake8 .` and `mypy` with the mandatory flags.          |
| `lint-strict` | Run `flake8 .` and `mypy . --strict`.                        |

### Interactive menu

Once the maze is displayed, the following actions are available:

| Key | Action                                  |
|-----|-----------------------------------------|
| `1` | Re-generate a new maze and display it   |
| `2` | Show / hide the shortest path           |
| `3` | Change the wall colours                 |
| `4` | Quit                                    |

### Checking an output file

```bash
python3 maze_analyzer.py maze.txt
```

The analysis script (provided with the subject) checks that every shared wall
is encoded consistently and reports whether the maze is perfect or a playable board.

## Configuration file

The configuration file contains one `KEY=VALUE` pair per line. Lines starting
with `#` are comments and are ignored. Empty lines are ignored.

### Mandatory keys

| Key           | Description                       | Example               |
|---------------|-----------------------------------|-----------------------|
| `WIDTH`       | Maze width (number of cells)      | `WIDTH=20`            |
| `HEIGHT`      | Maze height (number of cells)     | `HEIGHT=15`           |
| `ENTRY`       | Entry coordinates `x,y`           | `ENTRY=0,0`           |
| `EXIT`        | Exit coordinates `x,y`            | `EXIT=19,14`          |
| `OUTPUT_FILE` | Output filename                   | `OUTPUT_FILE=maze.txt`|
| `PERFECT`     | Perfect maze? (`True` / `False`)  | `PERFECT=True`        |

### Optional keys

| Key            | Description                                                   | Default |
|----------------|---------------------------------------------------------------|---------|
| `SEED`         | Integer seed for reproducible generation                      | random  |
| `ALGORITHM`    | Generation algorithm (currently only `dfs`)                   | `dfs`   |
| `DISPLAY_MODE` | `ascii` or `mlx` (`mlx` currently falls back to ASCII)        | `ascii` |
| `ANIMATE`      | `True` / `False`. Accepted by the parser, reserved for later. | `False` |

### Validation rules

- `WIDTH` and `HEIGHT` must be integers between 1 and 100.
- `ENTRY` and `EXIT` must be different and inside the maze.
- `ENTRY` and `EXIT` must not be on a cell of the "42" pattern.
- Keys must not be duplicated, and every line must follow `KEY=VALUE`.
- Any error prints a clear message and the program exits without a traceback.

### Example

```
# Maze configuration
WIDTH=25
HEIGHT=19
ENTRY=0,0
EXIT=24,18
OUTPUT_FILE=maze.txt
PERFECT=True

SEED=1
DISPLAY_MODE=ascii
```

## Output file format

One hexadecimal digit per cell, one row per line. Each bit set to `1` means the
wall is **closed**:

| Bit | Direction |
|-----|-----------|
| 0 (LSB) | North |
| 1       | East  |
| 2       | South |
| 3       | West  |

After the grid, an empty line is written, followed by three lines: the entry
coordinates, the exit coordinates and the shortest path from entry to exit
using the letters `N`, `E`, `S`, `W`. All lines end with `\n`.

## Maze generation algorithm

**Algorithm:** iterative depth-first search (the "recursive backtracker").

1. Start with a grid where every cell is fully closed (value `15`).
2. Mark the cells of the "42" pattern as already visited, so they are never opened.
3. Starting from the entry, repeatedly move to a random unvisited neighbour,
   opening the wall between the two cells, and backtrack when stuck.
4. If `PERFECT=False`, a "braiding" pass opens one extra wall in each dead-end
   (only when it does not create a 3x3 open area), which creates loops and
   removes dead-ends.

**Why this algorithm:**

- The DFS produces a spanning tree, so it is a perfect maze by construction
  (one path between any two cells, full connectivity, no loops), which is
  exactly what `PERFECT=True` requires.
- It naturally gives long winding corridors and never creates open areas wider
  than 2 cells, as the subject requires.
- It is simple, fast, and easy to make reproducible with a seeded random generator.
- Braiding a perfect maze is a simple way to obtain a connected board with
  several independent routes for the non-perfect mode.
- The iterative version avoids Python's recursion limit on large mazes.

## Reusable code

The generator lives in the standalone `mazegen` package (`mazegen/maze_generator.py`),
exposed through the class `MazeGenerator`. It has no dependency on the rest of the project.

### Basic example

```python
from mazegen import MazeGenerator

generator = MazeGenerator(
    width=20,
    height=15,
    entry=(0, 0),
    exit=(19, 14),
    perfect=True,
    seed=42,
)
grid = generator.generate()   # grid[y][x] -> integer between 0 and 15
```

### Custom parameters

| Parameter | Description                                                    |
|-----------|----------------------------------------------------------------|
| `width`, `height` | Size of the maze in cells                              |
| `entry`, `exit`   | `(x, y)` coordinates                                   |
| `perfect`         | `True` for a perfect maze, `False` for the loop-rich board |
| `seed`            | Integer for reproducible results, `None` for a random maze |

Using the same parameters and the same seed always produces the same maze.

### Accessing the structure

`generate()` returns a list of rows, indexed as `grid[y][x]`. Each cell is an
integer from 0 to 15 whose bits mark the **closed** walls
(`1` = North, `2` = East, `4` = South, `8` = West).

```python
cell = grid[0][0]
has_north_wall = bool(cell & 1)
has_east_wall = bool(cell & 2)
```

### Accessing a solution

The shortest path is computed by the flood-fill solver in `maze_solver.py`
(`solve_floodfill(file_name, entry, exit_)`), which returns a list of moves
such as `["E", "E", "S", ...]`. The main program appends this path to the
output file.

### Building the package

```bash
python3 -m pip install build
python3 -m build
```

This produces `mazegen-*.whl` and `mazegen-*.tar.gz`, which can be installed
with `pip install mazegen-*.whl`.

## Advanced features

- Two generation modes (perfect and braided "Pac-Man-like" board).
- Wall colour cycling in the terminal display.
- Seed reproducibility, also used by the "re-generate" action (a fresh random seed each time).

## Team and project management

- **Roles:** _to be completed (who did what)._
- **Planning:** _to be completed (initial planning and how it evolved)._
- **What worked well:** _to be completed._
- **What could be improved:** _to be completed._
- **Tools used:** Python, `flake8`, `mypy`, Git, _add the others you used._

## Resources

### References

- [Maze generation algorithms (Wikipedia)](https://en.wikipedia.org/wiki/Maze_generation_algorithm)
- [Mazes for Programmers, Jamis Buck](https://pragprog.com/titles/jbmaze/mazes-for-programmers/)
- [Think Labyrinth: Maze algorithms](https://www.astrolog.org/labyrnth/algrithm.htm)
- [Python documentation](https://docs.python.org/3/)
- [PEP 8](https://peps.python.org/pep-0008/), [PEP 257](https://peps.python.org/pep-0257/), [mypy documentation](https://mypy.readthedocs.io/)
- [Python Packaging User Guide](https://packaging.python.org/)

### Use of AI

_Ai is used to understand the subject.pdf. It is not used for coding._