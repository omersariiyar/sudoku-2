import random
from collections import defaultdict
from dataclasses import dataclass, field

from sudoku.generator import generate
from sudoku.grid import UNITS, Grid
from sudoku.solver import solve

LIVES = 3


@dataclass
class Game:
    puzzle: Grid
    board: Grid = field(init=False)
    mistakes: int = field(default=0, init=False)

    def __post_init__(self):
        self.board = [row[:] for row in self.puzzle]

    @classmethod
    def new(cls, difficulty: str = "Orta", rng: random.Random | None = None) -> "Game":
        return cls(generate(difficulty, rng))

    def is_given(self, row: int, col: int) -> bool:
        return self.puzzle[row][col] != 0

    @property
    def lives(self) -> int:
        return LIVES - self.mistakes

    def place(self, row: int, col: int, value: int):
        if self.is_given(row, col) or self.board[row][col] == value:
            return
        self.board[row][col] = value
        if value and (row, col) in self.conflicts():
            self.mistakes += 1

    def reveal(self, row: int, col: int, value: int):
        if not self.is_given(row, col):
            self.board[row][col] = value

    def solution(self) -> Grid:
        return solve(self.board) or solve(self.puzzle)

    def conflicts(self) -> set[tuple[int, int]]:
        result = set()
        for unit in UNITS:
            seen = defaultdict(list)
            for r, c in unit:
                if self.board[r][c]:
                    seen[self.board[r][c]].append((r, c))
            for cells in seen.values():
                if len(cells) > 1:
                    result.update(cells)
        return result

    def is_solved(self) -> bool:
        return all(all(row) for row in self.board) and not self.conflicts()
