## burda maze olusturma kısmı var sadece

import random

class MazeGenerator:
    def __init__(
                self, width: int, height: int, entry: tuple[int, int],
                exit: tuple[int, int], perfect: bool, seed: int | None = None
                ) -> None:
                self.width = width
                self.height = height
                self.seed = seed
                self.entry = entry
                self.exit = exit_
                self.perfect = perfect
                self.maze_num = random.Random(seed)

    def dfs_generate():

