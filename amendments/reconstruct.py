"""Apply three s 15AA patch instructions to the immediately preceding section."""
from datetime import date, timedelta
from hashlib import sha256
from html import unescape
from pathlib import Path
import argparse
import json
import re
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
LOCK = HERE / "register.json"
REPORT = HERE / "report.json"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return sha256(data).hexdigest()


def normalize(raw):
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", raw.decode("utf-8"))))


def one(pattern, text):
    found = list(re.finditer(pattern, text))
    need(len(found) == 1, "missing or ambiguous source span")
    return found[0]


def section(text):
    # Context distinguishes the operative provision from the contents and endnotes.
    anchor = one(r"excess of that power\. (?=15(?:AA|B) )", text)
    tail = text[anchor.end():]
    stop = re.search(r"15(?:AB|B) ", tail)
    need(stop is not None, "no following provision")
    value = tail[:stop.start()].rstrip()
    need(not value or value.startswith("15AA "), "unexpected section")
    return value


def instruction(text, kind):
    if kind == "insert":
        match = one(r"Acts Interpretation Act 1901 After section 15 a insert the following section: "
                    r"(.+?) “ 15 aa \. (\(1\) .+?) “ (\(2\) .+?) ” \. Administrative Appeals Tribunal Act", text)
        # Modern compilation puts the number before the heading and drops the hyphen.
        return "15AA " + " ".join(match.groups()).replace("sub-section", "subsection")
    if kind == "amend":
        return one(r"6\. Section 15 aa of the Principal Act is amended by omitting sub-section (\(\d+\))\.", text)[1]
    if kind == "replace":
        return one(r"23 Section 15AA Repeal the section, substitute: (15AA .+?) 24 Section 15AD", text)[1]
    raise ValueError("unsupported operation")


def apply(before, kind, argument):
    if kind == "insert":
        need(not before and argument.startswith("15AA "), "insert requires absent section")
        return argument
    need(before.startswith("15AA "), "missing base section")
    if kind == "replace":
        need(argument.startswith("15AA "), "wrong replacement identifier")
        return argument
    need(kind == "amend" and argument == "(2)", "unsupported omission")
    match = one(r" \(2\) ", before)
    need(" (1) " in before[:match.start()] and " (3) " not in before, "unexpected subsection layout")
    return before[:match.start()]


def load_bytes(folder, name, entry, fetch=False):
    path = folder / (name + ".html")
    if fetch and not path.exists():
        folder.mkdir(parents=True, exist_ok=True)
        need(entry["url"].startswith("https://www.legislation.gov.au/"), "invalid origin")
        with urlopen(entry["url"], timeout=60) as response:
            raw = response.read()
        need(digest(raw) == entry["sha256"], "changed Register download " + name)
        with path.open("xb") as output:
            output.write(raw)
    blob = path.read_bytes()
    need(digest(blob) == entry["sha256"], "wrong edition or changed bytes " + name)
    return blob


def transition(before, kind, argument, expected):
    actual = apply(before, kind, argument)
    need(actual == expected, "patch disagrees with independent compilation")
    return actual


def replay(folder, fetch=False):
    docs = json.loads(LOCK.read_bytes())
    events = json.loads((HERE.parent / "research/changes.json").read_bytes())["events"]
    events = sorted((e for e in events if e["key"] == "C1901A00002/s15AA"), key=lambda e:e["effective"])
    need(len(events) == 3, "unexpected history")
    output, chain = [], ""
    for e in events:
        day = date.fromisoformat(e["effective"])
        prior, now, act = str(day-timedelta(days=1)), str(day), str(day.year)
        def read(key):
            return normalize(load_bytes(folder, key, docs[key], fetch))
        before, after = section(read(prior)), section(read(now))
        need(chain == before, "gap in reconstructed text")
        arg = instruction(read(act), e["kind"])
        chain = transition(before, e["kind"], arg, after)
        output.append({"event":e["id"], "before":prior, "after":now, "operation":e["kind"],
                       "argument_sha256":digest(arg.encode()), "before_sha256":digest(before.encode()),
                       "after_sha256":digest(chain.encode()), "characters":len(chain)})
    return output


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path, default=HERE / ".cache")
    p.add_argument("--fetch", action="store_true")
    args = p.parse_args()
    result = replay(args.cache, args.fetch)
    need(result == json.loads(REPORT.read_bytes()), "replay receipt changed")
    print("Three s 15AA changes matched six adjacent-day lookups and three amending Acts")
