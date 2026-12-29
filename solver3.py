# solver3.py - Member 3: Depth-First Branch and Bound
import time
from bound import upper_bound


def solve(board, record=False):
    stats = {"states": 0, "moves": 0, "undos": 0, "stored": 0, "steps": [],
             "pruned": 0}
    best = 0                                    # most dominoes placed so far

    def search(depth):
        nonlocal best
        stats["states"] += 1
        stats["stored"] = max(stats["stored"], depth)
        if record:
            stats["steps"].append(list(board.placed))

        best = max(best, len(board.placed))
        if best == board.total:                 # cannot do better than full
            return True
        a = board.first_empty()
        if a is None:
            return False
        r, c = a

        # Branches 1 and 2: join right, join down
        for b in [(r, c + 1), (r + 1, c)]:
            if board.can_place(a, b):
                board.place(a, b)
                stats["moves"] += 1
                if upper_bound(board) > best:   # BOUND: worth exploring?
                    if search(depth + 1):
                        return True
                else:
                    stats["pruned"] += 1
                board.undo()
                stats["undos"] += 1

        # Branch 3: leave this cell empty
        board.leave_empty(a)
        if upper_bound(board) > best:
            if search(depth + 1):
                return True
        else:
            stats["pruned"] += 1
        board.clear_cell(a)
        return False

    start = time.perf_counter()
    stats["solved"] = search(1)
    stats["time"] = time.perf_counter() - start
    return stats
