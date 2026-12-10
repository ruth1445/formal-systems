# Search algorithm experiment

Run `python3 search_comparison.py` from the miu directory (Python 3.9+).

Limits: 5,000 expansions per search, depth 12, string length 80. All algorithms share the same successor ordering (Rule II first). Expansion counts include repeated expansions during iterative deepening. Frontier size is a count of pending entries, not total memory usage.

| Target | BFS | DFS | IDDFS | Greedy | A* |
|---|---:|---:|---:|---:|---:|
| MIU | 2 | 5000* | 1 | 1 | 2 |
| MUIUI | 22 | 5000* | 16 | 16 | 9 |
| M + 16 I symbols | 11 | 4 | 14 | 4 | 7 |
| MU | 5000* | 5000* | 5000* | 5000* | 5000* |

*Budget exhausted, not a proof of impossibility. All successful paths had shortest lengths in these examples (1, 4, 4 respectively), but DFS and greedy do not guarantee shortest proofs generally.

Peak frontier entries for MU: BFS 60,298; DFS 399; IDDFS 240; greedy 4,145; A* 6,343. These are not total memory measurements.

A* uses an admissible length-based lower bound: each shrinking rule removes two symbols and each growing rule at most doubles a nonempty suffix. Greedy uses absolute differences in length and I count, not a guaranteed lower bound. Results depend on the chosen heuristic, tie-breaking, targets and resource limits.

The invariant I-count modulo 3 proves MU impossible independently of all five searches. The constructive proof function provides a derivation for every valid target with a nonzero I-count residue modulo 3, without requiring exhaustive search. This is an exact mathematical characterization specific to MIU, not a general theorem-proving algorithm.
