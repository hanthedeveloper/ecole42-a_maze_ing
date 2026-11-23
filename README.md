*This project has been created as part of the 42 curriculum by haincel, abdkaya.*

# A-Maze-ing

## Description

A-Maze-ing is a maze generator written in Python 3.10+. The program reads a
plain-text configuration file, generates a random and reproducible maze,
writes it to a file using a hexadecimal wall encoding, computes the shortest
path from the entry to the exit, and displays the result in the terminal with
an interactive menu.

The goal is to practise algorithms (maze generation, graph search), clean and
typed Python, and to organise the generation logic as a reusable package
(`mazegen`).

Main features:

- Random generation, reproducible with a seed.
- Two modes, selected with the `PERFECT` key:
  - `PERFECT=True`: a perfect maze (exactly one path between the entry and the
    exit, no loops).
  - `PERFECT=False`: a board usable by a Pac-Man-like game: fully connected,
    with several independent routes (loops) and no dead-ends (except the ones
    enclosed by the "42" pattern).
- A visible "42" drawn with fully closed cells (skipped, with an error message,
  when the maze is too small).
- Shortest-path solver (flood fill / BFS); the path is appended to the output
  file.
- Terminal (ASCII) display with colours and an interactive menu.

## Instructions

### Requirements

- Python 3.10 or later
- `flake8` and `mypy` for linting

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

### Makefile rules

| Rule          | Description                                              |
|---------------|----------------------------------------------------------|
| `install`     | Install the dependencies (`flake8`, `mypy`).             |
| `run`         | Run the main script with `config.txt`.                   |
| `debug`       | Run the main script under `pdb`.                         |
| `clean`       | Remove `__pycache__` and `.mypy_cache`.                  |
| `lint`        | Run `flake8 .` and `mypy` with the mandatory flags.      |
| `lint-strict` | Run `flake8 .` and `mypy . --strict`.                    |

### Interactive menu

| Key | Action                                  |
|-----|-----------------------------------------|
| `1` | Re-generate a new maze and display it   |
| `2` | Show / hide the shortest path           |
| `3` | Change the wall colours                 |
| `4` | Quit                                    |

In the display, the entry is green, the exit is red, the "42" cells are filled
in white and the path is drawn with `*`.

## Configuration file

The file contains one `KEY=VALUE` pair per line. Lines starting with `#` and
empty lines are ignored. A key must not appear twice. The file used by default
is `config.txt`.

### Mandatory keys

| Key           | Description                         | Example                |
|---------------|-------------------------------------|------------------------|
| `WIDTH`       | Maze width (number of cells)        | `WIDTH=20`             |
| `HEIGHT`      | Maze height (number of cells)       | `HEIGHT=15`            |
| `ENTRY`       | Entry coordinates `x,y`             | `ENTRY=0,0`            |
| `EXIT`        | Exit coordinates `x,y`              | `EXIT=19,14`           |
| `OUTPUT_FILE` | Output filename                     | `OUTPUT_FILE=maze.txt` |
| `PERFECT`     | Perfect maze? (`True` or `False`)   | `PERFECT=True`         |

### Optional keys

| Key            | Description                                                   | Default |
|----------------|---------------------------------------------------------------|---------|
| `SEED`         | Integer seed for reproducible generation                      | random  |
| `ALGORITHM`    | Generation algorithm (only `dfs` is available)                | `dfs`   |
| `DISPLAY_MODE` | `ascii` or `mlx` (`mlx` is not implemented, ASCII is used)    | `ascii` |
| `ANIMATE`      | `True` / `False`. Accepted but has no effect yet.             | `False` |

### Validation rules

- `WIDTH` and `HEIGHT` must be integers between 1 and 1000.
- `ENTRY` and `EXIT` must be different and inside the maze.
- `ENTRY` and `EXIT` must not be on a cell of the "42" pattern.
- `PERFECT` and `ANIMATE` must be `True` or `False`; `SEED` must be an integer.
- Every line must follow the `KEY=VALUE` format.
- Any problem prints a clear error message and the program exits without a
  traceback.

### Example

```
# Maze configuration
WIDTH=25
HEIGHT=19
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=True

SEED=1
DISPLAY_MODE=ascii
```

## Output file format

One hexadecimal digit per cell, one row per line. A bit set to `1` means the
wall is **closed**:

| Bit     | Direction |
|---------|-----------|
| 0 (LSB) | North     |
| 1       | East      |
| 2       | South     |
| 3       | West      |

For example `A` (`1010`) means the east and west walls are closed. After the
grid there is an empty line, then three lines: the entry coordinates, the exit
coordinates and the shortest path using the letters `N`, `E`, `S`, `W`. All
lines end with `\n`. Neighbouring cells always agree on the wall they share,
and the external borders are always closed.

## Maze generation algorithm

**Algorithm:** iterative depth-first search (the "recursive backtracker").

1. Start with a grid where every cell is fully closed (`15`).
2. Mark the cells of the "42" pattern as already visited, so they are never
   opened.
3. From the entry, move to a random unvisited neighbour and open the wall
   between the two cells; backtrack when no unvisited neighbour is left.
4. If `PERFECT=False`, a "braiding" pass opens one more wall in each dead-end,
   but only if this does not create a 3x3 open area. This creates loops and
   removes the dead-ends.

**Why this algorithm:**

- DFS builds a spanning tree: the maze is perfect by construction (one path
  between any two cells, full connectivity, no loops), as `PERFECT=True`
  requires.
- It gives long winding corridors and can never create a 3x3 open area in a
  perfect maze.
