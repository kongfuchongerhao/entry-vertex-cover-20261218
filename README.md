# entry-vertex-cover-20261218

[![make.fun · u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/kongfuchongerhao/entry-vertex-cover-20261218/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/kongfuchongerhao/entry-vertex-cover-20261218/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

Exact minimum vertex cover size for a batch of up to 64 graphs, N <= 40.
Dense graphs use bitset branch-and-bound maximum clique on the complement
(Tomita MCS colouring bound); sparse graphs split into components, answer
bipartite components by Koenig's theorem (maximum matching), and run the
clique search degree-ordered on the rest. Identical graphs are cached.

## Run it

```sh
python3 main.py
```

Reads the batch in `/input/<id>.in`, writes one answer per line to
`/output/<id>.out` (override with `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR`).
