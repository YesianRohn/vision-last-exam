"""Rebuild inputs and labels with Pillow and NumPy from the original local source ZIP or unpacked parent directory.

Invoke with python prepare.py <steps_10_to_14.zip OR folder containing steps_10_to_14/> <new-output-directory>.
No network or model is used. A local archive may be downloaded from doi:10.5281/zenodo.5713637.
"""
from pathlib import Path
from io import BytesIO
import sys
import hashlib
import zipfile
import json
import numpy as np
from PIL import Image

BASE = "steps_10_to_14/"
CAM_A = BASE + "CAM01_focused/"
CAM_B = BASE + "CAM02_blurred/"

def build(src, output):
    archive = zipfile.ZipFile(src) if src.is_file() else None
    assets = output / "environment" / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    tests = output / "tests"
    tests.mkdir(exist_ok=True)
    provenance = output / "authoring"
    provenance.mkdir(exist_ok=True)
    manifest = {}
    gt = {}

    def load(entry):
        data = archive.read(entry) if archive else (src / entry).read_bytes()
        manifest[entry] = {"sha256": hashlib.sha256(data).hexdigest(), "byte_length": len(data)}
        return data

    def photo(entry, key):
        with Image.open(BytesIO(load(entry))) as im:
            x = np.asarray(im, dtype=np.uint32)
        assert x.shape == (1460, 2360) and x.max() > 255
        binned = ((x.reshape(730, 2, 1180, 2).sum((1, 3)) + 2) // 4).astype(np.uint16)
        # Construct from pixels rather than copying EXIF, XML or source labels.
        target = assets / (key + ".png")
        Image.fromarray(binned).save(target)
        with Image.open(target) as check:
            assert not check.info and np.array_equal(np.asarray(check), binned)
        manifest[entry]["asset"] = target.name

    import random
    codes = [(x, i) for x in "XY" for i in range(2, 7)]
    random.Random(69231477).shuffle(codes)
    assignment = dict(zip("ABCDEFGHIJ", codes))
    for rig, step, font in [("X", 12, "verdanaRef"), ("Y", 14, "timesR")]:
        prefix = f"focusStep_{step}_{font}_size_30_sample_"
        photo(CAM_B + f"focusStep_{step}_PSF.tif", rig+"_point")
        photo(CAM_A + prefix + "0001.tif", rig+"_sharp")
        photo(CAM_B + prefix + "0001.tif", rig+"_blurred")
        for key, (family, i) in assignment.items():
            if family != rig:
                continue
            name = CAM_B + prefix + f"{i:04d}"
            photo(name + ".tif", key)
            lines = load(name + ".txt").decode("ascii").splitlines()
            assert len(lines) == 3 and all(len(row) == 10 for row in lines) and " " not in lines[1]
            gt[key] = {"profile": rig, "lines": [row.replace(" ", "") for row in lines]}
            assert all(s.isascii() and s.isalnum() for s in gt[key]["lines"])
    if archive:
        archive.close()
    for path, obj in [(tests / "gt.json", gt), (provenance / "sources.json", manifest)]:
        path.write_bytes((json.dumps(obj, indent=2, sort_keys=True) + "\n").encode())


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    build(Path(sys.argv[1]), Path(sys.argv[2]))
