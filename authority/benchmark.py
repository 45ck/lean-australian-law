"""Replay annotated s 109 arguments. No extraction, legal advice or prediction."""
import argparse
import json
import re
from collections import Counter, deque
from datetime import date
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIELDS = ("live", "applicable", "impairment", "exhaustive", "overlap")
KINDS = {"principle", "comparison", "companion", "history", "submission"}


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def classify(live, applicable, impairment, exhaustive, overlap):
    """Each premise is True, False or None. A decisive route suffices."""
    if any(v is not None and type(v) is not bool
           for v in (live, applicable, impairment, exhaustive, overlap)):
        raise ValueError("Each premise must be a boolean or null")
    if live is None:
        return "unknown"
    if not live:
        return "not_reached"
    if applicable is False:
        return "not_established"
    if applicable and (impairment or (exhaustive and overlap)):
        return "inconsistent"
    if impairment is False and (exhaustive is False or overlap is False):
        return "not_established"
    return "unknown"


def completion_oracle(row):
    """Independent extensional model using all complete extensions."""
    possible = set()
    for live, applies, direct, field, inside in product(
            *((False, True) if x is None else (x,) for x in row)):
        if live:
            conflicts = {name for name, flag in (
                ("direct", direct), ("field", field and inside)) if flag}
            possible.add("inconsistent" if conflicts and applies else "not_established")
        else:
            possible.add("not_reached")
    return next(iter(possible)) if len(possible) == 1 else "unknown"


def ensure(value, msg):
    if not value:
        raise ValueError(msg)


def validate(graph, issues):
    nodes = graph["decisions"]
    cutoff = date.fromisoformat(graph["observed"])
    ensure(graph["court"] == "High Court of Australia", "wrong court")
    ensure(len({d["cite"] for d in nodes.values()}) == len(nodes), "duplicate citation")
    for name, node in nodes.items():
        when = date.fromisoformat(node["date"])
        ensure(when <= cutoff and re.fullmatch(rf"\[{when.year}\] HCA \d+", node["cite"]), name)
        ensure(node["role"] in ("NSW", "context") and node["title"].strip(), name)
        ensure(node["pdf"].startswith("https://www.hcourt.gov.au/sites/default/files/eresources/")
               and node["pdf"].endswith(".pdf"), "court PDF missing")
    seen = set()
    for edge in graph["edges"]:
        a, b = edge["from"], edge["to"]
        key = (a, b, edge["pin"])
        ensure(a in nodes and b in nodes and a != b and key not in seen, "bad edge")
        seen.add(key)
        ensure(nodes[a]["date"] >= nodes[b]["date"], "future citation")
        ensure(nodes[a]["date"] != nodes[b]["date"] or edge["kind"] == "companion",
               "same-day citation requires companion review")
        ensure(edge["kind"] in KINDS and edge["target"] and edge["pin"] and edge["point"]
               and 1 <= edge["page"] <= nodes[a]["pages"], "bad pinpoint")
    for key, issue in issues.items():
        node = nodes[issue["decision"]]
        ensure(node["role"] == "NSW" and "(NSW)" in issue["state"]
               and "(Cth)" in issue["federal"], "out of scope")
        ensure(1 <= issue["page"] <= node["pages"] and issue["source"] and issue["facts"]
               and issue["reading"], "bad issue source")
        ensure(set(issue["premises"]) == set(FIELDS), "incomplete premise schema")
        if "routes" in issue:
            ensure(issue["routes"] == ["direct"] and issue["premises"]["exhaustive"] is None
                   and issue["premises"]["overlap"] is None, "ambiguous route scope")
        classify(**issue["premises"])


def trace(graph, start, as_of, kinds=KINDS):
    """Shortest observed citation paths, one per reachable decision."""
    nodes = graph["decisions"]
    if start not in nodes or date.fromisoformat(nodes[start]["date"]) > as_of:
        return None
    paths = {start: []}
    queue = deque([start])
    while queue:
        key = queue.popleft()
        for edge in graph["edges"]:
            to = edge["to"]
            if (edge["from"] == key and edge["kind"] in kinds and to not in paths
                    and date.fromisoformat(nodes[to]["date"]) <= as_of):
                paths[to] = paths[key] + [dict(edge, url=nodes[key]["pdf"] + "#page=" + str(edge["page"]))]
                queue.append(to)
    return paths


def replay(issue, graph, as_of):
    node = graph["decisions"][issue["decision"]]
    if date.fromisoformat(node["date"]) > as_of:
        return {"result": "unknown", "reason": "decision after cutoff"}
    p = dict(issue["premises"])
    if issue.get("routes") == ["direct"]:
        # Disable this argument in the formula. Leave the source annotation null.
        p["overlap"] = False
    result = classify(**p)
    essential = [k for k in FIELDS if p[k] is not None and issue["premises"][k] is not None
                 and classify(**dict(p, **{k: None})) != result]
    return {"result": result, "cite": node["cite"], "pin": issue["source"],
            "url": node["pdf"] + "#page=" + str(issue["page"]),
            "sensitive_to_removal": essential, "effective_inputs": p}


def check():
    graph, issues, outcomes = map(read, ("graph.json", "issues.json", "outcomes.json"))
    validate(graph, issues)
    ensure(issues.keys() == outcomes.keys(), "outcome coverage mismatch")
    cutoff = date.fromisoformat(graph["observed"])
    results = {k: replay(i, graph, cutoff)["result"] for k, i in issues.items()}
    ensure(results == outcomes, "outcome mismatch")
    domain = list(product((None, False, True), repeat=len(FIELDS)))
    for row in domain:
        ensure(classify(*row) == completion_oracle(row), str(row))
    return {"judgments": len(graph["decisions"]), "citations": len(graph["edges"]),
            "NSW_judgments": len({i["decision"] for i in issues.values()}),
            "NSW_issues": len(results), "replay": dict(Counter(results.values())),
            "completion_comparisons": len(domain)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--trace")
    mode.add_argument("--issue")
    parser.add_argument("--kind", choices=sorted(KINDS), action="append")
    parser.add_argument("--as-of", type=date.fromisoformat)
    args = parser.parse_args()
    graph, issues = read("graph.json"), read("issues.json")
    validate(graph, issues)
    cutoff = args.as_of or date.fromisoformat(graph["observed"])
    if args.check:
        if args.as_of or args.kind:
            parser.error("--check always replays the complete sample")
        output = check()
    elif args.trace:
        paths = trace(graph, args.trace, cutoff, args.kind or KINDS)
        output = {"paths": paths} if paths is not None else {"result": "unknown"}
    elif args.issue in issues:
        output = replay(issues[args.issue], graph, cutoff)
        if output["result"] != "unknown":
            output["annotation"] = issues[args.issue]
    else:
        output = {"result": "unknown", "reason": "unrecorded issue"}
    print(json.dumps(output, indent=2, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
