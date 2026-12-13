"""Evaluate only the original s 81 and Schedule 1 under NSW s 2(4)."""
from datetime import date
from pathlib import Path
import json


def decide(provision, appointed, federal):
    if provision not in ("original81", "originalSchedule1"):
        return {"status": "outside_scope"}
    if appointed is None or federal is None:
        return {"status": "unknown"}
    a, b = map(date.fromisoformat, (appointed, federal))
    return {"status": "modelled", "date": (b if b > a else a).isoformat()}


def run():
    record = json.loads(Path(__file__).with_suffix(".json").read_bytes())
    inputs = record["inputs"]
    return {name: decide(name, inputs["NSW"]["date"], inputs["Cth"]["date"])
            for name in ("original81", "originalSchedule1", "replacementSchedule1")}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
