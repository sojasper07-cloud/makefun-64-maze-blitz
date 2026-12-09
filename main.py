#!/usr/bin/env python3
"""64-Maze Blitz: fastest exact shortest-path solver (Python 3.13, stdlib only).

Bounty: https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142
Input:  T (1..64), then per maze "R C" + R rows of '.' '#' 'S' 'E'.
Output: one line per maze: minimum 4-directional steps S -> E, or -1.

Invocation modes (all supported):
  1. stdin/stdout (public sample check):
       python3 main.py < sample.txt
  2. explicit files:
       python3 main.py /input/1.in /output/1.out
       python3 main.py in.txt            (writes to stdout)
  3. file mode (formal grading): no args, no stdin data, /input/*.in exist
       python3 main.py
     -> reads every /input/<id>.in, writes /output/<id>.out
  4. env vars: INPUT_PATH / OUTPUT_PATH (or INPUT_FILE / OUTPUT_FILE)

Algorithm: whole-grid bitset BFS.
  The grid is one Python int of R*C bits, bit r*C+c = cell (r,c).
  Walkable cells are built with C-accelerated bytes.translate + int(...,2)
  (no per-cell Python loop for the mask).  BFS expands one level at a
  time with a handful of big-int ops (all in C, on ~R*C bits):
      next = ((f<<1)&no_col0 | (f>>1)&no_col_last | (f<<C) | (f>>C))
             & walkable & ~visited
  Each cell is visited once; expansion cost is O(levels) big-int ops,
  not O(cells * 4) Python steps.  Complexity O(R*C) bits of work in C
  plus O(dist) Python-level loop iterations.
"""

import os
import sys

# bytes.translate table: '#' -> '0', everything else that can appear -> '1'.
# Only '.', '#', 'S', 'E' occur; default '1' is safe for those.
_TABLE = bytearray(b"1" * 256)
_TABLE[35] = 48  # '#' -> '0'
_TRANS = bytes(_TABLE)

_MASKS = {}


def _masks(R, C):
    """(full, no_col0, no_col_last) for an R x C grid, cached per shape."""
    key = (R, C)
    m = _MASKS.get(key)
    if m is not None:
        return m
    total = R * C
    full = (1 << total) - 1
    col0 = 0
    col_last = 0
    bit0 = 1
    bit_last = 1 << (C - 1)
    for _ in range(R):
        col0 |= bit0
        col_last |= bit_last
        bit0 <<= C
        bit_last <<= C
    m = (full, full ^ col0, full ^ col_last)
    _MASKS[key] = m
    return m


def _shortest(R, C, walkable, start, target):
    if start == target:
        return 0
    target_bit = 1 << target
    frontier = 1 << start
    visited = frontier
    _, no_col0, no_col_last = _masks(R, C)
    dist = 0
    while frontier:
        dist += 1
        nxt = (
            ((frontier << 1) & no_col0)
            | ((frontier >> 1) & no_col_last)
            | (frontier << C)
            | (frontier >> C)
        ) & walkable & ~visited
        if nxt & target_bit:
            return dist
        if not nxt:
            return -1
        visited |= nxt
        frontier = nxt
    return -1


def solve_bytes(data):
    """Parse the whole batch (bytes) and return the output text."""
    toks = data.split()
    if not toks:
        return ""
    n = len(toks)
    idx = 0
    t = int(toks[idx])
    idx += 1
    out = []
    append = out.append
    for _ in range(t):
        if idx + 1 >= n:
            break
        R = int(toks[idx])
        C = int(toks[idx + 1])
        idx += 2
        walkable = 0
        start = -1
        target = -1
        base = 0  # bit offset of this row: r*C
        for r in range(R):
            row = toks[idx]
            idx += 1
            # Row mask: bit c = 1 iff cell (r,c) is not '#'.
            # translate + reverse + int(...,2) are all C-level.
            row_mask = int(row.translate(_TRANS)[::-1], 2)
            walkable |= row_mask << base
            s = row.find(b"S")
            if s >= 0:
                start = base + s
            e = row.find(b"E")
            if e >= 0:
                target = base + e
            base += C
        if start < 0 or target < 0:
            append("-1")
        else:
            append(str(_shortest(R, C, walkable, start, target)))
    return "\n".join(out) + ("\n" if out else "")


def _solve_file(in_path, out_path):
    with open(in_path, "rb") as f:
        data = f.read()
    result = solve_bytes(data)
    if out_path is None:
        sys.stdout.write(result)
    else:
        os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
        with open(out_path, "w", encoding="ascii") as f:
            f.write(result)


def _file_mode():
    """Grading mode: /input/<id>.in -> /output/<id>.out. Returns True if done."""
    in_dir = "/input"
    if not os.path.isdir(in_dir):
        return False
    names = sorted(fn for fn in os.listdir(in_dir) if fn.endswith(".in"))
    if not names:
        return False
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    for fn in names:
        stem = fn[:-3]  # strip ".in"
        _solve_file(os.path.join(in_dir, fn), os.path.join(out_dir, stem + ".out"))
    return True


def main(argv):
    # 1. Explicit file arguments: main.py <in> [ <out> ]
    if len(argv) >= 3:
        _solve_file(argv[1], argv[2])
        return 0
    if len(argv) == 2:
        _solve_file(argv[1], None)
        return 0
    # 2. Env vars.
    in_env = os.environ.get("INPUT_PATH") or os.environ.get("INPUT_FILE")
    out_env = os.environ.get("OUTPUT_PATH") or os.environ.get("OUTPUT_FILE")
    if in_env:
        _solve_file(in_env, out_env)
        return 0
    # 3. stdin/stdout, unless stdin is an interactive tty (then file mode).
    if not sys.stdin.isatty():
        data = sys.stdin.buffer.read()
        if data.strip():
            sys.stdout.write(solve_bytes(data))
            return 0
        # Empty stdin: fall through to file mode (formal grading).
    # 4. File mode.
    if _file_mode():
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
