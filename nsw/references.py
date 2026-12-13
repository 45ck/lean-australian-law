"""Resolve two NSW citation forms against a small, versioned source index."""

import argparse
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re

SNAPSHOT = Path(__file__).with_name("snapshot.json")
SECTION = r"[1-9][0-9]*[A-Z]*"
NAMED = re.compile(
    rf"section (?P<provision>{SECTION}(?: ?\([1-9][0-9]*\))?) "
    r"of the (?P<name>.+ Act [0-9]{4}) of the Commonwealth"
)
LIST = re.compile(rf"{SECTION}(?:, {SECTION})* and {SECTION}")


def read_snapshot():
    return json.loads(SNAPSHOT.read_bytes())


def parse(fragment):
    """Consume the complete selected span. Never treat an unparsed suffix as local."""
    text = " ".join(fragment["text"].split())
    if fragment["form"] == "named_act":
        match = NAMED.fullmatch(text)
        if match:
            return [("Cth", match["name"], match["provision"].replace(" ", ""))]
    if fragment["form"] == "section_list" and LIST.fullmatch(text):
        return [("NSW", None, number) for number in re.split(", | and ", text)]
    raise ValueError(f"unsupported citation at {fragment['source']}")


def audit(snapshot=None, as_of=None):
    data = read_snapshot() if snapshot is None else snapshot
    nsw = data["NSW"]
    when = date.fromisoformat(data["as_of"] if as_of is None else as_of)
    if not date.fromisoformat(nsw["first_day"]) <= when <= date.fromisoformat(nsw["last_day"]):
        raise ValueError("date outside the indexed NSW version")
    if not data["fragments"]:
        raise ValueError("no citations selected")
    edges = []
    for fragment in data["fragments"]:
        for jurisdiction, name, number in parse(fragment):
            target = data[jurisdiction]
            known = name is None or name == target["name"]
            page = target["pages"].get(number) if known else None
            edges.append({
                "source": fragment["source"],
                "source_url": f"{nsw['url']}#page={fragment['page']}",
                "span_sha256": sha256(fragment["text"].encode()).hexdigest(),
                "jurisdiction": jurisdiction,
                "title": target["title"] if known else None,
                "name": name or nsw["name"],
                "provision": number,
                "status": "present" if page else "unknown",
                "target_url": f"{target['url']}#page={page}" if page else None,
            })
    return {"as_of": when.isoformat(), "reviewed_on": data["reviewed_on"],
            "source_title": nsw["title"], "edges": edges}


def replay(data, text):
    """Re-extract both selected spans from a paginated NSW plain-text export."""
    pages = [" ".join(part.split()) for part in text.split("\f")]
    document = data["NSW"]
    version = " to ".join(date.fromisoformat(document[key]).strftime("%d %B %Y").lstrip("0")
                          for key in ("first_day", "last_day"))
    patterns = {
        "2(4)(b)": r"\(4\) [^()]*\b81\b[^()]*\(a\) .*?\(b\) [^,]*?\b(section [^,]*?Commonwealth),",
        "5(6)": r"\(6\) [^()]*?\bsections (.+?) that\b",
    }
    for fragment in data["fragments"]:
        if not 1 <= fragment["page"] <= len(pages):
            raise ValueError("source page unavailable")
        page = pages[fragment["page"] - 1]
        if document["name"] not in page or version not in page:
            raise ValueError("unexpected NSW title or historical version")
        matches = re.findall(patterns[fragment["source"]], page)
        if matches != [fragment["text"]]:
            raise ValueError(f"citation changed or ambiguous at {fragment['source']}")
    return sha256(text.encode()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--as-of", help="day inside the indexed NSW version (YYYY-MM-DD)")
    parser.add_argument("--nsw-text", type=Path, help="whole historical NSW PDF converted with pdftotext")
    args = parser.parse_args()
    try:
        data = read_snapshot()
        result = audit(data, args.as_of)
        if args.nsw_text:
            result["export_sha256"] = replay(data, args.nsw_text.read_bytes().decode("utf-8"))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))
    return int(any(edge["status"] != "present" for edge in result["edges"]))


if __name__ == "__main__":
    raise SystemExit(main())
