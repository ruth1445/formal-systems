"""MIU laboratory: rule engine, bounded breadth-first search, and exact proof.

Python 3.9+. Only the standard library is needed. Graphviz's optional `dot`
executable renders the DOT file as a PNG or SVG.
"""
from collections import Counter, deque
from dataclasses import dataclass
import argparse
import shutil
import subprocess
from pathlib import Path

AXIOM = 'MI'


def valid(word):
    return word.startswith('M') and all(c in 'IU' for c in word[1:])


def successors(word):
    """Yield (new word, rule label), including every overlapping match."""
    if not valid(word):
        raise ValueError('Expected M followed by zero or more I/U symbols.')
    if word.endswith('I'):
        yield word + 'U', 'I'
    yield 'M' + word[1:] * 2, 'II'
    for i in range(1, len(word) - 2):
        if word[i:i + 3] == 'III':
            yield word[:i] + 'U' + word[i + 3:], 'III'
    for i in range(1, len(word) - 1):
        if word[i:i + 2] == 'UU':
            yield word[:i] + word[i + 2:], 'IV'


@dataclass
class Search:
    parents: dict
    depths: dict
    edges: list
    length_pruned: bool = False
    node_pruned: bool = False

    def path(self, target):
        """One shortest proof within the explored bounds, or None."""
        if target not in self.parents:
            return None
        steps = []
        while target != AXIOM:
            parent, rule = self.parents[target]
            steps.append((parent, rule, target))
            target = parent
        return list(reversed(steps))


def explore(max_depth=5, max_length=80, max_nodes=10000):
    """BFS with explicit resource limits; the parent links form a tree."""
    if max_depth < 0 or max_length < 2 or max_nodes < 1:
        raise ValueError('Need depth >= 0, length >= 2, nodes >= 1.')
    result = Search({AXIOM: None}, {AXIOM: 0}, [])
    queue = deque([AXIOM])
    seen_edges = set()
    while queue:
        word = queue.popleft()
        depth = result.depths[word]
        if depth >= max_depth:
            continue
        for child, rule in successors(word):
            if len(child) > max_length:
                result.length_pruned = True
                continue
            if child not in result.parents:
                if len(result.parents) >= max_nodes:
                    result.node_pruned = True
                    continue
                result.parents[child] = (word, rule)
                result.depths[child] = depth + 1
                queue.append(child)
            edge = (word, rule, child)
            if edge not in seen_edges:
                result.edges.append(edge)
                seen_edges.add(edge)
    return result


def is_theorem(word):
    """Exact characterization, not a bounded search heuristic."""
    return valid(word) and word.count('I') % 3 != 0


def constructive_proof(target):
    """Construct a proof for every theorem, even beyond the BFS bounds.

    Expand each U in the target into III. The resulting number k of I's
    is not divisible by 3. Choose a power of 2 >= k with the same residue
    modulo 3. Reach it by doubling, then remove 3 I's at a time using
    I, III, IV. Finally convert the appropriate triples into U's.
    """
    if not is_theorem(target):
        return None
    k = target.count('I') + 3 * target.count('U')
    power = 1
    while power < k or power % 3 != k % 3:
        power *= 2
    word = AXIOM
    proof = []

    def step(rule, child):
        nonlocal word
        assert (child, rule) in set(successors(word)), (word, rule, child)
        proof.append((word, rule, child))
        word = child

    while word.count('I') < power:
        step('II', 'M' + word[1:] * 2)
    while word.count('I') > k:
        step('I', word + 'U')
        step('III', word[:-4] + 'UU')
        step('IV', word[:-2])
    i = 1
    for c in target[1:]:
        if c == 'U':
            step('III', word[:i] + 'U' + word[i + 3:])
        i += 1
    assert word == target
    return proof


def write_dot(search, path, full_graph=False):
    """Export BFS tree (default) or explored directed graph to DOT."""
    lines = ['digraph MIU {', '  graph [rankdir=TB, bgcolor="white", pad=0.25, nodesep=0.18, ranksep=0.48];',
             '  node [shape=box, style="rounded,filled", fillcolor="#f0f5fa", color="#64819a", fontname="monospace", fontsize=11];',
             '  edge [color="#8190a0", fontname="sans-serif", fontsize=9, arrowsize=0.65];',
             '  "MI" [fillcolor="#cfe5db", color="#427a64", penwidth=2];']
    for word in search.parents:
        lines.append(f'  "{word}";')
    for depth in sorted(set(search.depths.values())):
        group = '; '.join(f'"{w}"' for w, d in search.depths.items() if d == depth)
        lines.append('  { rank=same; ' + group + '; }')
    edges = search.edges if full_graph else [(p[0], p[1], w) for w, p in search.parents.items() if p is not None]
    for parent, rule, child in edges:
        lines.append(f'  "{parent}" -> "{child}" [label="{rule}"];')
    lines.append('}')
    Path(path).write_text('\n'.join(lines) + '\n', encoding='utf-8')


def print_proof(proof):
    print(AXIOM)
    for _, rule, word in proof:
        print(f'  --[{rule}]--> {word}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--depth', type=int, default=5)
    parser.add_argument('--length', type=int, default=80)
    parser.add_argument('--nodes', type=int, default=10000)
    parser.add_argument('--target', default='MU')
    parser.add_argument('--dot', type=Path, help='Write a Graphviz DOT file')
    parser.add_argument('--graph', action='store_true', help='Include all explored edges rather than first-discovery tree')
    parser.add_argument('--png', type=Path, help='Render to PNG (requires Graphviz dot)')
    args = parser.parse_args()
    result = explore(args.depth, args.length, args.nodes)
    print('New distinct theorems at each depth:')
    for d, count in sorted(Counter(result.depths.values()).items()):
        print(f'  {d}: {count}')
    print(f'Total: {len(result.parents)}; length pruned: {result.length_pruned}; node cap reached: {result.node_pruned}')
    target = args.target
    print(f'\nTarget: {target!r}')
    proof = result.path(target)
    if proof is not None:
        print(f'Found by BFS in {len(proof)} steps within the search bounds:')
        print_proof(proof)
    else:
        print('Not discovered within the chosen search bounds.')
    if not valid(target):
        print('Not a theorem: not of the form M followed by I/U symbols.')
    elif not is_theorem(target):
        print('Impossible: number of I symbols is divisible by 3.')
    else:
        print('Theorem: number of I symbols is not divisible by 3.')
        if proof is None:
            print('Constructive proof (not necessarily shortest):')
            print_proof(constructive_proof(target))
    if args.dot or args.png:
        dot_path = args.dot or args.png.with_suffix('.dot')
        write_dot(result, dot_path, args.graph)
        print(f'Wrote {dot_path}')
        if args.png:
            if not shutil.which('dot'):
                print('Graphviz dot is missing. The DOT file is still available.')
            else:
                subprocess.run(['dot', '-Tpng', str(dot_path), '-o', str(args.png)], check=True)
                print(f'Wrote {args.png}')


if __name__ == '__main__':
    main()
