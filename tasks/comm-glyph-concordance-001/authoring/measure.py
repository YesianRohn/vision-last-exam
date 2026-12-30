"""Emit the 97 privileged values, or grade existing predictions."""
import argparse
import json
from pathlib import Path


def hints(ref):
    # Extract only A page per row, B page per column and angle per D source ID.
    # Addressing turns in source-ID order discards their locations.
    rows = [int(ref[f"A{r}"][0][1])-1 for r in range(1,9)]
    cols = [int(k[1])-1 for k in ref["B1"]]
    turns = {}
    for r in range(1,10):
        for item in ref[f"D{r}"]:
            card, angle = item.split("@")
            turns[card] = int(angle)//90
    assert sorted(rows) == sorted(cols) == list(range(8))
    return dict(rows=rows, cols=cols, turns=[turns[k] for k in sorted(turns)])


def grade(ref, out):
    print("method | correct A B C D slots | total/273 | D positions | D angles | reward")
    def angles(rows):
        return dict(k.split("@") for key,v in rows.items() if key.startswith("D") for k in v)
    for p in sorted(out.glob("*.json")):
        pred = json.loads(p.read_text(encoding="utf8"))
        counts = []
        for b in "ABCD":
            pairs = [(x,y) for k in ref if k.startswith(b) for x,y in zip(ref[k],pred[k])]
            counts.append(sum(x == y for x,y in pairs))
        ids = sum(x[:3] == y[:3] for x,y in pairs)
        turns = len(angles(pred).items() & angles(ref).items())
        print(p.stem, counts, sum(counts), ids, turns, int(pred == ref), sep=" | ")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("key", type=Path)
    parser.add_argument("where", type=Path, help="Prediction directory or output hints file")
    parser.add_argument("--emit-hints", action="store_true")
    args = parser.parse_args()
    key = json.loads(args.key.read_text(encoding="utf8"))
    if args.emit_hints:
        args.where.write_text(json.dumps(hints(key)), encoding="utf8")
    else:
        grade(key, args.where)
