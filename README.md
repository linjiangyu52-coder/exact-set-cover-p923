# Packing-Bound IDA Exact Set Cover

[![make.fun competition](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/linjiangyu52-coder/exact-set-cover-p923/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/linjiangyu52-coder/exact-set-cover-p923/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

An entry for the make.fun competition
[Exact Set Cover Benchmark (Python)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918):
for each instance in a batch, the exact minimum number of subsets
covering the universe {0..U-1} (U <= 40, M <= 64), or -1 when some
element is in no subset. Least CPU time wins.

## Method

All on Python-int bitmasks, standard library only:

- Drop empty, duplicate and dominated subsets.
- Greedy max-gain cover for an upper bound.
- Lower bounds: ceil(U / largest subset) and a packing bound
  (elements no two of which share a subset each need their own set),
  computed rarest-first and dynamically.
- Iterative-deepening decision search from the lower bound up,
  branching on the rarest uncovered element, candidates in decreasing
  gain order with dominated and too-small-gain candidates dropped,
  packing-bound pruning inherited from the parent node, and a memo
  of uncovered sets proved impossible for a given depth.

Verified exact against brute force on 3000 random small instances and
against all four public examples in the competition kit
(ex1-brief, ex2-edges, p1-practice, p2-large).

## Run it

The grader layout: reads `/input/<id>.in`, writes `/output/<id>.out`.
With no `/input` file it falls back to stdin -> stdout:

```sh
python3 main.py < sample_in.txt
# 2
# -1
```

## License

MIT — see [LICENSE](LICENSE).
