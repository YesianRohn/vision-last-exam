"""Classical baselines. Predict from ASSETS, optionally with explicit hints."""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np
from scipy.optimize import linear_sum_assignment


def tiles(a, nr, nc):
    h, w = a.shape
    b = a.reshape(nr, h//nr, nc, w//nc).transpose(0, 2, 1, 3)
    return b.reshape(nr*nc, h//nr, w//nc)


def inputs(root, turns):
    glyphs = []
    for bank in "ABCD":
        for page in range(1, 10 if bank == "D" else 9):
            im = cv2.imdecode(np.frombuffer((root / f"{bank}{page}.png").read_bytes(),
                                           np.uint8), cv2.IMREAD_GRAYSCALE)
            if bank == "D":
                for i, card in enumerate(tiles(im, 3, 3)):
                    for turn in turns[(page-1)*9+i]:
                        glyphs.extend(tiles(np.rot90(card, -turn), 2, 2)[::-1])
            else:
                for card in tiles(im, 4, 2):
                    glyphs.extend(tiles(card, 1, 3))
    result = []
    for glyph in glyphs:
        ink = np.uint8(glyph < 128)*255
        x, y, w, h = cv2.boundingRect(ink)
        crop = ink[y:y+h, x:x+w] if w else ink
        result.append(cv2.resize(crop, (48, 48), interpolation=cv2.INTER_AREA))
    return np.array(result)


def descriptors(g):
    # Nine unsigned orientation bins per 8x8 cell, hard voting.
    yy, xx = np.indices((48,48))
    cells = (yy//8)*6 + xx//8
    def hog(a):
        dy, dx = np.gradient(a.astype(float))
        angle = (np.arctan2(dy,dx)*9/np.pi).round().astype(int)%9
        return np.bincount((cells*9+angle).ravel(), np.hypot(dx,dy).ravel(), minlength=324)
    def small(im, w):
        return cv2.resize(im, (w, w), interpolation=cv2.INTER_AREA).flatten()
    for name, features in (
        ("pixels", [np.r_[small(a, 12), small(a, 24)] for a in g]),
        ("hog", [hog(a) for a in g]),
        ("profiles", np.hstack([g.mean(1), g.mean(2)])),
        ("distance", [small(cv2.distanceTransform(np.uint8(a < 128), 2, 3), 16)
                      if a.max() >= 128 else np.zeros(256) for a in g]),
    ):
        f = np.asarray(features, dtype=float)
        yield name, f / np.maximum(1e-10, np.linalg.norm(f, axis=1, keepdims=True))


def similarities(g):
    # Compare within and across periods. Allow individual exemplars to be reflected.
    n = len(g)
    for mirror in (False, True):
        scores = []
        batch = np.concatenate((g, g[:, :, ::-1])) if mirror else g
        for name, f in descriptors(batch):
            s = f[576:n] @ f[:576].T
            if mirror:
                s = np.maximum(s, f[n+576:] @ f[:576].T)
            s = s.reshape(81, -1, 4, 3, 64, 3)
            s = (s.max(-1) + s.mean(-1))/2
            s = (s - s.mean(-1, keepdims=True)) / np.maximum(s.std(-1, keepdims=True), 1e-8)
            scores.append(s)
        for label, score in zip(("pixels","hog","profiles","distance","mean"),
                                scores + [np.mean(scores, axis=0)]):
            assert np.isfinite(score).all()
            yield label + ("-flip" if mirror else ""), score


def match(weights):
    return linear_sum_assignment(weights, maximize=True)[1]


def slot_geometry():
    cells = np.arange(64)
    top = (cells//8)*9 + cells%8
    return np.stack([top, top+1, top+9, top+10])


def locate_d(observed, pos, weights):
    # weights[cell, fragment, candidate rotation]
    expected = np.zeros((81, 4), bool)
    for q in range(4):
        expected[pos[q], q] = True
    valid = (expected[:, None, None] == observed[None]).all(-1)
    weights = np.where(valid, weights, -1e9)
    d = match(weights.max(-1))
    turns = weights[np.arange(81), d].argmax(-1)
    assert valid[np.arange(81), d, turns].all()
    return d, turns


def locate_index(weights, packets, page_order):
    # Score every feasible packet-to-region pairing by an inner assignment.
    result = np.empty(64, int)
    values = np.full((8, 8), -np.inf)
    orders = {}
    for i, region in enumerate(packets):
        for j in (range(8) if page_order is None else [page_order[i]]):
            rows = region.ravel()
            w = weights[rows, j*8:(j+1)*8]
            local = match(w)
            values[i,j] = w[np.arange(8),local].sum()
            orders[i,j] = 8*j + local
    for i,j in enumerate(match(values)):
        result[packets[i].ravel()] = orders[i,j]
    return result


def solve(s, observed, orders):
    board = np.arange(64).reshape(8,8)
    boxes = board.reshape(4,2,2,4).transpose(0,2,1,3).reshape(8,2,4)
    pos = slot_geometry()
    s = s * (1 + 2*np.eye(4,3)[None,None,:,:,None])
    initial = np.zeros((81,81,s.shape[1]))
    # Start with packet number as row/column in blind mode. It is free thereafter.
    a, b = [np.arange(8) if x is None else np.asarray(x) for x in orders[:2]]
    for q in range(4):
        row, col = s[:,:,q,:2].reshape(81,-1,2,8,8).max(-1).transpose(2,3,0,1)
        initial[pos[q]] += row[a[board.ravel()//8]] + col[b[board.ravel()%8]]
    d, t = locate_d(observed, pos, initial)
    for _ in range(20):
        scores = s[d[pos],t[pos],np.arange(4)[:,None]].sum(0)
        abc = [locate_index(scores[:,b], packets, orders[b])
               for b, packets in enumerate((board, board.T, boxes))]
        weight = np.zeros_like(initial)
        for q in range(4):
            for b, idx in enumerate(abc):
                weight[pos[q]] += s[:,:,q,b][:,:,idx].transpose(2,0,1)
        nd, nt = locate_d(observed, pos, weight)
        if np.array_equal(d, nd) and np.array_equal(t, nt):
            break
        d, t = nd, nt
    return abc + [d], t


def encode(boards, angles):
    result = {}
    for b, n, seq in zip("ABCD", (8,8,8,9), boards):
        for i,row in enumerate(seq.reshape(n,n)):
            values = [f"{b}{x//n+1}{x%n+1}" for x in row]
            if b == "D":
                values = [f"{k}@{90*t}" for k,t in zip(values, angles[i*9:i*9+9])]
            result[f"{b}{i+1}"] = values
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("assets", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--hints", type=Path)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    if args.hints:
        hints = json.loads(args.hints.read_text(encoding="utf8"))
        turns = np.array(hints["turns"]).reshape(81,1)
        orders = [hints["rows"], hints["cols"], None]
    else:
        turns = np.tile(np.arange(4), (81,1))
        orders = [None]*3
    glyphs = inputs(args.assets, turns)
    mask = glyphs[576:].reshape(81, -1, 4, 48*48).any(-1)
    assert mask.sum() == 256*turns.shape[1]
    for name, s in similarities(glyphs):
        boards, t = solve(s, mask, orders)
        a,b,c,d = boards
        assert all(np.array_equal(np.sort(x), np.arange(len(x))) for x in boards)
        assert (np.ptp(a.reshape(8,8)//8,axis=1)==0).all()
        assert (np.ptp(b.reshape(8,8)//8,axis=0)==0).all()
        assert all(len(np.unique(z//8)) == 1
                   for z in c.reshape(4,2,2,4).transpose(0,2,1,3).reshape(8,8))
        pred = encode(boards, turns[d,t])
        (args.out / (name+".json")).write_text(json.dumps(pred),encoding="utf8")
