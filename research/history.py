"""Event lookup with separate effect and information dates. Standard library only."""
from datetime import date
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def day(s):
    d = date.fromisoformat(s)
    if s != d.isoformat():
        raise ValueError("expected YYYY-MM-DD")
    return d


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def load(path=HERE / "changes.json"):
    data = json.loads(path.read_text())
    seen, dates, active = set(), set(), set()
    for e in sorted(data["events"], key=lambda x: x["effective"]):
        if set(e) != {"id", "key", "kind", "known", "effective", "span"} or not all(e.values()):
            raise ValueError("missing provenance")
        k, when = e["key"], day(e["effective"])
        day(e["known"])
        src = data["sources"][k.split("/")[0]]
        if when > day(src["through"]) or not src["url"].startswith("https://"):
            raise ValueError("unsupported source")
        if e["id"] in seen or (k, when) in dates:
            raise ValueError("ambiguous order or duplicate event")
        seen.add(e["id"])
        dates.add((k, when))
        if e["kind"] in ("insert", "commence") and k not in active:
            active.add(k)
        elif e["kind"] == "repeal" and k in active:
            active.remove(k)
        elif e["kind"] not in ("amend", "replace") or k not in active:
            raise ValueError("invalid amendment sequence")
    return data


def select(events, key, effective, known):
    return max((e for e in events if e["key"] == key and e["effective"] <= effective
                and e["known"] <= known), key=lambda e: e["effective"], default=None)


def receipt(data, key, effective, known):
    d = day(effective)
    day(known)
    src = data["sources"].get(key.split("/")[0])
    supported = src and any(e["key"] == key for e in data["events"]) and d <= day(src["through"])
    event = select(data["events"], key, effective, known) if supported else None
    if not supported:
        state = "outside_scope"
    elif not event:
        state = "no_visible_event"
    else:
        state = {"repeal": "repealed", "commence": "commencement_recorded"}.get(
            event["kind"], "version_recorded")
    return dict(model="event-selection-v1", ledger=digest(data), key=key, effective=effective,
                known=known, state=state, event=event, source=src,
                limitation="Historical metadata only. Application, exceptions and savings unresolved.")


def verify(data, proof):
    return proof == receipt(data, proof["key"], proof["effective"], proof["known"])


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    for field in ("key", "effective", "known"):
        p.add_argument(field)
    q = p.parse_args()
    print(json.dumps(receipt(load(), **vars(q)), indent=2))
