# Structural abstraction: a GEB tangent

**Question:** Does explicitly supervising relational structure improve a small token predictor's ability to recognize isomorphic graphs it has never seen?

Two undirected graphs are isomorphic if relabeling their vertices makes their edges identical. We encode each seven-vertex graph as 21 binary edge tokens. Pairs contain independent random relabelings. Half are isomorphic; the negatives have matching degree sequences but distinct structures. NetworkX's graph atlas provides one representative per isomorphism class. Entire classes are split between training and held-out evaluation.

- A: causal Transformer with next-token loss (including a separately weighted final yes/no token).
- B: same initialization, architecture, data, minibatches and number of optimizer steps, plus an auxiliary prediction loss for distance histograms and triangle count.
- Both models receive supervised yes/no labels as part of their sequences. B receives additional deterministic structural targets, not additional graph examples.
- Report accuracy and positive/negative recall on held-out graph classes; compare with chance (50%) and a symbolic signature equality heuristic. Exact graph isomorphism is the 100% oracle by construction, not a learned baseline.

## Run locally

From the repository root, using a Python environment with CPU PyTorch and NetworkX:

    python -m pip install torch networkx
    python structural_abstraction/experiment.py --steps 20 --size 400 --seeds 1

For the pilot:

    python structural_abstraction/experiment.py --steps 200 --size 2000 --seeds 3

The script uses two CPU threads and no pretrained weights. No external dataset downloads beyond dependencies. The graph atlas is bundled in NetworkX.

## Interpret cautiously

B is a relationally supervised learner, not a full world model. It has extra supervision, so any advantage cannot establish that world models are better than language models. The supplied graph invariants are not a complete isomorphism test; a model may learn a shortcut based on them. This pilot tests recognition, not cross-world prediction or understanding. Held-out graph classes prevent exact graph-class memorization but do not prevent all shared structural motifs. A small or null effect may reflect the tiny model or training budget.

## Stop here

Run the smoke test, then the three-seed pilot once. Record the results and limitations in a few lines. If both models are near chance, record the inconclusive result instead of tuning indefinitely. Do not add architecture sweeps, interpretability analyses or a UI for this tangent. Return to GEB.

Status: implementation added; training results not yet verified.
