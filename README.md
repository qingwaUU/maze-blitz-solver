# 64-Maze Blitz Solver

[![make.fun](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/qingwaUU/maze-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/qingwaUU/maze-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Fastest Python solver for the [64-Maze Blitz](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) make.fun bounty: shortest path (4-directional steps) from `S` to `E` in up to 64 mazes per batch, or `-1` if unreachable.

## Approach

Two-phase hybrid BFS per maze, picked so each maze shape runs on the method that is fastest for it:

1. **Bitset BFS** — the whole grid is one Python big int (open cells are `1` bits, walls are `0`). Each layer expands the frontier with four shifts (`<<1`, `>>1`, `<<C`, `>>C`) masked against the edge columns and the unvisited set. This is much faster than a cell-by-cell BFS on open grids, where the frontier is wide.
2. **List BFS fallback** — if 320 layers pass with the frontier still non-empty, the maze is a long winding corridor, where big-int shifts are wasted work on a 1-cell frontier. A plain layer-by-layer BFS over a flat grid padded with a `#` border, using Python lists as frontiers and a `bytearray` for visited, finishes it far faster. An open 120x120 grid needs at most 238 layers, so the 320-layer cap never cuts a bitset search short on open ground.

Standard library only, no network. Python 3.13.

## Run

Grading mode (what the bounty uses): place the batch at `/input/<id>.in` and run

```sh
python3 main.py
```

Answers are written to `/output/<id>.out`, one per maze, in input order.

Sample check (piped stdin/stdout, as in the listing):

```sh
python3 main.py < sample.txt
```

## Files

- `main.py` — the solver (single file, everything in it)
- `LICENSE` — MIT
