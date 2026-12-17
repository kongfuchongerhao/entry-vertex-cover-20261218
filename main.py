"""Exact minimum vertex cover size for a batch of undirected graphs.

Minimum vertex cover = N - maximum independent set, and a maximum
independent set of G is a maximum clique of the complement graph.
Dense graphs go straight to a bitset branch-and-bound clique search
(Tomita MCS style): greedy colouring of the candidate set gives the
upper bound, vertices branch from the highest colour class down, and
a candidate set colouring with one vertex per class is itself a
clique. Sparse graphs split into connected components first; a
bipartite component is answered by Koenig's theorem (size of a
maximum matching), and a non-bipartite component uses the same
clique search with vertices reordered by ascending degree, which
prunes far better when the complement is dense. Adjacency is one
Python int bitmask per vertex throughout, identical graphs in a
batch are answered from a cache, and parsing is a single
map(int, split) sweep over the whole file.
"""

import os
from glob import glob


def _clique_cover(n, adj, order):
    """Cover size via maximum clique of the complement graph."""
    full = (1 << n) - 1
    if order:
        verts = sorted(range(n), key=lambda v: adj[v].bit_count())
        pos = [0] * n
        for i, v in enumerate(verts):
            pos[v] = i
        cadj = [0] * n
        for i, v in enumerate(verts):
            a = adj[v]
            mm = 0
            while a:
                b = a & -a
                a &= ~b
                mm |= 1 << pos[b.bit_length() - 1]
            cadj[i] = full & ~mm & ~(1 << i)
    else:
        cadj = [full & ~adj[v] & ~(1 << v) for v in range(n)]
    # Greedy clique lower bound from a few starting vertices.
    best = 0
    for s in range(n if n < 6 else 6):
        cand = cadj[s]
        size = 1
        while cand:
            b = cand & -cand
            size += 1
            cand &= cadj[b.bit_length() - 1]
        if size > best:
            best = size

    def expand(size, cand):
        nonlocal best
        # Greedy colouring: each class is a maximal set of pairwise
        # non-adjacent candidates, so a clique meets each class at
        # most once and class index + 1 bounds any clique through a
        # vertex of that class within the not-yet-branched remainder.
        classes = []
        p = cand
        while p:
            avail = p
            cls = 0
            while avail:
                b = avail & -avail
                cls |= b
                p &= ~b
                avail &= ~b
                avail &= ~cadj[b.bit_length() - 1]
            classes.append(cls)
        if len(classes) == cand.bit_count():
            # One vertex per class: the candidate set is a clique.
            if size + len(classes) > best:
                best = size + len(classes)
            return
        for ci in range(len(classes) - 1, -1, -1):
            if size + ci + 1 <= best:
                return
            cls = classes[ci]
            while cls:
                b = cls & -cls
                cls &= ~b
                new_cand = cand & cadj[b.bit_length() - 1]
                if new_cand:
                    expand(size + 1, new_cand)
                elif size + 1 > best:
                    best = size + 1
                cand &= ~b
                if size + ci + 1 <= best:
                    return

    expand(0, full)
    return n - best


def _comp_cover(comp, adj):
    """Cover size of one connected component (vertex mask comp)."""
    verts = []
    m = comp
    while m:
        b = m & -m
        m &= ~b
        verts.append(b.bit_length() - 1)
    k = len(verts)
    idx = {v: i for i, v in enumerate(verts)}
    la = [0] * k
    for i, v in enumerate(verts):
        a = adj[v] & comp
        mm = 0
        while a:
            b = a & -a
            a &= ~b
            mm |= 1 << idx[b.bit_length() - 1]
        la[i] = mm
    # Bipartite check; if bipartite, Koenig: cover = max matching.
    color = [-1] * k
    bip = True
    for s in range(k):
        if color[s] >= 0:
            continue
        color[s] = 0
        stack = [s]
        while stack and bip:
            v = stack.pop()
            nb = la[v]
            while nb:
                b = nb & -nb
                nb &= ~b
                u = b.bit_length() - 1
                if color[u] < 0:
                    color[u] = color[v] ^ 1
                    stack.append(u)
                elif color[u] == color[v]:
                    bip = False
                    break
    if bip:
        match = [-1] * k

        def aug(v, vis):
            nb = la[v]
            while nb:
                b = nb & -nb
                nb &= ~b
                u = b.bit_length() - 1
                if vis[u]:
                    continue
                vis[u] = 1
                if match[u] < 0 or aug(match[u], vis):
                    match[u] = v
                    return True
            return False

        return sum(1 for v in range(k)
                   if color[v] == 0 and aug(v, [0] * k))
    return _clique_cover(k, la, True)


def cover_size(n, adj):
    """Minimum vertex cover size; adj[v] is v's neighbour bitmask."""
    if n == 0:
        return 0
    deg = sum(a.bit_count() for a in adj)
    if deg == 0:
        return 0
    if deg > 6 * n:
        return _clique_cover(n, adj, False)
    seen = 0
    total = 0
    for s in range(n):
        if seen >> s & 1 or adj[s] == 0:
            seen |= 1 << s
            continue
        comp = 0
        stack = [s]
        seen |= 1 << s
        while stack:
            v = stack.pop()
            comp |= 1 << v
            nb = adj[v] & ~seen
            while nb:
                b = nb & -nb
                nb &= ~b
                seen |= b
                stack.append(b.bit_length() - 1)
        total += _comp_cover(comp, adj)
    return total


def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    path, = glob(in_dir + '/*')
    with open(path, 'rb') as fh:
        nums = list(map(int, fh.read().split()))
    bit = [1 << i for i in range(40)]
    answers = []
    cache = {}
    i = 1
    for _ in range(nums[0]):
        n, m = nums[i], nums[i + 1]
        i += 2
        adj = [0] * n
        for j in range(i, i + 2 * m, 2):
            u, v = nums[j], nums[j + 1]
            adj[u] |= bit[v]
            adj[v] |= bit[u]
        i += 2 * m
        key = (n, tuple(adj))
        ans = cache.get(key)
        if ans is None:
            ans = cover_size(n, adj)
            cache[key] = ans
        answers.append(str(ans))
    base = path.rsplit('/', 1)[-1]
    out_path = out_dir + '/' + base[:-2] + 'out'
    with open(out_path, 'w') as fh:
        fh.write('\n'.join(answers) + '\n')


if __name__ == '__main__':
    main()
