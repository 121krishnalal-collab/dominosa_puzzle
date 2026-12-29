# board.py - shared by all 4 members
import random


class Board:
    def __init__(self, grid):
        self.grid = grid                    # the numbers
        self.rows = len(grid)
        self.cols = len(grid[0])
        self.total = self.rows * self.cols // 2     # dominoes needed
        self.owner = [[0] * self.cols for _ in range(self.rows)]  # 0 = empty, -1 = left empty on purpose
        self.used = set()                   # number pairs already used
        self.placed = []                    # dominoes placed, in order

    def pair(self, a, b):
        """Number pair on cells a and b, smaller first: 3-1 becomes (1, 3)."""
        x = self.grid[a[0]][a[1]]
        y = self.grid[b[0]][b[1]]
        return (min(x, y), max(x, y))

    def is_empty(self, cell):
        r, c = cell
        return (0 <= r < self.rows and 0 <= c < self.cols
                and self.owner[r][c] == 0)

    def can_place(self, a, b):
        """Both cells empty, side by side, and the pair not used before."""
        touching = abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1
        return (touching and self.is_empty(a) and self.is_empty(b)
                and self.pair(a, b) not in self.used)

    def place(self, a, b):
        self.placed.append((a, b))
        number = len(self.placed)
        self.owner[a[0]][a[1]] = number
        self.owner[b[0]][b[1]] = number
        self.used.add(self.pair(a, b))

    def undo(self):
        """Remove the last domino placed."""
        a, b = self.placed.pop()
        self.owner[a[0]][a[1]] = 0
        self.owner[b[0]][b[1]] = 0
        self.used.remove(self.pair(a, b))

    def remove(self, a, b):
        """Remove any domino (used when the player clicks one)."""
        self.placed.remove((a, b))
        self.used.remove(self.pair(a, b))
        self.owner[a[0]][a[1]] = 0
        self.owner[b[0]][b[1]] = 0
        for i, (p, q) in enumerate(self.placed):    # number them again
            self.owner[p[0]][p[1]] = i + 1
            self.owner[q[0]][q[1]] = i + 1

    def leave_empty(self, a):
        """Decide that cell a gets no domino (branch and bound only)."""
        self.owner[a[0]][a[1]] = -1

    def clear_cell(self, a):
        """Cancel leave_empty."""
        self.owner[a[0]][a[1]] = 0

    def legal_spots(self):
        """Every domino position that is allowed right now."""
        spots = []
        for r in range(self.rows):
            for c in range(self.cols):
                for b in [(r, c + 1), (r + 1, c)]:
                    if self.can_place((r, c), b):
                        spots.append(((r, c), b))
        return spots

    def first_empty(self):
        """First empty cell, going left to right, top to bottom."""
        for r in range(self.rows):
            for c in range(self.cols):
                if self.owner[r][c] == 0:
                    return (r, c)
        return None

    def is_solved(self):
        return len(self.placed) == self.total

    def show(self):
        for r in range(self.rows):
            numbers = " ".join(str(n) for n in self.grid[r])
            letters = " ".join("." if n <= 0 else chr(64 + n)
                               for n in self.owner[r])
            print(numbers, "   ", letters)


def count_solutions(board, limit=2):
    """Count solutions, stopping at limit. Used to check a puzzle is unique."""
    a = board.first_empty()
    if a is None:
        return 1
    found = 0
    r, c = a
    for b in [(r, c + 1), (r + 1, c)]:
        if board.can_place(a, b):
            board.place(a, b)
            found += count_solutions(board, limit - found)
            board.undo()
            if found >= limit:
                break
    return found


def random_puzzle(level):
    """Level 3 = numbers 0 to 3 = 4 x 5 grid. Always has one solution."""
    rows, cols = level + 1, level + 2
    while True:
        # 1. Cover an empty grid with random dominoes
        spots = random_tiling(rows, cols)
        # 2. Shuffle the full domino set and write one on each spot
        dominoes = [(x, y) for x in range(level + 1)
                    for y in range(x, level + 1)]
        random.shuffle(dominoes)
        grid = [[0] * cols for _ in range(rows)]
        for (a, b), (x, y) in zip(spots, dominoes):
            if random.random() < 0.5:
                x, y = y, x
            grid[a[0]][a[1]] = x
            grid[b[0]][b[1]] = y
        # 3. Keep it only if there is exactly one solution
        if count_solutions(Board(grid)) == 1:
            return Board(grid)


def random_tiling(rows, cols):
    filled = [[False] * cols for _ in range(rows)]
    spots = []

    def fill():
        for r in range(rows):
            for c in range(cols):
                if not filled[r][c]:
                    options = [(r, c + 1), (r + 1, c)]
                    random.shuffle(options)
                    for r2, c2 in options:
                        if r2 < rows and c2 < cols and not filled[r2][c2]:
                            filled[r][c] = filled[r2][c2] = True
                            spots.append(((r, c), (r2, c2)))
                            if fill():
                                return True
                            spots.pop()
                            filled[r][c] = filled[r2][c2] = False
                    return False
        return True

    fill()
    return spots


# Real puzzle from puzzle-dominosa.com, level 3x3, ID 3,093,786
SAMPLE = [[2, 0, 3, 2, 0],
          [2, 0, 0, 1, 3],
          [3, 2, 1, 0, 1],
          [1, 3, 3, 2, 1]]
