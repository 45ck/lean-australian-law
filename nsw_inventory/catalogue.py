"""Reconcile dated NSW discovery lists without certifying legal force."""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import urlsplit

from register.reconcile import history, twin, require

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TWIN = "https://legislationtwin.dac.nsw.gov.au/_dash-layout"
OUTSIDE = "https://cuttheredtape.au/nsw/"
ID = re.compile(r"(?:act|sl|epi)-[0-9]{4}-[a-zA-Z0-9.-]+")
FAMILIES = ("act", "sl", "epi")


def digest(data):
    return sha256(data).hexdigest()


def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


@dataclass
class Node:
    tag: str
    attrs: dict = field(default_factory=dict)
    children: list = field(default_factory=list)

    def text(self):
        return " ".join(" ".join(c.text() if isinstance(c, Node) else c
                                 for c in self.children).split())

    def all(self, tag):
        result = [self] if self.tag == tag else []
        for c in self.children:
            if isinstance(c, Node):
                result.extend(c.all(tag))
        return result


class Tree(HTMLParser):
    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
            "meta", "param", "source", "track", "wbr"}

    def __init__(self, markup):
        super().__init__(convert_charrefs=True)
        self.root = Node("document")
        self.stack = [self.root]
        self.feed(markup)
        self.close()

    def handle_starttag(self, tag, attrs):
        node = Node(tag, dict(attrs))
        self.stack[-1].children.append(node)
        if tag not in self.VOID:
            self.stack.append(node)

    def handle_endtag(self, tag):
        for i in range(len(self.stack)-1, 0, -1):
            if self.stack[i].tag == tag:
                self.stack = self.stack[:i]
                return

    def handle_data(self, text):
        self.stack[-1].children.append(text)


def stamp(root):
    matches = re.findall(r"As at (\d{1,2} [A-Za-z]+ \d{4}, \d{1,2}:\d{2} [AP]M) (AEDT|AEST)",
                         root.text())
    require(len(matches) == 1, "missing or ambiguous source timestamp")
    text, zone = matches[0]
    when = datetime.strptime(text, "%d %B %Y, %I:%M %p").isoformat(timespec="minutes")
    return when + ("+11:00" if zone == "AEDT" else "+10:00")


def number(s):
    require(bool(re.fullmatch(r"[0-9]+(?:,[0-9]{3})*", s)), "invalid advertised count")
    return int(s.replace(",", ""))


def main_page(markup):
    root = Tree(markup).root
    tiles = [n for n in root.all("div") if n.attrs.get("class") == "tile"]
    require(len(tiles) == 4, "missing aggregate counts")
    labels = ["Acts", "Statutory instruments (regulations, rules, by-laws, orders)",
              "Environmental planning instruments (LEPs and SEPPs)", "Total titles in force"]
    totals = {}
    for tile, label, family in zip(tiles, labels, (*FAMILIES, "total")):
        spans = tile.all("span")
        require(len(spans) == 2 and spans[1].text() == label, "changed aggregate labels")
        totals[family] = number(spans[0].text())
    require(totals["total"] == sum(totals[k] for k in FAMILIES), "aggregate sum disagrees")
    departments = {}
    for tr in root.all("tr"):
        links = [a for a in tr.all("a") if a.attrs.get("href", "").startswith("department/")]
        if not links:
            continue
        require(len(links) == 1, "ambiguous department row")
        href = links[0].attrs["href"]
        require(bool(re.fullmatch(r"department/[a-z-]+/", href)), "unsafe department URL")
        slug = href.split("/")[1]
        cells = tr.all("td")
        require(len(cells) == 4 and slug not in departments, "duplicate or incomplete department")
        acts, instruments, total = [number(c.text()) for c in cells[1:]]
        require(acts + instruments == total, "department sum disagrees")
        departments[slug] = dict(title=links[0].text(), act=acts, instruments=instruments,
                                 total=total)
    require(bool(departments), "empty department list")
    return dict(as_at=stamp(root), totals=totals, departments=departments)


def source_key(url):
    p = urlsplit(url)
    require(p.scheme == "https" and p.netloc == "legislation.nsw.gov.au" and
            not p.query and not p.fragment, "non-canonical legislation link")
    prefix = "/view/html/inforce/current/"
    require(p.path.startswith(prefix), "unexpected legislation path")
    key = p.path[len(prefix):]
    require(bool(ID.fullmatch(key)), "invalid instrument identifier")
    return key


