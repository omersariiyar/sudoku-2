import ctypes
import random
import sys
import time
import tkinter as tk
from tkinter import messagebox, ttk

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
}

MOVES = {"Up": (-1, 0), "Down": (1, 0), "Left": (0, -1), "Right": (0, 1)}
DIGIT_KEYS = set("123456789")
SOLVE_DELAY_MS = 25


class App:
    def __init__(self, root: tk.Tk):
        self.root = root
        root.title("Sudoku")
        root.resizable(False, False)

        scale = root.winfo_fpixels("1i") / 96
        self.cell = round(56 * scale)
        self.margin = round(12 * scale)
        self.line_width = round(3 * scale)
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
        self.box = round(14 * scale)
        self.gap = round(6 * scale)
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

        self.solving = None
        self.new_game("Orta")
        self.tick()

    def new_game(self, difficulty: str):
        if self.solving:
            self.root.after_cancel(self.solving)
            self.solving = None
        self.difficulty = difficulty
        self.game = Game.new(difficulty)
        self.selected = (0, 0)
        self.started = time.monotonic()
        self.finished = False
        self.clock.config(text="00:00")
        self.draw()

    def elapsed(self) -> str:
        seconds = int(time.monotonic() - self.started)
        return f"{seconds // 60:02d}:{seconds % 60:02d}"

    def tick(self):
        if not self.finished:
            self.clock.config(text=self.elapsed())
        self.root.after(1000, self.tick)

    def on_click(self, event: tk.Event):
        row = (event.y - self.margin) // self.cell
        col = (event.x - self.margin) // self.cell
        if 0 <= row < 9 and 0 <= col < 9:
            self.selected = (row, col)
            self.draw()

    def on_key(self, event: tk.Event):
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
            self.solving = None
            return
        row, col = cell
        self.game.reveal(row, col, solution[row][col])
        self.selected = cell
        self.draw()
        self.solving = self.root.after(SOLVE_DELAY_MS, self.fill_next, cells, solution)

    def check(self):
        if not self.game.lives:
            self.finished = True
            messagebox.showinfo("Oyun bitti", "Canın kalmadı. Yeni bir oyun başlıyor.")
            self.new_game(self.difficulty)
        elif self.game.is_solved():
            self.finished = True
            self.clock.config(text=self.elapsed())
            messagebox.showinfo("Tebrikler", f"Bulmacayı {self.elapsed()} sürede çözdün.")

    def draw(self):
        self.lives.delete("all")
        for i in range(LIVES):
            x = 1 + i * (self.box + self.gap)
            color = COLORS["conflict"] if i < self.game.lives else COLORS["thin"]
            fill = color if i < self.game.lives else ""
            self.lives.create_rectangle(x, 1, x + self.box, 1 + self.box, fill=fill, outline=color)

        self.canvas.delete("all")
        board = self.game.board
        sel_row, sel_col = self.selected
        sel_value = board[sel_row][sel_col]
        conflicts = self.game.conflicts()
        cell, margin = self.cell, self.margin

        for row in range(9):
            for col in range(9):
                value = board[row][col]
                same_box = (row // 3, col // 3) == (sel_row // 3, sel_col // 3)
                if (row, col) == self.selected:
                    fill = COLORS["selected"]
                elif value and value == sel_value:
                    fill = COLORS["same"]
                elif row == sel_row or col == sel_col or same_box:
                    fill = COLORS["peer"]
                else:
                    fill = COLORS["background"]

                x, y = margin + col * cell, margin + row * cell
                self.canvas.create_rectangle(
                    x, y, x + cell, y + cell, fill=fill, outline=COLORS["thin"]
                )
                if not value:
                    continue

                given = self.game.is_given(row, col)
                color = COLORS["given"] if given else COLORS["entered"]
                if (row, col) in conflicts:
                    color = COLORS["conflict"]
                self.canvas.create_text(
                    x + cell / 2,
                    y + cell / 2,
                    text=value,
                    fill=color,
                    font=GIVEN_FONT if given else ENTERED_FONT,
                )

        end = self.size - margin
        for i in (0, 3, 6, 9):
            p = margin + i * cell
            self.canvas.create_line(margin, p, end, p, width=self.line_width, fill=COLORS["line"])
            self.canvas.create_line(p, margin, p, end, width=self.line_width, fill=COLORS["line"])


def main():
    if sys.platform == "win32":
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    root = tk.Tk()
    App(root)
    root.mainloop()
