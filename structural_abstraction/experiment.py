"""Controlled graph-isomorphism pilot. Python 3.10+, CPU."""
import argparse
from collections import defaultdict
from itertools import combinations
import random
import networkx as nx
import torch
from torch import nn
import torch.nn.functional as F

N = 7
EDGES = list(combinations(range(N), 2))
E = len(EDGES)

def pools(seed=42):
    groups = defaultdict(list)
    for g in nx.graph_atlas_g():
        if len(g) == N and nx.is_connected(g):
            groups[tuple(sorted(dict(g.degree()).values()))].append(g)
    train, test = [], []
    rng = random.Random(seed)
    for key in sorted(groups):
        gs = groups[key]
        if len(gs) < 4:
            continue
        rng.shuffle(gs)
        k = max(2, len(gs) // 3)
        train.append(gs[k:])
        test.append(gs[:k])
    return train, test

def signature(g):
    distances = dict(nx.all_pairs_shortest_path_length(g))
    return [sum(distances[a][b] == d for a, b in EDGES) / E
            for d in range(1, N)] + [sum(nx.triangles(g).values()) / 105]

def dataset(groups, size, seed):
    rng = random.Random(seed)
    rows, features = [], []
    labels = [i % 2 for i in range(size)]
    rng.shuffle(labels)
    for label in labels:
        group = rng.choice(groups)
        a, b = rng.sample(group, 2)
        if label:
            b = a
        def encode(g):
            p = rng.sample(range(N), N)
            return [int(g.has_edge(p[i], p[j])) for i, j in EDGES]
        rows.append(encode(a) + [2] + encode(b) + [2, 3 + label])
        features.append([signature(a), signature(b)])
    return torch.tensor(rows), torch.tensor(features, dtype=torch.float32)

class Model(nn.Module):
    def __init__(self):
        super().__init__()
        self.embed = nn.Embedding(5, 32)
        self.pos = nn.Parameter(torch.randn(2 * E + 2, 32) * .02)
        self.encoder = nn.TransformerEncoder(nn.TransformerEncoderLayer(
            32, 4, 64, dropout=0, batch_first=True), 2)
        self.head = nn.Linear(32, 5)
        self.aux = nn.Linear(32, N)

    def forward(self, x):
        mask = torch.ones(x.size(1), x.size(1), dtype=torch.bool, device=x.device).triu(1)
        h = self.encoder(self.embed(x) + self.pos[:x.size(1)], mask=mask)
        return self.head(h), self.aux(h[:, [E, 2 * E + 1]])

def train_model(data, features, steps, seed, aux_weight):
    torch.manual_seed(seed)
    model = Model()
    opt = torch.optim.AdamW(model.parameters(), lr=.001)
    rng = torch.Generator().manual_seed(seed + 1000)
    model.train()
    for _ in range(steps):
        idx = torch.randint(len(data), (32,), generator=rng)
        seq = data[idx]
        logits, aux = model(seq[:, :-1])
        lm = F.cross_entropy(logits[:, :-1].reshape(-1, 5), seq[:, 1:-1].reshape(-1))
        answer = F.cross_entropy(logits[:, -1], seq[:, -1])
        loss = lm + answer + aux_weight * F.mse_loss(aux, features[idx])
        opt.zero_grad()
        loss.backward()
        opt.step()
    return model

@torch.no_grad()
def evaluate(model, data):
    model.eval()
    pred = torch.cat([model(x[:, :-1])[0][:, -1, 3:5].argmax(1) + 3
                      for x in data.split(128)])
    truth = data[:, -1]
    return [(pred == truth).float().mean().item(),
            (pred[truth == 4] == 4).float().mean().item(),
            (pred[truth == 3] == 3).float().mean().item()]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--steps', type=int, default=200)
    p.add_argument('--size', type=int, default=2000)
    p.add_argument('--seeds', type=int, default=3)
    args = p.parse_args()
    torch.set_num_threads(2)
    train, test = pools()
    data, features = dataset(train, args.size, 11)
    seen, _ = dataset(train, 400, 12)
    held, held_features = dataset(test, 400, 13)
    print(f'Graph types: {sum(map(len, train))} train / {sum(map(len, test))} held out')
    print(f'Parameters per model: {sum(p.numel() for p in Model().parameters()):,}')
    sig_pred = (held_features[:, 0] == held_features[:, 1]).all(1)
    print(f'Symbolic signature baseline (held out): {(sig_pred == (held[:, -1] == 4)).float().mean():.3f}')
    print('Chance: 0.500. Metrics: accuracy / positive recall / negative recall')
    results = defaultdict(list)
    for seed in range(args.seeds):
        for name, weight in [('A-token', 0.), ('B-structural', 2.)]:
            model = train_model(data, features, args.steps, seed, weight)
            s, h = evaluate(model, seen), evaluate(model, held)
            results[name].append(h[0])
            print(f'{seed=} {name}: seen {s[0]:.3f}; held {h[0]:.3f} / {h[1]:.3f} / {h[2]:.3f}', flush=True)
    for name, scores in results.items():
        print(f'{name} mean held accuracy: {sum(scores)/len(scores):.3f}')

if __name__ == '__main__':
    main()
