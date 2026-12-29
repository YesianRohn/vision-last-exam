"""Strict JSON verification. All leaves of the expected object are strings."""
import json
from pathlib import Path
import sys


def fail(_):
    raise ValueError("unexpected number")


def unique(pairs):
    values = {}
    for key, value in pairs:
        if key in values:
            raise ValueError("duplicate key")
        values[key] = value
    return values


def grade(file, truth):
    try:
        if not file.is_file() or file.is_symlink():
            return 0, "missing or nonregular file"
        actual = json.loads(file.read_text("utf-8"), object_pairs_hook=unique,
                            parse_float=fail, parse_int=fail, parse_constant=fail)
        if actual == truth:
            return 1, "exact match"
        return 0, "wrong structure or content"
    except (ValueError, OSError, OverflowError, RecursionError, MemoryError):
        return 0, "invalid answer"


if __name__ == "__main__":
    answer, reward, report = map(Path, sys.argv[1:])
    target = json.loads(Path(__file__).with_name("gt.json").read_text("utf-8"))
    value, reason = grade(answer, target)
    reward.parent.mkdir(parents=True, exist_ok=True)
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(json.dumps({"reward": value, "reason": reason}) + "\n", encoding="utf-8")
    reward.write_text(str(value) + "\n", encoding="ascii")
    print("reward", value, reason)
