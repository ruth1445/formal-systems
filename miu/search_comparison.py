"""Compare bounded MIU search strategies using a shared expansion budget."""
from collections import deque
from dataclasses import dataclass
from heapq import heappush, heappop
from itertools import count
from math import ceil
from typing import Optional
from miu import AXIOM, successors, is_theorem, constructive_proof, valid


@dataclass
class Result:
    method: str
    target: str
    proof: Optional[tuple]
    expanded: int
    peak_frontier: int
    status: str


def heuristic(word, target):
    """Lower bound on steps from suffix length alone (admissible for A*)."""
    n, m = len(word)-1, len(target)-1
    if n > m:
        return ceil((n-m)/2)  # Each shrinking rule removes exactly two symbols.
    steps = 0
    while n < m:
        n = max(1, 2*n)  # A step can at most double a nonempty suffix.
        steps += 1
    return steps


def children(word, max_length):
    # Same tie order for all methods, with doubling first to expose DFS risk.
    return sorted({(w, r) for w, r in successors(word) if len(w) <= max_length},
                  key=lambda p: (p[1] != 'II', p[1], p[0]))


def search(method, target, max_depth=12, max_length=80, budget=5000):
    if method not in ('BFS', 'DFS', 'IDDFS', 'Greedy', 'A*'):
        raise ValueError('Unknown search method')
    if not valid(target) or max_depth < 0 or max_length < 2 or budget < 0:
        raise ValueError('Invalid target or bounds')
    expanded, peak = 0, 0
    limits = range(max_depth+1) if method == 'IDDFS' else [max_depth]
    for limit in limits:
        fifo = deque()
        heap = []
        seq = count()
        best = {AXIOM: 0}
        def push(word, path):
            g = len(path)
            if method in ('Greedy', 'A*'):
                h = (abs(len(word)-len(target)) + abs(word.count('I')-target.count('I'))
                     if method == 'Greedy' else heuristic(word, target))
                heappush(heap, (h if method == 'Greedy' else g+h, next(seq), word, path))
            else:
                fifo.append((word, path))
        push(AXIOM, ())
        while fifo or heap:
            peak = max(peak, len(fifo)+len(heap))
            if heap:
                _, _, word, path = heappop(heap)
            elif method in ('DFS', 'IDDFS'):
                word, path = fifo.pop()
            else:
                word, path = fifo.popleft()
            g = len(path)
            if g != best[word]:
                continue
            if word == target:
                return Result(method, target, path, expanded, peak, 'found')
            if g == limit:
                continue
            if expanded >= budget:
                return Result(method, target, None, expanded, peak, 'budget exhausted')
            expanded += 1
            options = children(word, max_length)
            if method in ('DFS', 'IDDFS'):
                options.reverse()
            for child, rule in options:
                if g+1 < best.get(child, float('inf')):
                    best[child] = g+1
                    push(child, path+((word, rule, child),))
    return Result(method, target, None, expanded, peak, 'bounds exhausted')


def main():
    for target in ('MIU', 'MUIUI', 'M'+'I'*16, 'MU'):
        print(f'\nTarget: {target}')
        print(f"{'Method':<9} {'Steps':>5} {'Expanded':>10} {'Frontier':>10}  Status")
        for method in ('BFS', 'DFS', 'IDDFS', 'Greedy', 'A*'):
            r = search(method, target)
            if r.proof is not None:
                assert all((b, rule) in set(successors(a)) for a, rule, b in r.proof)
                assert r.proof[-1][2] == target if r.proof else target == AXIOM
            steps = len(r.proof) if r.proof is not None else '-'
            print(f'{method:<9} {steps:>5} {r.expanded:>10} {r.peak_frontier:>10}  {r.status}')
        proof = constructive_proof(target)
        print('Exact mathematics:', f'theorem; constructive proof: {len(proof)} steps' if is_theorem(target) else 'impossible by invariant')


if __name__ == '__main__':
    main()
