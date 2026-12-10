# MIU system

An implementation of the formal system introduced in Douglas Hofstadter's *Gödel, Escher, Bach*. The objective is to investigate what can and cannot be derived from an axiom using four inference rules.

## Rules

Alphabet: M, I, U. Axiom: `MI`.

| Rule | Transformation |
| --- | --- |
| I | Append U if the string ends in I. |
| II | Duplicate everything after the initial M. |
| III | Replace any III with U. |
| IV | Delete any UU. |

## Derivation tree

![Breadth-first derivation tree through depth 3](derivation_tree.svg)

The tree records the first discovery of each theorem by breadth-first search. The full derivation structure is a directed graph; the same theorem may be reached by different paths.

## Run

Python 3.9+; no external Python packages are needed.

```sh
cd miu
python3 miu.py --depth 5 --target MUIUI
python3 miu.py --depth 7 --target MU
python3 -m unittest -v
```

Install Graphviz (on macOS: `brew install graphviz`) to render PNG files. DOT export works without Graphviz.

```sh
python3 miu.py --depth 3 --png derivation_tree.png
python3 miu.py --depth 4 --graph --dot derivation_graph.dot
```

## Experiment

With maximum string length 80 and node cap 10,000:

| Depth | Newly discovered theorems |
| --- | ---: |
| 0 | 1 |
| 1 | 2 |
| 2 | 3 |
| 3 | 5 |
| 4 | 14 |
| 5 | 44 |
| 6 | 213 |
| 7 | 1444 |

Total: 1,726. Length pruning occurs at depth 7, so this is a bounded result, not an exhaustive count for that depth.

## Why MU is impossible

Let n be the number of I symbols. The rules either preserve n, double n, or subtract 3. The initial value is 1. Modulo 3, doubling swaps residues 1 and 2, and the other operations preserve the residue. Therefore n never becomes divisible by 3. MU contains zero I symbols and is impossible.

In fact, this condition is sufficient as well: a word of the form M followed only by I and U is derivable if and only if its I count is not divisible by 3. For a target word, replace its U symbols with triples of I to obtain k I symbols. Choose a power of two at least k with the same nonzero remainder modulo 3, reach it by Rule II, and remove triples of I using Rules I, III and IV. Then use Rule III to convert the desired triples to U. The constructive proof function implements this procedure.

A failed bounded search is not a proof of impossibility. The invariant and constructive proof provide the exact characterization.

## Files

- `miu.py`: inference engine, search, exact theorem test, constructive proof, CLI and graph export.
- `test_miu.py`: tests of rules, invariant, shortest bounded paths, and constructive proof.
- `derivation_tree.dot`: original Graphviz source.
- `derivation_tree.svg`: browser-friendly visualization of the same depth-3 tree.
