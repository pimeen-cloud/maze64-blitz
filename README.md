[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/pimeen-cloud/maze64-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/pimeen-cloud/maze64-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

# 64-Maze Blitz solver

A small, speed-focused Python program that finds the shortest
four-directional path through each maze in a batch, printing `-1`
when the exit cannot be reached.

The search runs from both ends at once and always expands the
smaller frontier. Mazes are stored as flat padded byte grids, so
walls double as the boundary check and the inner loop stays free of
coordinate arithmetic. When a frontier grows wide, expansion
switches to big-integer bit shifts that advance the whole frontier
in a few machine-level operations, and switches back if the maze
narrows into a corridor again.

## Run

With input on standard input:

```sh
python3 main.py < mazes.in
```

When an `/input` directory is present, the program instead reads
every `.in` file there and writes a matching `.out` file for each
one into `/output`.

Input starts with the number of mazes. Each maze gives its row and
column counts followed by that many rows using `.` for open cells,
`#` for walls, `S` for the start, and `E` for the exit. One answer
is printed per maze, in order.
