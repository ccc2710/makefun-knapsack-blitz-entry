# 0/1 Knapsack Blitz — Fastest Exact Solver

![0/1 Knapsack Blitz](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)
![Rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/ccc2710/makefun-knapsack-blitz-entry/rank.svg)
![Reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/ccc2710/makefun-knapsack-blitz-entry/reward.svg)

Entry for the [0/1 Knapsack Blitz bounty on make.fun](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313): an exact 0/1 knapsack solver in a single Python 3.13 file, standard library only. It reads a batch of cases from `/input/<id>.in` and writes one exact maximum value per case to `/output/<id>.out`.

## Strategy

Every case meets one of four bounds, so each case picks the cheapest exact method for its shape: take-all when every usable item fits, meet-in-the-middle when there are at most 30 usable items, a DP over capacity when `n × W ≤ 2,000,000`, or a DP over value when `n × total value ≤ 2,000,000`. Both DPs run on C-speed `map`/`max`/`min` over lists instead of Python loops. Full reasoning, the dominance-pruning trap we caught in testing, and the measured times are in [STRATEGY.md](STRATEGY.md).

## Run

```sh
python3.13 main.py   # reads /input/<id>.in, writes /output/<id>.out
```

## Verification

- All 4 public examples pass byte-for-byte against `examples/reference/` (slowest, the 20-case practice test, runs in ~0.11 s including interpreter start).
- 300 random small cases match brute force exactly.
- Generated batches mimicking every hidden-test kind in `RULES.txt` (16 edge cases, 1,500 small cases, 3 × 15,000-item all-fit cases, N = 20,000 sparse and W = 60 cases, 40 mixed cases, 3 meet-in-the-middle cases, N = 150 / W = 8,000, 20 medium cases, 2 × N = 500 value-DP cases) all match independent references and run in 0.03–0.14 s each on this machine, against 1.0–1.6 s caps.
