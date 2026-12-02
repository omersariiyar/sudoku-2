import ctypes
import random
import sys
import time
import tkinter as tk
from tkinter import messagebox, ttk

from sudoku.chase import Chase
from sudoku.game import LIVES, Game
from sudoku.generator import DIFFICULTIES

GIVEN_FONT = ("Arial", 22, "bold")
ENTERED_FONT = ("Arial", 22)

COLORS = {
    "background": "#ffffff",
    "peer": "#eaf0f7",
    "same": "#c8daee",
    "selected": "#a7c5e8",
    "given": "#1e1e1e",
    "entered": "#3776ab",
    "conflict": "#d1342f",
    "line": "#1e1e1e",
    "thin": "#c4c4c4",
    "faded": "#dadada",
    "snake": "#3c9a5f",
    "snake_head": "#22643a",
    "player": "#ffd43b",
    "player_trail": "#fff3c4",
    "player_trail_line": "#c9dcee",
}

MOVES = {"Up": (-1, 0), "Down": (1, 0), "Left": (0, -1), "Right": (0, 1)}
DIGIT_KEYS = set("123456789")
SOLVE_DELAY_MS = 25
CHASE_START_MS = 180
CHASE_MIN_MS = 50
CHASE_SPEEDUP = 0.99
PLAYER_STEP_MS = 90


