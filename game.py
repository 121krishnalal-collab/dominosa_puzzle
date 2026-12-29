# game.py - run this file to play:  python game.py
import time
import tkinter as tk
from tkinter import ttk
from board import Board, random_puzzle, SAMPLE
from compare import SOLVERS, run_all

CELL = 70
GAP = 7
COLOURS = ["#ffd6a5", "#caffbf", "#9bf6ff", "#bdb2ff", "#ffc6ff", "#fdffb6",
           "#a0c4ff", "#ffadad"]


class Game:
    def __init__(self, window):
        self.window = window
        window.title("Dominosa - DAA Lab Evaluation 1")
        window.configure(bg="#22303c")
        self.level = tk.IntVar(value=3)
        self.solver = tk.StringVar(value=SOLVERS[0][0])
        self.speed = tk.IntVar(value=200)
        self.job = None                 # the running animation, if any

        top = tk.Frame(window, bg="#22303c")
        top.pack(pady=8)
        tk.Label(top, text="Level", bg="#22303c", fg="white").pack(side="left")
        ttk.Combobox(top, textvariable=self.level, values=[3, 4, 5, 6],
                     width=3, state="readonly").pack(side="left", padx=5)
        self.button(top, "New puzzle", self.new_puzzle)
        self.button(top, "Undo", self.undo)
        self.button(top, "Reset", self.reset)

        middle = tk.Frame(window, bg="#22303c")
        middle.pack(padx=12)
        self.canvas = tk.Canvas(middle, highlightthickness=0, bg="#2f4152")
        self.canvas.pack(side="left")
        self.canvas.bind("<Button-1>", self.click)
        self.side = tk.Label(middle, bg="#22303c", fg="white", justify="left",
                             font=("Courier", 12))
        self.side.pack(side="left", padx=14, anchor="n")

        bottom = tk.Frame(window, bg="#22303c")
        bottom.pack(pady=8)
        tk.Label(bottom, text="Computer", bg="#22303c",
                 fg="white").pack(side="left")
        ttk.Combobox(bottom, textvariable=self.solver, width=20,
                     values=[name for name, _ in SOLVERS],
                     state="readonly").pack(side="left", padx=5)
        self.button(bottom, "Solve", self.computer_solve)
        self.button(bottom, "Compare all", self.compare)
        tk.Scale(bottom, from_=20, to=800, variable=self.speed,
                 orient="horizontal", label="Delay (ms)", bg="#22303c",
                 fg="white", highlightthickness=0).pack(side="left", padx=5)

        self.message = tk.Label(window, bg="#22303c", fg="#ffd166",
                                font=("Arial", 12))
        self.message.pack(pady=(0, 10))
        self.load(Board(SAMPLE))
        self.tick()

    def button(self, parent, text, command):
        tk.Button(parent, text=text, command=command).pack(side="left", padx=4)

    # ---------- starting a puzzle ----------
    def load(self, board):
        self.stop_animation()
        self.board = board
        self.first = None               # first cell clicked
        self.moves = 0
        self.started = time.time()
        self.playing = True             # the timer runs while True
        self.canvas.config(width=board.cols * CELL, height=board.rows * CELL)
        self.say("Click two neighbouring numbers to join them.")
        self.draw()

    def new_puzzle(self):
        self.load(random_puzzle(self.level.get()))

    def reset(self):
        self.load(Board(self.board.grid))

    # ---------- user mode ----------
    def click(self, event):
        if self.job is not None or not self.playing:
            return
        cell = (event.y // CELL, event.x // CELL)
        if not (0 <= cell[0] < self.board.rows
                and 0 <= cell[1] < self.board.cols):
            return
        if not self.board.is_empty(cell):       # clicked a domino: remove it
            for a, b in self.board.placed:
                if cell in (a, b):
                    self.board.remove(a, b)
                    break
            self.first = None
        elif self.first is None:
            self.first = cell
        else:
            a, b = self.first, cell
            self.first = None
            if self.board.can_place(a, b):
                self.board.place(a, b)
                self.moves += 1
                self.say("Placed %d-%d" % self.board.pair(a, b))
            elif a != b:
                if abs(a[0] - b[0]) + abs(a[1] - b[1]) != 1:
                    self.say("Those cells are not neighbours.")
                else:
                    self.say("Domino %d-%d is already used!"
                             % self.board.pair(a, b))
        if self.board.is_solved():
            self.playing = False
            self.say("Solved in %d moves and %d seconds!"
                     % (self.moves, time.time() - self.started))
        self.draw()

    def undo(self):
        if self.job is None and self.playing and self.board.placed:
            self.board.undo()
            self.first = None
            self.draw()

    # ---------- computer mode ----------
    def computer_solve(self):
        self.reset()
        self.playing = False
        solve = dict(SOLVERS)[self.solver.get()]
        stats = solve(Board(self.board.grid), record=True)
        steps = stats["steps"]
        # long searches skip frames, so the animation is at most ~300 frames
        jump = max(1, len(steps) // 300)
        frames = steps[::jump]
        if frames[-1] != steps[-1]:
            frames.append(steps[-1])
        self.animate(frames, 0, stats)

    def animate(self, frames, i, stats):
        self.board = Board(self.board.grid)
        for a, b in frames[i]:
            self.board.place(a, b)
        self.moves = stats["moves"]
        self.draw()
        if i + 1 < len(frames):
            self.say("Searching... step %d of %d" % (i + 1, len(frames)))
            self.job = self.window.after(self.speed.get(), self.animate,
                                         frames, i + 1, stats)
        else:
            self.job = None
            self.say("%s: %d states, %d moves, %d undos, %.2f ms"
                     % (self.solver.get(), stats["states"], stats["moves"],
                        stats["undos"], stats["time"] * 1000))

    def stop_animation(self):
        if self.job is not None:
            self.window.after_cancel(self.job)
            self.job = None

    def compare(self):
        popup = tk.Toplevel(self.window)
        popup.title("Comparison on this puzzle")
        columns = ["Solver", "States", "Moves", "Undos", "Stored", "Time (ms)"]
        table = ttk.Treeview(popup, columns=columns, show="headings", height=4)
        for name in columns:
            table.heading(name, text=name)
            table.column(name, width=150 if name == "Solver" else 80,
                         anchor="center")
        for name, s in run_all(self.board.grid):
            table.insert("", "end", values=[
                name, s["states"], s["moves"], s["undos"], s["stored"],
                "%.2f" % (s["time"] * 1000)])
        table.pack(padx=10, pady=10)

    # ---------- drawing ----------
    def draw(self):
        self.canvas.delete("all")
        for i, (a, b) in enumerate(self.board.placed):
            self.canvas.create_rectangle(
                a[1] * CELL + GAP, a[0] * CELL + GAP,
                (b[1] + 1) * CELL - GAP, (b[0] + 1) * CELL - GAP,
                fill=COLOURS[i % len(COLOURS)], outline="white", width=2)
        if self.first is not None:
            r, c = self.first
            self.canvas.create_rectangle(
                c * CELL + GAP, r * CELL + GAP, (c + 1) * CELL - GAP,
                (r + 1) * CELL - GAP, outline="#ffd166", width=3)
        for r in range(self.board.rows):
            for c in range(self.board.cols):
                covered = not self.board.is_empty((r, c))
                self.canvas.create_text(
                    c * CELL + CELL // 2, r * CELL + CELL // 2,
                    text=self.board.grid[r][c], font=("Arial", 22, "bold"),
                    fill="#22303c" if covered else "white")
        self.draw_side()

    def draw_side(self):
        biggest = max(max(row) for row in self.board.grid)
        lines = ["Moves: %d" % self.moves,
                 "Placed: %d / %d" % (len(self.board.placed),
                                      self.board.total), "", "Dominoes"]
        for x in range(biggest + 1):
            row = ""
            for y in range(x, biggest + 1):
                row += " -- " if (x, y) in self.board.used else "%d-%d " % (x, y)
            lines.append(row)
        self.side.config(text=self.clock() + "\n" + "\n".join(lines))
        self.lines = lines

    def clock(self):
        if self.playing:
            self.seconds = int(time.time() - self.started)
        return "Time: %02d:%02d" % (self.seconds // 60, self.seconds % 60)

    def tick(self):
        if self.playing:
            self.side.config(text=self.clock() + "\n" + "\n".join(self.lines))
        self.window.after(1000, self.tick)

    def say(self, text):
        self.message.config(text=text)


if __name__ == "__main__":
    window = tk.Tk()
    Game(window)
    window.mainloop()
