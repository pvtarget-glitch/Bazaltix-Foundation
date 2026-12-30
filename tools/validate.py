"""Offline validation only. Never log lead values."""
import argparse
import json
from pathlib import Path
import time

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


def validate(kind, data, now=None, since=0):
    schema = json.loads((ROOT / "contracts" / (kind + ".schema.json")).read_text())
    Draft202012Validator.check_schema(schema)
    for error in Draft202012Validator(schema).iter_errors(data):
        raise ValueError(f"{error.json_path}: {error.validator}")
    if kind == "cms-request":
        if any(isinstance(v, str) and ("\0" in v or v.endswith("\n") and k in ("phone", "id"))
               for k, v in data.items()):
            raise ValueError("Invalid text")
        if not 10 <= sum(c in "0123456789" for c in data["phone"]) <= 15:
            raise ValueError("Phone must contain 10 to 15 digits")
        now = int(time.time()) if now is None else now
        if not since <= data["created"] <= now + 60:
            raise ValueError("Outside connection window")
        if data["expires"] <= max(now, data["created"]):
            raise ValueError("Invalid expiration")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=["manifest", "cms-request"])
    parser.add_argument("file", type=Path)
    parser.add_argument("--now", type=int)
    parser.add_argument("--since", type=int, default=0)
    args = parser.parse_args()
    try:
        validate(args.kind, json.loads(args.file.read_text()), args.now, args.since)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print("OK")