class App:
    def __init__(self, root: tk.Tk):
        self.root = root
        root.title("Sudoku 2")
        root.resizable(False, False)

        self.scale = root.winfo_fpixels("1i") / 96
        self.cell = round(56 * self.scale)
        self.margin = round(12 * self.scale)
        self.line_width = round(3 * self.scale)
        self.size = self.cell * 9 + self.margin * 2

        bar = ttk.Frame(root, padding=(self.margin, self.margin, self.margin, 0))
        bar.pack(fill="x")
        for name in DIFFICULTIES:
            button = ttk.Button(bar, text=name, width=6, command=lambda n=name: self.new_game(n))
            button.pack(side="left")
        hint = ttk.Button(bar, text="İpucu", width=6, command=self.hint)
        hint.pack(side="left", padx=(self.margin, 0))
        ttk.Button(bar, text="Çöz", width=6, command=self.auto_solve).pack(side="left")
        self.clock = ttk.Label(bar, font=("Arial", 14))
        self.clock.pack(side="right")
        self.box = round(14 * self.scale)
        self.gap = round(6 * self.scale)
        self.lives = tk.Canvas(
            bar,
            width=LIVES * (self.box + self.gap) - self.gap + 2,
            height=self.box + 2,
            bg=ttk.Style().lookup("TFrame", "background"),
            highlightthickness=0,
        )
        self.lives.pack(side="right", padx=self.margin)

        self.canvas = tk.Canvas(
            root,
            width=self.size,
            height=self.size,
            bg=COLORS["background"],
            highlightthickness=0,
        )
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.on_click)
        root.bind("<Key>", self.on_key)

        self.job = None
        self.player_job = None
        self.chase = None
        self.new_game("Orta")
        self.tick()

    def new_game(self, difficulty: str):
        self.cancel_jobs()
        self.chase = None
        self.difficulty = difficulty
        self.game = Game.new(difficulty)
        self.selected = (0, 0)
        self.started = time.monotonic()
        self.finished = False
        self.clock.config(text="00:00")
        self.draw()

    def cancel_jobs(self):
        for job in (self.job, self.player_job):
            if job:
                self.root.after_cancel(job)
        self.job = self.player_job = None

    def elapsed(self) -> str:
        seconds = int(time.monotonic() - self.started)
        return f"{seconds // 60:02d}:{seconds % 60:02d}"

    def tick(self):
        if not self.finished:
            self.clock.config(text=self.elapsed())
        self.root.after(1000, self.tick)

    def on_click(self, event: tk.Event):
        if self.chase:
            return
        row = (event.y - self.margin) // self.cell
        col = (event.x - self.margin) // self.cell
        if 0 <= row < 9 and 0 <= col < 9:
            self.selected = (row, col)
            self.draw()

    def on_key(self, event: tk.Event):
        if self.chase:
            if event.keysym in MOVES:
                self.chase.turn(*MOVES[event.keysym])
            return

        row, col = self.selected
        if event.keysym in MOVES:
            dr, dc = MOVES[event.keysym]
            self.selected = ((row + dr) % 9, (col + dc) % 9)
            self.draw()
        elif event.char in DIGIT_KEYS:
            self.set(row, col, int(event.char))
        elif event.keysym in ("BackSpace", "Delete") or event.char == "0":
            self.set(row, col, 0)

    def set(self, row: int, col: int, value: int):
        if self.finished:
            return
        self.game.place(row, col, value)
        self.draw()
        self.check()

    def hint(self):
        if self.finished:
            return
        empty = [(r, c) for r in range(9) for c in range(9) if not self.game.board[r][c]]
        if not empty:
            return
        row, col = random.choice(empty)
        self.game.reveal(row, col, self.game.solution()[row][col])
        self.selected = (row, col)
        self.draw()
        self.check()

    def auto_solve(self):
        if self.finished:
            return
        self.finished = True
        solution = self.game.solution()
        board = self.game.board
        cells = [(r, c) for r in range(9) for c in range(9) if board[r][c] != solution[r][c]]
        self.fill_next(iter(cells), solution)

    def fill_next(self, cells, solution):
        cell = next(cells, None)
        if cell is None:
            self.job = None
            return
        row, col = cell
        self.game.reveal(row, col, solution[row][col])
        self.selected = cell
        self.draw()
        self.job = self.root.after(SOLVE_DELAY_MS, self.fill_next, cells, solution)

    def check(self):
        if not self.game.lives:
            self.start_chase()
        elif self.game.is_solved():
            self.finished = True
            self.clock.config(text=self.elapsed())
            messagebox.showinfo("Tebrikler", f"Bulmacayı {self.elapsed()} sürede çözdün.")

    def start_chase(self):
        self.finished = True
        self.chase = Chase()
        self.chase_started = time.monotonic()
        self.draw()
        self.job = self.root.after(CHASE_START_MS, self.chase_step, CHASE_START_MS)
        self.player_job = self.root.after(PLAYER_STEP_MS, self.player_step)

    def chase_step(self, delay: float):
        self.chase.step()
        self.draw()
        if self.chase.caught:
            self.end_chase()
            return
        delay = max(CHASE_MIN_MS, delay * CHASE_SPEEDUP)
        self.job = self.root.after(round(delay), self.chase_step, delay)

    def player_step(self):
        self.chase.move_player()
        self.draw()
        if self.chase.caught:
            self.end_chase()
            return
        self.player_job = self.root.after(PLAYER_STEP_MS, self.player_step)

    def end_chase(self):
        self.cancel_jobs()
        seconds = f"{time.monotonic() - self.chase_started:.1f}".replace(".", ",")
        messagebox.showinfo(
            "Yakalandın", f"Yılana yakalandın! {seconds} saniye dayanabildin. Yeni bir oyun başlıyor."
        )
        self.new_game(self.difficulty)

    def draw(self):
        self.draw_lives()
        self.canvas.delete("all")
        self.draw_cells()
        self.draw_lines()
        if self.chase:
            self.draw_chase()

    def draw_lives(self):
        self.lives.delete("all")
        for i in range(LIVES):
            x = 1 + i * (self.box + self.gap)
            color = COLORS["conflict"] if i < self.game.lives else COLORS["thin"]
            fill = color if i < self.game.lives else ""
            self.lives.create_rectangle(x, 1, x + self.box, 1 + self.box, fill=fill, outline=color)

    def cell_fill(self, row: int, col: int) -> str:
        if self.chase:
            return COLORS["background"]
        board = self.game.board
        sel_row, sel_col = self.selected
        value = board[row][col]
        if (row, col) == self.selected:
            return COLORS["selected"]
        if value and value == board[sel_row][sel_col]:
            return COLORS["same"]
        if row == sel_row or col == sel_col or (row // 3, col // 3) == (sel_row // 3, sel_col // 3):
            return COLORS["peer"]
        return COLORS["background"]

    def draw_cells(self):
        conflicts = self.game.conflicts()
        cell, margin = self.cell, self.margin
        for row in range(9):
            for col in range(9):
                x, y = margin + col * cell, margin + row * cell
                self.canvas.create_rectangle(
                    x, y, x + cell, y + cell, fill=self.cell_fill(row, col), outline=COLORS["thin"]
                )
                value = self.game.board[row][col]
                if not value:
                    continue

                given = self.game.is_given(row, col)
                color = COLORS["given"] if given else COLORS["entered"]
                if self.chase:
                    color = COLORS["faded"]
                elif (row, col) in conflicts:
                    color = COLORS["conflict"]
                self.canvas.create_text(
                    x + cell / 2,
                    y + cell / 2,
                    text=value,
                    fill=color,
                    font=GIVEN_FONT if given else ENTERED_FONT,
                )

    def draw_lines(self):
        margin, end = self.margin, self.size - self.margin
        for i in (0, 3, 6, 9):
            p = margin + i * self.cell
            self.canvas.create_line(margin, p, end, p, width=self.line_width, fill=COLORS["line"])
            self.canvas.create_line(p, margin, p, end, width=self.line_width, fill=COLORS["line"])

    def draw_chase(self):
        step = self.cell / 3
        inset = step * 0.1

        def square(cell, pad):
            x = self.margin + cell[1] * step
            y = self.margin + cell[0] * step
            return x + pad, y + pad, x + step - pad, y + step - pad

        for part in set(self.chase.player):
            self.canvas.create_rectangle(
                *square(part, inset),
                fill=COLORS["player_trail"],
                outline=COLORS["player_trail_line"],
                width=1,
            )
        self.canvas.create_rectangle(
            *square(self.chase.player[0], inset),
            fill=COLORS["player"],
            outline=COLORS["entered"],
            width=max(1, round(2 * self.scale)),
        )

        for part in set(self.chase.snake):
            self.canvas.create_rectangle(*square(part, inset), fill=COLORS["snake"], width=0)
        self.canvas.create_rectangle(
            *square(self.chase.snake[0], 0), fill=COLORS["snake_head"], width=0
        )


def main():
    if sys.platform == "win32":
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    root = tk.Tk()
    App(root)
    root.mainloop()
