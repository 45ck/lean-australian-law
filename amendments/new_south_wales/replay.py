"""Check two NSW LPAB consolidations without keeping the legislative text in git."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess


HERE = Path(__file__).resolve().parent
REGISTER = HERE.parents[1] / "register"
REPORT = HERE / "report.json"
IDS = (0, 2, 3, 4, 5, 13, 15, 19, 20, 21, 23)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(text):
    return sha256(text.encode()).hexdigest()


def load(fetch):
    records = json.loads((REGISTER / "agency.json").read_bytes())["board"]
    cache = REGISTER / ".cache" / "board"
    docs = {}
    for i in IDS:
        item = records[i]
        name = f"{i}.pdf"
        require(item["file"] == name and item["url"].startswith("https://lpab.nsw.gov.au/"),
                "unexpected source")
        path = cache / name
        if fetch and not path.exists():
            data = subprocess.check_output(["curl", "-fsSL", "--max-time", "90", item["url"]])
            require(sha256(data).hexdigest() == item["sha256"], f"changed source {name}")
            cache.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as f:
                f.write(data)
        data = path.read_bytes()
        require(sha256(data).hexdigest() == item["sha256"], f"wrong edition {name}")
        text = subprocess.check_output(["pdftotext", "-layout", "-enc", "UTF-8", "-", "-"],
                                       input=data).decode()
        docs[i] = text.split("\f")
    return docs


def norm(text):
    return " ".join(text.split()).replace("Sub- Committee", "Sub-Committee")


def one(pattern, text):
    matches = re.findall(pattern, text, re.M | re.S)
    require(len(matches) == 1, f"missing or ambiguous selector {pattern}")
    return matches[0]


def change(source, old, new):
    require(old and new and old != new and source.count(old) == 1, "wrong or stale patch")
    return source.replace(old, new, 1)


def receipt(label, before, patched, expected, review=False):
    if review:
        require(patched != expected and change(patched, " (4) ", " ") == expected,
                "review rule 67 discrepancy again")
    else:
        require(patched == expected, f"{label} disagrees with consolidation")
    return dict(target=label, status="review_numbering" if review else "matched",
                before_sha256=digest(before), patch_result_sha256=digest(patched),
                compilation_sha256=digest(expected), result_chars=len(patched))


def rules(docs):
    def instruction(i):
        return norm(re.sub(r"\[NSWGG-[^\n]+", "", "\n".join(docs[i])))
    amendment = instruction(4)
    revised = one(r"new rule 97 \(8\) should have read as follows: (.*?) This notice", instruction(5))
    proposed = {
        "22": one(r"Rule 22 Omit the rule. Insert instead: (.*?) \(2\) Rule 23", amendment),
        "23": one(r"Rule 23 Omit the rule. Insert instead: (.*?) \(3\) Rule 97", amendment),
        "97(8)": one(r"Rule 97\(8\) Omit the subrule. Insert instead: (.*)$", amendment),
        "116": one(r"Rule 116 Omit the current rule and replace with the following: (.*)$", instruction(2)),
        "67": one(r"Omit the rule. Insert instead: (.*)$", instruction(3)),
    }
    require(revised == proposed["97(8)"], "erratum differs in plain text")
    proposed["97(8)"] = revised
    # PDF page numbers in the historical edition and the consolidation, then boundary markers.
    for label, a, b, lo, hi in [
        ("22", 4, 5, "22", "23"), ("23", 4, 5, "23", "23A"),
        ("97(8)", 16, 19, "(8)", "(9)"), ("116", 19, 21, "116", "117"),
        ("67", 12, 13, "67", "68–70"),
    ]:
        old = docs[23][a-1]
        actual = docs[0][b-1]
        if label == "67":
            old = re.sub(r"^rule 67 .*", "", old, flags=re.M)
            actual = re.sub(r"^Published 30 June 2026.*", "", actual, flags=re.M) + docs[0][b]
        pattern = rf"^ *({re.escape(lo)}\s+.*?)^ *{re.escape(hi)}\s"
        before = one(pattern, old)
        expected = one(pattern, actual)
        patch = proposed[label]
        require(patch.startswith(lo + " "), "wrong replacement label")
        rebuilt = change(old, before, patch + "\n")
        out = norm(one(pattern, rebuilt))
        yield receipt(label, norm(before), out, norm(expected), review=label == "67")


def fix_price(text, target, old, new):
    # A global replacement would corrupt unrelated entries with the same price.
    return change(text, target + " " + old, target + " " + new)


def fees(docs):
    def schedule(i):
        return one(r"Omit the Schedule\. Insert instead: (Second Schedule .*?) \[NSWGG-",
                   norm(" ".join(docs[i])))
    prior, update = schedule(15), schedule(19)
    require(prior.startswith("Second Schedule Table of fees effective 1 July 2025 ") and
            update.startswith("Second Schedule Table of fees effective 1 July 2026 "), "wrong schedule")
    rebuilt = change(prior, prior, update)
    correction = norm(docs[20][0])
    before = one(r"read as follows: (.*?) These words", correction)
    after = one(r"should have read as follows: (.*?) This notice", correction)
    for old, new in zip(before.split(" - "), after.split(" - "), strict=True):
        rebuilt = change(rebuilt, old, new)
    second = norm(docs[21][0])
    old_fee = one(r"second occurring (\$\d+) in", second)
    target = one(r"aligning with the words “- (.*?)”", second)
    replacement = one(r"should have read (\$\d+)\.", second)
    final = fix_price(rebuilt, target, old_fee, replacement)
    actual = one(r"(Second Schedule Table of fees.*?) https://", norm(docs[13][12]))
    # Poppler places one right-column amount before the last line of its left-column label.
    first = after.split(" - ")[0]
    left, right = first.split(" issued ")
    actual = change(actual, left + " " + old_fee + " issued " + right, first + " " + old_fee)
    row = receipt("Second Schedule", prior, final, actual)
    require(final.count("$") == 8 and rebuilt != actual and update != actual, "fee correction lost")
    return dict(row, original_substitution_sha256=digest(update),
                first_erratum_sha256=digest(rebuilt), fee_entries=8)


def run(fetch=False):
    docs = load(fetch)
    return [*rules(docs), fees(docs)]


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--fetch", action="store_true")
    results = run(p.parse_args().fetch)
    require(results == json.loads(REPORT.read_bytes()), "receipt changed")
    print("5 units match. Rule 67 has an unresolved numbering difference.")
