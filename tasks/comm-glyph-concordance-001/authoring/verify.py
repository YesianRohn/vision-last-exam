"""Audit the published concordance independently of its generator. Requires Pillow."""
import argparse
import hashlib
import json
import re
from pathlib import Path

from PIL import Image


def read(path):
    def unique(pairs):
        assert len(pairs) == len(dict(pairs)), f"Duplicate key in {path}"
        return dict(pairs)
    return json.loads(path.read_text(encoding="utf8"), object_pairs_hook=unique)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def verify(task, source):
    assets = task / "environment" / "assets"
    pages = read(task / "authoring" / "pages.json")
    ledger = read(task / "authoring" / "specimens.json")
    rows = read(task / "tests" / "reference.json")
    sizes = dict(A=8, B=8, C=8, D=9)
    expected = {f"{b}{i+1}" for b,n in sizes.items() for i in range(n)}
    assert set(pages) == set(rows) == expected
    assert {p.name for p in assets.iterdir()} == {k+".png" for k in expected}
    slots, packet = {}, {}
    for row, items in rows.items():
        b, r = row[0], int(row[1])-1
        n = sizes[b]
        assert isinstance(items, list) and len(items) == n
        for c, token in enumerate(items):
            uid, sep, angle = token.partition("@")
            assert uid not in slots and re.fullmatch(f"{b}[1-{n}]{{2}}", uid), token
            if b == "D":
                assert angle in ("0", "90", "180", "270")
            else:
                assert not sep
                region = dict(A=r, B=c, C=(r//2, c//4))[b]
                assert packet.setdefault(uid[:2], region) == region, uid
            slots[uid] = r, c, int(angle or 0)
    assert set(slots) == set(ledger) and len(ledger) == 273

    ids, files, hashes, pixels = {}, set(), set(), set()
    for page, digest in pages.items():
        path = assets / (page + ".png")
        assert sha(path.read_bytes()) == digest, page
        with Image.open(path) as im:
            assert im.format == "PNG" and im.mode == "RGB" and im.size == (1920, 1920)
            for j in range(sizes[page[0]]):
                uid = page + str(j+1)
                r, c, angle = slots[uid]
                fragment = page[0] == "D"
                if fragment:
                    # Ledger positions are local to the corrected fragment.
                    x, y = j%3*640, j//3*640
                    tile = im.crop((x,y,x+640,y+640)).rotate(-angle)
                else:
                    tile = im
                assert len(ledger[uid]) == (4 if fragment else 3)
                for q, item in enumerate(ledger[uid]):
                    if fragment:
                        dr, dc = divmod(q,2)
                        cell = (r-1+dr, c-1+dc)
                        left, top, height = dc*320, dr*320, 320
                        period = 4-q  # NW seal, NE Warring States, SW bronze, SE bone
                        variant = 1 if period == 4 else 4
                    else:
                        cell = (r,c)
                        left, top, height = j%2*960+q*320, j//2*480, 480
                        period, variant = "ABC".index(page[0])+1, q+1
                    if not all(0 <= k < 8 for k in cell):
                        assert item is None, (uid,q)
                        blank = tile.crop((left,top,left+320,top+height))
                        assert blank.convert("L").getextrema()[0] >= 128, (uid,q)
                        continue
                    name, x, y, w, h, checksum = item
                    assert re.fullmatch(r"[\u3400-\u9fff]/005[0-9]{11}\.jpg", name), name
                    head, stem = name[0], name[2:-4]
                    assert (int(stem[7]), int(stem[8:10])) == (period,variant), name
                    entry = head, stem[10:14], stem[3:7]
                    assert ids.setdefault(cell, entry) == entry, (uid,cell,name)
                    assert name not in files and re.fullmatch("[a-f0-9]{64}", checksum)
                    files.add(name)
                    hashes.add(checksum)
                    assert 0 < w <= 320 and 0 < h <= height
                    assert (x,y) == (left+(320-w)//2, top+(height-h)//2), name
                    crop = tile.crop((x,y,x+w,y+h))
                    assert crop.convert("L").getextrema()[0] < 128, name
                    pixels.add(sha(crop.tobytes()))
                    if source is not None:
                        f = source / name
                        assert sha(f.read_bytes()) == checksum, name
                        with Image.open(f) as src:
                            assert src.format == "JPEG" and src.mode == "RGB"
                            assert src.size == crop.size and src.tobytes() == crop.tobytes(), name
    assert len(ids) == len({v[0] for v in ids.values()}) == len({v[1:] for v in ids.values()}) == 64
    assert len(files) == len(hashes) == len(pixels) == 832
    print("PASS: 33 PNGs, 273 slots, 64 entries, 832 distinct specimens.")
    print("832 JPEG hashes and decoded RGB crops verified." if source is not None
          else "Source JPEG and pixel comparisons skipped. Supply --source OBWX.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to enable checks.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--source", type=Path, help="OBWX directory containing character folders")
    args = parser.parse_args()
    verify(args.task, args.source)
