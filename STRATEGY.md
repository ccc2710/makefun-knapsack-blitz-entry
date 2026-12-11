# Knapsack Blitz — strategy note

## The task

One Python 3.13 program, standard library only. It reads a batch of
0/1 knapsack cases from `/input/<id>.in` (note: a file, not stdin —
stdin is closed and stdout is not read) and writes one exact maximum
total value per case to `/output/<id>.out`. Every case meets at least
one of four bounds:

1. `n × W ≤ 2,000,000` — DP over capacity is fast.
2. `n × total value ≤ 2,000,000` — DP over value is fast.
3. `n ≤ 30` — meet in the middle is fast.
4. total usable weight `≤ W` — take everything.

(`n` counts usable items: weight `≤ W`, value `> 0`.)

## Method choice (per case)

- Drop items heavier than `W` and items of value 0 (they can never
  help). If the usable items' total weight fits in `W`, answer their
  total value.
- `n ≤ 30`: meet in the middle (split in half, enumerate subsets,
  sort + prune the second half, binary-search the best partner).
- Else pick the cheaper DP by estimated cells: capacity DP when
  `n × W ≤ 2,000,000`, value DP when `n × total value ≤ 2,000,000`.
- Fallback (unreachable under the bounds): a nondominated
  (weight, value) frontier built item by item — always correct and
  never allocates a giant array.

## Speed: why the DPs are fast

A textbook Python loop over 1.2M DP cells costs ~0.5 s on a laptop
and 4–5× that on the grader — too close to the 1.6 s caps. Both DPs
therefore update a whole row with C-level calls:

```python
dp[w:] = list(map(max, dp[w:], map(add, dp[:lim], repeat(v))))
```

`map` + built-in `max`/`min` + `int.__add__` run in C, so the
heaviest hidden-test shape (N = 150, W = 8,000 → 1.2M cells) takes
~0.10 s end to end here, ~0.5 s worst case on the grader.

## A trap we caught in testing

Single-item dominance pruning is **wrong** for 0/1 knapsack: an item
can be dominated by another yet still belong in the optimum
*alongside* it — e.g. items (4, 40) and (6, 30) with W = 10 score
70 together, but pruning (6, 30) as "dominated" gives 40. The first
draft had this bug; the public examples caught it (ex1: 40 vs 70),
so the pruning was removed entirely. The four-bound method choice
already makes every hidden shape fast without it.

## Measured times (this machine, re-authored solver, incl. interpreter start)

| hidden-test shape | time | cap |
|---|---:|---:|
| 16 edge cases | 0.03 s | 1.0 s |
| 1,500 small cases | 0.05 s | 1.5 s |
| 3 × 15,000 items, all fit | 0.10 s | 1.5 s |
| N = 20,000, W = 4,000 (250 usable) | 0.16 s | 1.5 s |
| 40 mixed cases | 0.04 s | 1.5 s |
| 3 meet-in-the-middle cases (N = 26/28/30) | 0.17 s | 1.6 s |
| N = 150, W = 8,000 | 0.20 s | 1.6 s |
| N = 20,000, W = 60 | 0.03 s | 1.6 s |
| 20 cases, N ≈ 100, W ≈ 650 | 0.19 s | 1.6 s |
| 2 × N = 500, values 1–4 | 0.15 s | 1.6 s |
| public practice (20 cases) | 0.19 s | 1.6 s |

Correctness: 4 official examples byte-for-byte; 300 random small cases
match brute force; 60 capacity-DP cases and 60 value-DP cases match
independent reference DPs (plain Python loops); 100 Pareto-fallback
cases match brute force; the (4, 40) + (6, 30) dominance trap scores 70.
