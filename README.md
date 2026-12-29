# Dominosa Solver

DAA Lab Evaluation 1 (23CSE211). Cover the number grid with dominoes so that
every number pair is used exactly once.

Play:     python game.py
Compare:  python compare.py   (saves results.csv)

Needs Python 3 with Tkinter. No other packages.

| File | Purpose |
|---|---|
| board.py | Grid, rules, puzzle generator |
| solver1.py | Plain backtracking |
| solver2.py | Smart backtracking (fewest options first) |
| bound.py | Upper bound used by solvers 3 and 4 |
| solver3.py | Depth-first branch and bound |
| solver4.py | Best-first branch and bound |
| compare.py | Runs all 4 on the same puzzles |
| game.py | User mode and computer mode |
