"""Require the complete catalogue map, with ordered arrays of exact IDs."""

import json
import os
from pathlib import Path
import stat
import sys


MAX_BYTES = 1_048_576


def unique_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate key")
    return obj


def reject_number(_):
    raise ValueError("expected string IDs")


def grade(path, reference):
    try:
        if not stat.S_ISREG(path.lstat().st_mode):
            return 0
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
        with os.fdopen(os.open(path, flags), "rb") as stream:
            raw = stream.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            return 0
        answer = json.loads(
            raw.decode("utf-8"), object_pairs_hook=unique_object,
            parse_int=reject_number, parse_float=reject_number, parse_constant=reject_number,
        )
        return int(answer == reference)
    except (OSError, ValueError, OverflowError, RecursionError, MemoryError):
        return 0


if __name__ == "__main__":
    path, reward, report = map(Path, sys.argv[1:])
    reference = json.loads(Path(__file__).with_name("reference.json").read_text("utf-8"))
    score = grade(path, reference)
    reward.parent.mkdir(parents=True, exist_ok=True)
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(json.dumps({"reward": score}) + "\n", encoding="utf-8")
    reward.write_text(f"{score}\n", encoding="ascii")
