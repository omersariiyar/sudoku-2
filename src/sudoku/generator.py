import random

from sudoku.grid import Grid

DIFFICULTIES = {"Kolay": 40, "Orta": 32, "Zor": 26}


def full_grid(rng: random.Random) -> Grid:
    rows = [band * 3 + r for band in rng.sample(range(3), 3) for r in rng.sample(range(3), 3)]
    cols = [stack * 3 + c for stack in rng.sample(range(3), 3) for c in rng.sample(range(3), 3)]
    digits = rng.sample(range(1, 10), 9)
    return [[digits[(3 * (r % 3) + r // 3 + c) % 9] for c in cols] for r in rows]


def generate(difficulty: str = "Orta", rng: random.Random | None = None) -> Grid:
    rng = rng or random.Random()
    puzzle = full_grid(rng)
    cells = [(r, c) for r in range(9) for c in range(9)]
    for r, c in rng.sample(cells, 81 - DIFFICULTIES[difficulty]):
        puzzle[r][c] = 0
    return puzzle