def department_page(markup, expected, as_at):
    root = Tree(markup).root
    require(stamp(root) == as_at, "mixed source timestamps")
    headings = [h.text() for h in root.all("h2") if h.text().startswith("Titles in force (")]
    require(headings == [f"Titles in force ({expected['total']:,})"] or
            headings == [f"Titles in force ({expected['total']})"], "missing title total")
    rows, seen_families = {}, set()
    for detail in root.all("details"):
        summaries = detail.all("summary")
        require(len(summaries) == 1, "ambiguous title section")
        label = summaries[0].text()
        m = re.fullmatch(r"(Acts|Statutory instruments \(regulations, rules, by-laws, orders\)|"
                         r"Environmental planning instruments) \(([0-9,]+)\)", label)
        require(m is not None, "unrecognised title section")
        family = {"Acts": "act", "Environmental planning instruments": "epi"}.get(m[1], "sl")
        require(family not in seen_families, "duplicate title section")
        seen_families.add(family)
        links = detail.all("a")
        require(len(links) == number(m[2]), "truncated title section")
        for a in links:
            key = source_key(a.attrs.get("href", ""))
            require(key.split("-")[0] == family, "wrong family in title section")
            require(key not in rows and bool(a.text()), "duplicate or empty title")
            rows[key] = a.text()
    counts = Counter(k.split("-")[0] for k in rows)
    require(counts["act"] == expected["act"] and
            counts["sl"] + counts["epi"] == expected["instruments"] and
            len(rows) == expected["total"], "department counts disagree")
    return rows


def compare(twin_ids, outside):
    a, b = set(twin_ids), set(outside)
    both, left, right = a & b, a - b, b - a
    return {"twin": len(a), "outside": len(b), "both": len(both),
            "twin_only": len(left), "outside_only": len(right), "union": len(a | b),
            "by_family": {f: {"twin": sum(k.startswith(f+"-") for k in a),
                              "outside": sum(k.startswith(f+"-") for k in b),
                              "both": sum(k.startswith(f+"-") for k in both),
                              "twin_only": sum(k.startswith(f+"-") for k in left),
                              "outside_only": sum(k.startswith(f+"-") for k in right)}
                          for f in FAMILIES}}


def collect(folder, fetch=False):
    pins = {}

    def read(name, url):
        p = folder/name
        if fetch:
            require(not p.exists(), "use a new cache directory for a new capture")
            raw = subprocess.check_output(["curl", "-fsSL", "--max-time", "60",
                                           "--proto", "=https", "--proto-redir", "=https", url])
            p.write_bytes(raw)
        else:
            raw = p.read_bytes()
        pins[name] = dict(url=url, sha256=digest(raw), bytes=len(raw))
        return raw

    folder.mkdir(parents=True, exist_ok=True)
    current, updated, gazettes = twin(json.loads(read("layout", TWIN)))
    main = main_page(read("ctr.html", OUTSIDE).decode())
    outside = {}
    for slug, expected in main["departments"].items():
        rows = department_page(read(slug+".html", OUTSIDE+"department/"+slug+"/").decode(),
                               expected, main["as_at"])
        for key, title in rows.items():
            if key in outside:
                require(outside[key]["title"] == title, "cross-department title conflict")
                outside[key]["departments"].append(slug)
            else:
                outside[key] = dict(title=title, departments=[slug])
    totals = Counter(k.split("-")[0] for k in outside)
    require(all(totals[f] == main["totals"][f] for f in FAMILIES), "aggregate membership disagrees")
    # A repeated start page detects a rollover while department pages were fetched.
    require(main_page(read("ctr-end.html", OUTSIDE).decode()) == main, "source changed during capture")
    final, final_updated, _ = twin(json.loads(read("layout-end", TWIN)))
    require(current == final and updated == final_updated, "Twin changed during capture")
    receipt = dict(twin_updated=updated, outside_as_at=main["as_at"],
                   gazette_options_excluded=gazettes, departments=main["departments"],
                   inputs=pins, comparison=compare(current, outside))
    return current, outside, receipt


def classification(in_twin, in_outside):
    # This is a source-membership category. No category means legally in force.
    return "B" if in_twin and in_outside else "T" if in_twin else "E" if in_outside else "-"


