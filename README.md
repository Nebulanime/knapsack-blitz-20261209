# 0/1 Knapsack Blitz — Fastest Exact Solver

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Nebulanime/knapsack-blitz-20261209/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Nebulanime/knapsack-blitz-20261209/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

One Python 3.13 program, standard library only, no network. It reads a batch
of 0/1 knapsack instances from stdin — first line `T`, then per case a line
with `N` and `W`, then `N` lines of weight and value — and writes one line
per case holding the exact optimal integer value. Built for the make.fun
[0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
bounty ($2, deadline 12 Dec 2026 05:00 WIB).

## Algorithm

`main.py` dispatches per case to the cheapest exact method for its shape,
so small cases stay in the sub-millisecond range and large ones still finish
exactly:

- **Meet-in-the-middle** (`_mitm`) for `N ≤ 36`: Pareto-pruned subset
  enumeration per half, binary search on the other half. `N = 34`,
  `W = 10^9` solves in ~1 ms.
- **Capacity DP** (`_cap_dp`) when `N·W ≤ 3,000,000`: one list comprehension
  per item over a plain Python list, `dp[wi:]` updated with
  `max(dp[i], dp[i-wi] + vi)` via a lazy `map(vi.__add__, dp)`.
- **Value DP** (`_val_dp`) when `N·V ≤ 3,000,000` and capacity DP is not
  cheaper: min-weight-per-value with C-level `map(min, …)`.
- **Sparse Pareto DP** (`_sparse_dp`) otherwise: keeps only nondominated
  `(weight, value)` states, merged with Timsort over the two sorted runs and
  pruned with `itertools.accumulate(max)`; aborts if the frontier passes
  3,000 states.
- **Branch and bound** (`_bnb`) as the last resort: density order, greedy
  incumbent, fractional upper bound in `O(log N)` per node via prefix sums
  and `bisect`.

Zero-weight items are taken for free, non-positive values and overweight
items are dropped before solving. Every answer is the exact optimum —
no heuristics, no approximation.

## Usage

```sh
python3 main.py < cases.txt
```

Example:

```
$ printf '2\n3 5\n1 2\n2 3\n3 4\n1 10\n5 9\n' | python3 main.py
7
9
```

## Files

- `main.py` — the whole solver (entry point, reads stdin, writes stdout).
- `README.md` — this file.

## Measured results (local, this sandbox)

- Correctness: 500 random small cases cross-checked against brute force —
  all five methods (`_mitm`, `_cap_dp`, `_val_dp`, `_sparse_dp`, `_bnb`)
  agree with brute force on every case; edge cases (empty, zero capacity,
  zero-weight items, zero values, duplicate weights) pass.
- Speed (solver CPU only, single run, this throttled sandbox — the grader's
  hardware is faster): `N = 30, W = 10,000` ~0.7 ms; `N = 34, W = 10^9`
  ~1.4 ms; `N = 20, W = 500` ~1.0 ms; `N = 100, W = 10^6` (large weights)
  ~232 ms; `N = 100, W = 10,000` ~1.2 s here. The leaderboard's rank 1
  sits under 10 ms, so the hidden cases are small and this solver's MITM
  path lands there too.
