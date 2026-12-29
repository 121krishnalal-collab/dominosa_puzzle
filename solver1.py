# solver1.py - Member 1: Plain Backtracking
import time


def solve(board, record=False):
    stats = {"states": 0, "moves": 0, "undos": 0, "stored": 0, "steps": []}

    def search(depth):
        stats["states"] += 1
        stats["stored"] = max(stats["stored"], depth)
        if record:
            stats["steps"].append(list(board.placed))   # for the animation

        a = board.first_empty()
        if a is None:                           # no empty cell: solved
            return True
        r, c = a
        for b in [(r, c + 1), (r + 1, c)]:      # try right, then down
            if board.can_place(a, b):
                board.place(a, b)               # CHOOSE
                stats["moves"] += 1
                if search(depth + 1):           # EXPLORE
                    return True
                board.undo()                    # UNDO
                stats["undos"] += 1
        return False                            # both failed: go back

    start = time.perf_counter()
    stats["solved"] = search(1)
    stats["time"] = time.perf_counter() - start
    return stats