def serialise(current, outside):
    rows = ["id\ttwin\texternal\ttitle\tdepartments\n"]
    for key in sorted(current | outside.keys()):
        row = outside.get(key, {})
        title = row.get("title", "-")
        deps = ",".join(sorted(row.get("departments", []))) or "-"
        require("\t" not in title and "\n" not in title, "unsafe title")
        rows.append("\t".join([key, "1" if key in current else "0",
                               "1" if key in outside else "0", title, deps])+"\n")
    return "".join(rows).encode()


def prior_union():
    from nsw_current.assents import checked
    counts = Counter(k for _, _, k, _ in checked() if k != "-")
    archive = history()
    current = set((ROOT/"register/ids.txt").read_text().splitlines())
    recent = {r.split("\t")[0] for r in (ROOT/"register/assents.tsv").read_text().splitlines()[1:]}
    tabled = {r.split("\t")[1] for r in (ROOT/"statewide/instruments.tsv").read_text().splitlines()[1:]
              if r.split("\t")[1].startswith("sl-")}
    return archive | current | recent | tabled | {k for k,n in counts.items() if n == 1}


def checked():
    receipt = json.loads((HERE/"receipt.json").read_bytes())
    raw = (HERE/"catalogue.tsv").read_bytes()
    require(digest(raw) == receipt["catalogue_sha256"], "catalogue fingerprint changed")
    lines = raw.decode().splitlines()
    require(lines[0] == "id\ttwin\texternal\ttitle\tdepartments", "catalogue fields changed")
    current, outside, seen = set(), {}, set()
    for line in lines[1:]:
        cells = line.split("\t")
        require(len(cells) == 5, "incomplete catalogue row")
        key, a, b, title, ds = cells
        require(bool(ID.fullmatch(key)) and key not in seen and a in ("0", "1") and
                b in ("0", "1") and (a == "1" or b == "1"), "invalid catalogue member")
        seen.add(key)
        if a == "1":
            current.add(key)
        if b == "1":
            deps = ds.split(",")
            require(title != "-" and len(set(deps)) == len(deps) and
                    all(d in receipt["departments"] for d in deps), "invalid department attribution")
            outside[key] = dict(title=title, departments=deps)
        else:
            require(title == ds == "-", "unattributed external title")
    require(compare(current, outside) == receipt["comparison"], "comparison changed")
    require(current == set((ROOT/"register/ids.txt").read_text().splitlines()), "Twin baseline changed")
    for d, counts in receipt["departments"].items():
        rows = {k for k,v in outside.items() if d in v["departments"]}
        n = Counter(k.split("-")[0] for k in rows)
        require(len(rows) == counts["total"] and n["act"] == counts["act"] and
                n["sl"] + n["epi"] == counts["instruments"], "department ledger changed")
    old = prior_union()
    new = sorted(outside.keys()-old)
    require(new == receipt["new_discovery_ids"] and len(old) == receipt["prior_discovery_ids"],
            "discovery union changed")
    return current, outside, receipt


def run():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path)
    p.add_argument("--fetch", action="store_true")
    p.add_argument("--record", action="store_true")
    p.add_argument("--id")
    args = p.parse_args()
    require(args.cache or not (args.fetch or args.record), "specify a source cache")
    if args.cache:
        current, outside, receipt = collect(args.cache, args.fetch)
        raw = serialise(current, outside)
        old = prior_union()
        receipt.update(catalogue_sha256=digest(raw), prior_discovery_ids=len(old),
                       new_discovery_ids=sorted(outside.keys()-old))
        if args.record:
            (HERE/"catalogue.tsv").write_bytes(raw)
            (HERE/"receipt.json").write_bytes(encode(receipt))
        require(raw == (HERE/"catalogue.tsv").read_bytes(), "source membership changed")
        require(receipt == json.loads((HERE/"receipt.json").read_bytes()), "source receipt changed")
    current, outside, receipt = checked()
    if args.id:
        from nsw_inventory.evidence import lookup
        print(json.dumps(lookup(args.id), ensure_ascii=False, indent=2))
    else:
        print(json.dumps(receipt["comparison"], indent=2))
        print(len(receipt["new_discovery_ids"]), "new candidates beyond the prior all-years union")
        print("No complete authoritative current inventory has been verified.")


if __name__ == "__main__":
    run()
