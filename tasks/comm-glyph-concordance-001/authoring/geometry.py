"""Check which observed groupings suffice. This is a conditional test, not OCR."""
import json
from collections import defaultdict
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
# Treat the members of each set as indistinguishable in EVERY index and fragment.
POOLS = '亳京享高 宔宰 彶及 貞鼎 酉尊奠 豊豐 御衛韋 鳥隹鳴 彭鼓壴 喜嘉 受爰 魚魯 辛辥 員買'.split()


def cw(square, turns):
    for _ in range(turns % 4):
        square = (square[2], square[0], square[3], square[1])
    return square


def observations(ledger, key):
    # Simulate coarse visual associations. Discard both coordinates and angles.
    alias = {h: group for group in POOLS for h in group}

    def mark(item):
        if item:
            h = item[0].split('/')[0]
            return alias.get(h, h)

    cards = {s: mark(items[0]) for s, items in ledger.items() if s[0] != 'D'}
    turns = {item[:3]: int(item[4:]) // 90 for k, row in key.items()
             if k[0] == 'D' for item in row}
    fragments = {}
    for s in sorted(turns):
        upright = tuple(map(mark, ledger[s]))
        fragments[s] = cw(upright, -turns[s])
    return cards, fragments


def path(packets, fragments):
    # Only use markers unique to a single packet. Adjacencies need no angles.
    single = {g: p for p in packets for g in packets[p] if len(g) == 1}
    graph = defaultdict(set)
    for quad in fragments.values():
        pages = {single[g] for g in quad if g in single}
        for i, j in combinations(pages, 2):
            graph[i].add(j)
            graph[j].add(i)
    assert sorted(map(len, graph.values())) == [1, 1] + [2] * 6
    order = [min(k for k in graph if len(graph[k]) == 1)]
    while len(order) < 8:
        nxt, = graph[order[-1]].difference(order)
        order.append(nxt)
    return order, order[::-1]


def intersections(a, b):
    # One card of each page is consumed per intersection. Propagate singletons.
    choices = {(r, c): set(a[r]) & set(b[c]) for r in a for c in b}
    done = {}
    while choices:
        rc = next(rc for rc, opts in choices.items() if len(opts) == 1)
        g, = choices.pop(rc)
        done[rc] = g
        for (r, c), opts in choices.items():
            if r == rc[0] or c == rc[1]:
                opts.discard(g)
    return done


def restore(cards, fragments, anchor=None):
    # No layout, period tags or turns enter the solver. The optional anchor is
    # one observation of the period on a single-specimen corner fragment.
    a, b, c = {}, {}, {}
    for s, mark in cards.items():
        page = dict(A=a, B=b, C=c)[s[0]].setdefault(s[:2], {})
        assert mark not in page
        page[mark] = s
    cross = intersections(a, b)
    lookup = defaultdict(list)
    for s, quad in fragments.items():
        for k in range(4):
            lookup[cw(quad, k)].append(f'{s}@{90*k}')
    for rows, cols in product(path(a, fragments), path(b, fragments)):
        def entry(i, j):
            return cross[rows[i], cols[j]] if 0 <= i < 8 and 0 <= j < 8 else None

        if anchor and entry(0, 0) != anchor:
            continue
        blocks = {}
        for r, t in product(range(0, 8, 2), (0, 4)):
            group = {entry(i, j) for i in (r, r+1) for j in range(t, t+4)}
            p, = [p for p in c if set(c[p]) == group]
            blocks[r//2, t//4] = p
        candidate = {}
        for i in range(8):
            candidate[f'A{i+1}'] = [a[rows[i]][entry(i,j)] for j in range(8)]
            candidate[f'B{i+1}'] = [b[cols[j]][entry(i,j)] for j in range(8)]
            candidate[f'C{i+1}'] = [c[blocks[i//2,j//4]][entry(i,j)] for j in range(8)]
        used = set()
        for i, j in product(range(9), repeat=2):
            quad = (entry(i-1, j-1), entry(i-1, j), entry(i, j-1), entry(i, j))
            choices = lookup[quad]
            if not choices:
                break
            item, = choices
            candidate.setdefault(f'D{i+1}', []).append(item)
            used.add(item[:3])
        else:
            assert used == set(fragments)
            yield candidate


if __name__ == '__main__':
    reference = json.loads((HERE.parent / 'tests/reference.json').read_text('utf8'))
    ledger = json.loads((HERE / 'specimens.json').read_text('utf8'))
    groups, corners = observations(ledger, reference)
    # Given the table, any three coarse marks suffice to place and orient
    # an interior fragment. Compare the 49 x 4 candidate quadruples.
    quads = [cw(x, t) for x in corners.values() if all(x) for t in range(4)]
    assert len(quads) == 196
    assert min(sum(i != j for i, j in zip(x, y)) for x, y in combinations(quads, 2)) == 2
    count = len(list(restore(groups, corners)))
    result = list(restore(groups, corners, '正'))
    assert count == 2 and result == [reference]
    print('Consistent layouts before/after one period observation:', count, len(result))
    print('Recovered every ID and turn with', len(set(groups.values())), 'coarse groups.')