- It is simple, fast, and easy to make reproducible with a seeded generator.
- Opening a wall in each dead-end of a perfect maze is a simple way to get a
  connected board with several independent routes for the non-perfect mode.
- The iterative version avoids Python's recursion limit on large mazes.

## Reusable code

The generation and solving logic live in the standalone package `mazegen`:
the class `MazeGenerator` (`mazegen/maze_generator.py`) and the function
`solve_grid` (`mazegen/maze_solver.py`). The package uses only the standard
library and does not depend on the rest of the project.

### Instantiate and use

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
grid = generator.generate()   # grid[y][x] is an integer from 0 to 15
```

### Custom parameters

| Parameter         | Description                                             |
|-------------------|---------------------------------------------------------|
| `width`, `height` | Size of the maze in cells                               |
| `entry`, `exit`   | `(x, y)` coordinates                                    |
| `perfect`         | `True` for a perfect maze, `False` for the loop board   |
| `seed`            | Integer for a reproducible maze, `None` for a random one|

The same parameters and the same seed always give the same maze.

### Access the structure

`generate()` returns a list of rows indexed as `grid[y][x]`. Each cell is an
integer from 0 to 15 whose bits mark the **closed** walls (`1` = North,
`2` = East, `4` = South, `8` = West):

```python
cell = grid[0][0]
has_north_wall = bool(cell & 1)
has_east_wall = bool(cell & 2)
```

### Access a solution

The shortest path is computed with a flood fill (BFS) from the exit. It is
returned as a list of moves, each one of `N`, `E`, `S`, `W`. After
`generate()`, call `solve()` on the generator, or pass the grid to
`solve_grid`:

```python
from mazegen import MazeGenerator, solve_grid

generator = MazeGenerator(20, 15, (0, 0), (19, 14), perfect=True, seed=42)
grid = generator.generate()

moves = generator.solve()                       # ["E", "S", ...]
moves = solve_grid(grid, (0, 0), (19, 14))      # same result
```

No file is needed. The main program uses `solve_floodfill` from
`mazegen.maze_solver`, which reads the output file and calls `solve_grid`.

### Build the package

```bash
python3 -m pip install build
python3 -m build
```

This creates `mazegen-1.0.0-py3-none-any.whl` and `mazegen-1.0.0.tar.gz` in
`dist/`. Copy one of them to the root of the repository. It can be installed
with `pip install mazegen-1.0.0-py3-none-any.whl`. The license is in
`LICENSE.md`.

## Advanced features

- Two generation modes: perfect maze and braided Pac-Man-like board, with no
  dead-end except those enclosed by the "42" pattern.
- Wall colour cycling in the terminal display.
- Seed reproducibility; the "re-generate" action uses a fresh random seed each
  time.

## Team and project management

- **Roles:**
  - haincel: read_validate_config.py, maze_solver.py, maze_display.py, Makefile, README.md
  - abdkaya: <gerçek rollerini yaz>
- **Planning:** We split the work by module and started from the part that
  everything else depends on, then moved towards the visible result.
  1. **Configuration first.** We began with `read_validate_config.py`: reading
     the `KEY=VALUE` file, ignoring comments, and validating every value so
     that a bad file always ends with a clear error message instead of a crash.
  2. **Solver and generator.** Next came the solver (a flood fill / BFS from
     the exit) and the generator (an iterative DFS on a grid of closed cells),
     each developed and tested on its own. Early on, the plan was to hand the
     in-memory grid directly from the generator to the solver and the display.
  3. **Change of data flow.** We then decided that the solver should work on
     the same hexadecimal data that is written to the output file. Today the
     program generates the maze, writes the hex grid, reads that file back,
     solves it, and appends the entry, the exit and the shortest path. This
     way the solved maze is exactly what is stored in the output file, and
     the output format is checked on every run.
  4. **Features on top.** After the base worked we added the centred "42"
     pattern with the entry/exit check and the warning for mazes that are too
     small, then the `PERFECT=False` mode (braiding the dead-ends while
     refusing to create a 3x3 open area), and the interactive ASCII menu.
     We also fixed the display so that the "42" warning is printed after the
     screen is cleared and stays visible.
  5. **Reusable package.** Finally, we moved the generator and the solver into
     the `mazegen` package. The solver was split so that the real work is
     done by `solve_grid(grid, entry, exit_)`, which solves directly from a
     grid; `solve_floodfill` only reads the output file and calls it, and
     `MazeGenerator.solve()` exposes the same result to package users. After
     that we rebuilt the wheel and checked it in a clean virtual environment.
- **What worked well:** the iterative DFS (no recursion limit), seed
  reproducibility, and the 3x3 guard in the braiding pass.
- **What could be improved:** a graphical display with MiniLibX, more
  generation algorithms, and generation animation (`ANIMATE` is accepted but
  not used yet).
- **Tools used:** Python 3.10+, `flake8`, `mypy`, Git, `make`, `venv`, `pdb`.

## Resources

### References

- [Maze generation algorithms (Wikipedia)](https://en.wikipedia.org/wiki/Maze_generation_algorithm)
- [Mazes for Programmers, Jamis Buck](https://pragprog.com/titles/jbmaze/mazes-for-programmers/)
- [Think Labyrinth: Maze algorithms](https://www.astrolog.org/labyrnth/algrithm.htm)
- [Python documentation](https://docs.python.org/3/)
- [PEP 8](https://peps.python.org/pep-0008/), [PEP 257](https://peps.python.org/pep-0257/), [mypy documentation](https://mypy.readthedocs.io/)
- [Python Packaging User Guide](https://packaging.python.org/)

### Use of AI

AI was used to understand the subject.pdf, it was not used to write the project code.