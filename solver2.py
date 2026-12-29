# solver2.py - Member 2: Smart Backtracking (fewest options first)
import time


def fewest_options(board):
    """Return the shortest list of choices among all cells and dominoes."""
    choices = {}
    # every empty cell must be covered
    for r in range(board.rows):
        for c in range(board.cols):
            if board.is_empty((r, c)):
                choices[("cell", r, c)] = []
    # every unused domino must be placed somewhere
    biggest = max(max(row) for row in board.grid)
    for x in range(biggest + 1):
        for y in range(x, biggest + 1):
            if (x, y) not in board.used:
                choices[("domino", x, y)] = []
    # add each legal spot to its two cells and to its domino
    for a, b in board.legal_spots():
        choices[("cell", a[0], a[1])].append((a, b))
        choices[("cell", b[0], b[1])].append((a, b))
        x, y = board.pair(a, b)
        choices[("domino", x, y)].append((a, b))
    return min(choices.values(), key=len)       # empty list = dead end


def solve(board, record=False):
    stats = {"states": 0, "moves": 0, "undos": 0, "stored": 0, "steps": []}

    def search(depth):
        stats["states"] += 1
        stats["stored"] = max(stats["stored"], depth)
        if record:
            stats["steps"].append(list(board.placed))

        if board.is_solved():
            return True
        for a, b in fewest_options(board):      # 0 options: loop is skipped
            board.place(a, b)                   # CHOOSE
            stats["moves"] += 1
            if search(depth + 1):               # EXPLORE
                return True
            board.undo()                        # UNDO
            stats["undos"] += 1
        return False

    start = time.perf_counter()
    stats["solved"] = search(1)
    stats["time"] = time.perf_counter() - start
    return stats
