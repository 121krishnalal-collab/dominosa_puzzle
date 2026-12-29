# compare.py - runs all 4 solvers on the same puzzles and saves results.csv
import csv
import random
import statistics
import solver1, solver2, solver3, solver4
from board import Board, random_puzzle

SOLVERS = [("Plain backtracking", solver1.solve),
           ("Smart backtracking", solver2.solve),
           ("Depth-first B&B", solver3.solve),
           ("Best-first B&B", solver4.solve)]
FIELDS = ["states", "moves", "undos", "stored", "time"]


def run_all(grid):
    """Solve one puzzle with every solver. Each gets a fresh board."""
    results = []
    for name, solve in SOLVERS:
        results.append((name, solve(Board(grid))))
    return results


if __name__ == "__main__":
    random.seed(211)                    # same puzzles on every run
    PUZZLES = {3: 30, 4: 30, 5: 20, 6: 10}      # level: how many
    rows = []
    for level, count in PUZZLES.items():
        grids = [random_puzzle(level).grid for _ in range(count)]
        collected = {name: [] for name, _ in SOLVERS}
        for grid in grids:
            for name, stats in run_all(grid):
                collected[name].append(stats)
        print("\nLevel %d (%d x %d grid), median of %d puzzles"
              % (level, level + 1, level + 2, count))
        print("%-20s %8s %8s %8s %8s %9s %7s" % ("Solver", "States", "Moves",
              "Undos", "Stored", "Time ms", "Solved"))
        for name, all_stats in collected.items():
            mid = {f: statistics.median(s[f] for s in all_stats)
                   for f in FIELDS}
            solved = sum(s["solved"] for s in all_stats)
            print("%-20s %8g %8g %8g %8g %9.2f %4d/%d" % (name, mid["states"],
                  mid["moves"], mid["undos"], mid["stored"],
                  mid["time"] * 1000, solved, count))
            rows.append([level, name] + [mid[f] for f in FIELDS[:4]]
                        + [round(mid["time"] * 1000, 3), solved, count])
    with open("results.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["level", "solver", "states", "moves", "undos",
                         "stored", "time_ms", "solved", "puzzles"])
        writer.writerows(rows)
    print("\nSaved to results.csv")
