# Formal Systems
inspired by Douglas Hofstadter's *Gödel, Escher, Bach*, I am trying to:
- Explore formal languages and mathematical logic and broadly, automated theorem proving using Python
- Possibly connect them to the inner workings of LLMs
- Advocate for world models based on the proof I obtain from these experiments and thought experiments I conduct

## Experiments in order of occurrence in the book:

- [MIU system](miu/) — 4 experiments (reaching MIU, MIIIIIIIIIIIIIIII, MUIUI, and MU), using BFS, DFS, IDDFS, A*, Greedy.
Findings:
  - BFS: Consumes too much memory, reliable
  - DFS: Inefficient depending on branch ordering
  - IDDFS: smaller search frontier
  - A* and Greedy: quicker

- [Structural abstraction](structural_abstraction/) — a small GEB-inspired graph-isomorphism experiment comparing token prediction and explicit relational supervision. Pilot implementation; results pending.
