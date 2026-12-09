#!/usr/bin/env python3
"""64-Maze Blitz: fastest Python solver.

Two-phase hybrid BFS per maze:
  1. Bitset BFS - the whole grid is one Python big int; each layer expands
     the frontier with four shifts. Very fast on open grids.
  2. List BFS fallback - plain layer-by-layer BFS over a flat grid padded
     with a '#' border, using Python lists as frontiers. Very fast on long
     1-wide winding corridors, where the bitset phase would burn its layer
     budget on huge ints for a 1-cell frontier.

Grading I/O: read the single *.in file in /input, write answers to
/output/<id>.out. Fallback (listing sample check only): if /input holds no
.in file, read stdin and write answers to stdout.
"""

import os
import sys

# Bitset phase stops after this many layers; an open 120x120 grid needs at
# most 238, so anything still running past this is a long corridor, where
# the list BFS below is far cheaper per step.
MAX_BITSET_LAYERS = 320

# Byte translation: open cells ('.', 'S', 'E') -> '1', walls ('#') -> '0',
# so int(row, 2) is the row's bits with the leftmost char most significant.
_TRANS = bytes.maketrans(b".SE#", b"1110")
_HASH = 35  # ord('#')


def solve_maze(rows, R, C):
    """Minimum steps from S to E in one maze, or -1 if unreachable.

    rows: list of R byte strings, each exactly C chars long.
    """
    # --- build the open mask and locate S / E ---------------------------
    open_mask = 0
    s_bit = e_bit = -1
    sr = sc = er = ec = -1
    for r, row in enumerate(rows):
        open_mask |= int(row.translate(_TRANS), 2) << (r * C)
        si = row.find(b"S")
        if si >= 0:
            sr, sc = r, si
            s_bit = r * C + (C - 1 - si)
        ei = row.find(b"E")
        if ei >= 0:
            er, ec = r, ei
            e_bit = r * C + (C - 1 - ei)

    # --- phase 1: bitset BFS --------------------------------------------
    # Bit index of cell (r, c) is r*C + (C-1-c): column C-1 sits at indices
    # 0, C, 2C, ... and column 0 at C-1, 2C-1, ...
    nbits = R * C
    col_last = ((1 << nbits) - 1) // ((1 << C) - 1)  # column C-1 mask
    col0 = col_last << (C - 1)                        # column 0 mask
    not_col_last = ~col_last
    not_col0 = ~col0
    e_mask = 1 << e_bit
    frontier = 1 << s_bit
    unseen = open_mask & ~(1 << s_bit)
    layer = 0
    while frontier and layer < MAX_BITSET_LAYERS:
        layer += 1
        f = ((frontier << 1) & not_col_last) | ((frontier >> 1) & not_col0) \
            | (frontier << C) | (frontier >> C)
        f &= unseen
        if f & e_mask:
            return layer
        unseen ^= f  # f is a subset of unseen, so this removes it
        frontier = f
    if not frontier:
        return -1

    # --- phase 2: list BFS over a '#' padded flat grid ------------------
    W = C + 2
    grid = b"#" * W + b"".join(b"#" + row + b"#" for row in rows) + b"#" * W
    s_idx = (sr + 1) * W + (sc + 1)
    e_idx = (er + 1) * W + (ec + 1)
    visited = bytearray(len(grid))
    visited[s_idx] = 1
    cur = [s_idx]
    dist = 0
    while cur:
        dist += 1
        nxt = []
        append = nxt.append
        for i in cur:
            # Unrolled neighbours: avoids building a tuple per cell in the
            # hot loop (corridor mazes visit each cell once, so this is the
            # whole cost of the fallback phase).
            j = i - 1
            if not visited[j] and grid[j] != _HASH:
                if j == e_idx:
                    return dist
                visited[j] = 1
                append(j)
            j = i + 1
            if not visited[j] and grid[j] != _HASH:
                if j == e_idx:
                    return dist
                visited[j] = 1
                append(j)
            j = i - W
            if not visited[j] and grid[j] != _HASH:
                if j == e_idx:
                    return dist
                visited[j] = 1
                append(j)
            j = i + W
            if not visited[j] and grid[j] != _HASH:
                if j == e_idx:
                    return dist
                visited[j] = 1
                append(j)
        cur = nxt
    return -1


def solve_all(data, skip_empty=False):
    """Parse a whole batch and return the list of answers."""
    lines = data.split(b"\n")
    if lines and lines[-1] == b"":
        lines.pop()
    if skip_empty:
        lines = [ln for ln in lines if ln]
    t = int(lines[0])
    idx = 1
    out = []
    for _ in range(t):
        r, c = lines[idx].split()
        R, C = int(r), int(c)
        idx += 1
        out.append(solve_maze(lines[idx:idx + R], R, C))
        idx += R
    return out


def main():
    try:
        names = [n for n in os.listdir("/input") if n.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = sorted(names)[0]
        with open("/input/" + name, "rb") as fh:
            data = fh.read()
        answers = solve_all(data)
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + name[:-3] + ".out", "wb") as fh:
            fh.write(("\n".join(map(str, answers)) + "\n").encode())
    else:
        # Fallback for the listing's piped sample check only.
        answers = solve_all(sys.stdin.buffer.read(), skip_empty=True)
        sys.stdout.write("\n".join(map(str, answers)) + "\n")


if __name__ == "__main__":
    main()
