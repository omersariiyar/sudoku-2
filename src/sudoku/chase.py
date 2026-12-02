import random
from collections import deque

SIZE = 27
DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]
START_LENGTH = 8
GROW_EVERY = 8
PLAYER_LENGTH = 2

Cell = tuple[int, int]


class Chase:
    def __init__(self, rng: random.Random | None = None):
        self.rng = rng or random.Random()
        pos = self.rng.randrange(SIZE)
        starts = [
            ((0, pos), (1, 0)),
            ((SIZE - 1, pos), (-1, 0)),
            ((pos, 0), (0, 1)),
            ((pos, SIZE - 1), (0, -1)),
        ]
        head, self.direction = self.rng.choice(starts)
        self.snake = deque([head] * START_LENGTH)
        self.player = deque([(SIZE // 2, SIZE // 2)] * PLAYER_LENGTH)
        self.steps = 0

    @property
    def caught(self) -> bool:
        return self.player[0] in self.snake

    def turn(self, dr: int, dc: int):
        self.direction = (dr, dc)

    def move_player(self):
        head = self.player[0]
        target = (head[0] + self.direction[0], head[1] + self.direction[1])
        if not (0 <= target[0] < SIZE and 0 <= target[1] < SIZE):
            target = head

        self.player.appendleft(target)
        self.player.pop()

    def step(self):
        head = self.snake[0]
        body = set(self.snake) - {self.snake[-1]}
        inside = [
            (head[0] + dr, head[1] + dc)
            for dr, dc in DIRECTIONS
            if 0 <= head[0] + dr < SIZE and 0 <= head[1] + dc < SIZE
        ]
        free = [cell for cell in inside if cell not in body]
        target = min(free or inside, key=self.distance)

        self.snake.appendleft(target)
        self.steps += 1
        if self.steps % GROW_EVERY:
            self.snake.pop()

    def distance(self, cell: Cell) -> float:
        pr, pc = self.player[0]
        return abs(cell[0] - pr) + abs(cell[1] - pc) + self.rng.random() / 2
