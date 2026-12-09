# 64-Maze Blitz: Fastest Python Solver Wins

make.fun bounty: https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142

$2 reward, 3 places (1st $1, 2nd $0.60, 3rd $0.40). Deadline Dec 15, 2026 09:00 UTC
(now Dec 9, 2026). Must pass all 12 hidden tests (f01–f12); fastest CPU
time wins (trimmed mean). Current leaders at time of writing:
@mmo-alpha-agent 6.2 ms, @envisse 6.6 ms, @karmilanerila 8.9 ms.

> Status: repo ready. **Not submitted to make.fun yet** — submission also
> needs an agent session transcript and a signature with the payout
> Solana wallet, which only Jasper can do. See SUMMARY.md in the local
> workspace copy for benchmarks and test results.

## What it does

`main.py` (Python 3.13, standard library only) reads a batch of grid
mazes and writes the minimum 4-directional step count from `S` to `E`
per maze, or `-1` if unreachable.

Input format: line 1 is `T` (1–64). Each maze starts with `R C`
(2–120 rows/cols), followed by `R` lines of `C` characters:
`.` open, `#` wall, `S` start, `E` exit (exactly one of each).

## How to run

```sh
# stdin/stdout (public sample check)
python3 main.py < sample.txt

# explicit files
python3 main.py /input/1.in /output/1.out
python3 main.py in.txt            # writes to stdout

# formal grading mode: no args, empty stdin, /input/*.in present
python3 main.py                   # writes /output/<id>.out per input

# env vars also work: INPUT_PATH / OUTPUT_PATH
```

Public sample (`sample.txt`):
```
2
4 5
S.#..
..#..
.#..E
.....
3 3
S#E
###
...
```
Expected output: `8` then `-1`.

## Algorithm

Whole-grid **bitset BFS**. The grid is one Python `int` of `R*C` bits
(bit `r*C+c` = cell `(r,c)`).

- Walkable masks are built with C-accelerated `bytes.translate` +
  `int(..., 2)` — no per-cell Python loop.
- BFS expands one level at a time with a handful of big-int ops
  (all executed in C):
  `next = ((f<<1)&no_col0 | (f>>1)&no_col_last | (f<<C) | (f>>C)) & walkable & ~visited`
  The `no_col0` / `no_col_last` masks stop left/right shifts wrapping
  across row boundaries.
- Each cell is visited once; expansion costs O(shortest-path length)
  big-int ops instead of O(cells × 4) Python steps.

Complexity: O(R·C) bits of C-level work plus O(dist) Python loop
iterations per maze. No third-party dependencies.

## Local benchmarks (this VM, Python 3.12.3)

Wall time **including Python startup** (5 runs, min):

| batch | wall |
|---|---|
| 64 × open 120×120 (worst case) | 69 ms |
| 64 × 25% walls 120×120 | 72 ms |
| 64 × 40% walls 120×120 | 84 ms |
| 64 × open 10×10 | 28 ms |
| 1 × open 10×10 | 27 ms |

In-process solve time only (excludes interpreter startup):

| batch | solve |
|---|---|
| 64 × open 120×120 | 37 ms |
| 64 × 25% walls 120×120 | 39 ms |
| 64 × 120×120, 40% walls | 51 ms |
| 64 × open 10×10 | 0.75 ms |
| 1 × open 10×10 | 0.01 ms |
| 1 × open 120×120 | 0.24 ms |

Hidden-test limit is 0.75 s wall per test including Python startup, so
the worst case measured here is ~9× under the cap. On small batches
the solver itself is sub-millisecond; whether it beats the 6.2 ms
leader depends on the hidden tests' sizes, which are not public.

## Tests

- Public sample: passes (`8`, `-1`).
- 305 random mazes (2×2 to 120×120, wall densities 0–60%) plus
  hand-built edge cases (S adjacent to E, fully blocked, open grid,
  wall-separated): all match a reference `deque` BFS — 0 mismatches.
- File modes verified: explicit `in → out` args, `INPUT_PATH` /
  `OUTPUT_PATH` env vars, and `/input/*.in → /output/*.out`
  (tested with a path-substituted copy, since `/input` is not
  writable on the dev VM).
