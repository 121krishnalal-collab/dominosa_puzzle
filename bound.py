# bound.py - used by both branch and bound solvers (Members 3 and 4)


def upper_bound(board):
    """The most dominoes this board could ever reach. Never too low."""
    empty = 0
    for row in board.owner:
        empty += row.count(0)
    # different unused dominoes that still have at least one legal spot
    possible = set()
    for a, b in board.legal_spots():
        possible.add(board.pair(a, b))
    return len(board.placed) + min(empty // 2, len(possible))
