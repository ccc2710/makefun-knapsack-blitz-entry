#!/usr/bin/env python3
"""0/1 Knapsack Blitz: fastest exact solver.

Reads one batch of 0/1 knapsack cases and writes the exact optimum for
each. Every case meets at least one of four bounds, so each case is
solved with the cheapest exact method for its shape:

- every usable item fits: take them all;
- at most 30 usable items: meet in the middle;
- n * capacity <= 2,000,000: dynamic programming over capacity;
- n * total value <= 2,000,000: dynamic programming over value;
- otherwise: a nondominated (weight, value) frontier, always correct.

Both dynamic programs update a whole row with C-level map/max/min
calls instead of Python loops, which is what makes the 1.2M-cell
shapes fast enough for the 1.6 s caps.
"""

import os
import sys
from bisect import bisect_right
from itertools import repeat
from operator import add

CELL_LIMIT = 2_000_000
MITM_LIMIT = 30


def load_batch():
    """Return (raw input bytes, output path or None).

    The grader hands the batch as /input/<id>.in and expects the
    answers in /output/<id>.out. With no /input file present, read
    stdin and write stdout instead (handy for local checks).
    """
    src_dir = os.environ.get("KS_INPUT_DIR", "/input")
    dst_dir = os.environ.get("KS_OUTPUT_DIR", "/output")
    if os.path.isdir(src_dir):
        entries = sorted(os.listdir(src_dir))
        if entries:
            first = entries[0]
            with open(os.path.join(src_dir, first), "rb") as handle:
                blob = handle.read()
            stem = first.rsplit(".", 1)[0]
            os.makedirs(dst_dir, exist_ok=True)
            return blob, os.path.join(dst_dir, stem + ".out")
    return sys.stdin.buffer.read(), None


def parse_cases(blob):
    """Split the batch into (capacity, [(weight, value), ...]) cases."""
    toks = blob.split()
    if not toks:
        return []
    total = int(toks[0])
    idx = 1
    batches = []
    for _ in range(total):
        n = int(toks[idx])
        cap = int(toks[idx + 1])
        idx += 2
        pairs = [
            (int(toks[idx + 2 * i]), int(toks[idx + 2 * i + 1]))
            for i in range(n)
        ]
        idx += 2 * n
        batches.append((cap, pairs))
    return batches


def subset_sums(pairs):
    """All (weight, value) subset totals of a short item list."""
    totals = [(0, 0)]
    for w, v in pairs:
        totals += [(tw + w, tv + v) for tw, tv in totals]
    return totals


def meet_middle(cap, pairs):
    """Exact optimum by splitting the items into two halves."""
    mid = len(pairs) // 2
    first = subset_sums(pairs[:mid])
    second = sorted(subset_sums(pairs[mid:]))
    # Keep only the Pareto-optimal second-half totals: weight rising,
    # value strictly rising, so a binary search finds the best partner.
    keep_w = []
    keep_v = []
    best = -1
    for w, v in second:
        if v > best:
            best = v
            keep_w.append(w)
            keep_v.append(v)
    ans = 0
    for w, v in first:
        if w > cap:
            continue
        j = bisect_right(keep_w, cap - w) - 1
        if j >= 0:
            got = v + keep_v[j]
            if got > ans:
                ans = got
    return ans


def dp_over_capacity(cap, pairs):
    """table[c] = best value fitting in capacity c, row updated in C."""
    table = [0] * (cap + 1)
    for w, v in pairs:
        bumped = map(add, table[: cap + 1 - w], repeat(v))
        table[w:] = list(map(max, table[w:], bumped))
    return table[cap]


def dp_over_value(cap, pairs):
    """table[v] = lightest weight reaching exactly value v, row in C."""
    total_v = sum(v for _, v in pairs)
    heavy = 10 ** 30
    table = [heavy] * (total_v + 1)
    table[0] = 0
    for w, v in pairs:
        bumped = map(add, table[: total_v + 1 - v], repeat(w))
        table[v:] = list(map(min, table[v:], bumped))
    best = 0
    for v in range(total_v, -1, -1):
        if table[v] <= cap:
            best = v
            break
    return best


def pareto_frontier(cap, pairs):
    """Nondominated (weight, value) frontier, built item by item."""
    frontier = [(0, 0)]
    for w, v in pairs:
        extra = [(fw + w, fv + v) for fw, fv in frontier if fw + w <= cap]
        merged = sorted(frontier + extra)
        kept = []
        best = -1
        for fw, fv in merged:
            if fv > best:
                best = fv
                kept.append((fw, fv))
        frontier = kept
    return frontier[-1][1] if frontier else 0


def solve_one(cap, pairs):
    """Exact optimum for one case, picking the cheapest method."""
    usable = [(w, v) for w, v in pairs if w <= cap and v > 0]
    if not usable:
        return 0
    total_w = sum(w for w, _ in usable)
    total_v = sum(v for _, v in usable)
    if total_w <= cap:
        return total_v
    n = len(usable)
    if n <= MITM_LIMIT:
        return meet_middle(cap, usable)
    if n * cap <= CELL_LIMIT:
        return dp_over_capacity(cap, usable)
    if n * total_v <= CELL_LIMIT:
        return dp_over_value(cap, usable)
    return pareto_frontier(cap, usable)


def main():
    blob, target = load_batch()
    answers = [str(solve_one(cap, pairs)) for cap, pairs in parse_cases(blob)]
    text = "".join(a + "\n" for a in answers)
    if target is None:
        sys.stdout.write(text)
    else:
        with open(target, "w") as handle:
            handle.write(text)


if __name__ == "__main__":
    main()
