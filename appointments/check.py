"""Replay pinned proclamation passages; dates are appointment events, not editions."""
from datetime import date
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlsplit
import argparse
import json
import re
import subprocess

HERE = Path(__file__).resolve().parent


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return sha256(data).hexdigest()


def normal(text):
    return " ".join(text.split())


def corrected(text, record):
    """Replay only the explicit OCR readings checked against the Gazette image."""
    compact = normal(text)
    for edit in record.get("ocr_edits", []):
        a, b = edit["span"]
        require(compact[a:b] == edit["ocr"] and compact.count(edit["ocr"]) == 1,
                "OCR edit span changed")
        require(record.get("image_observation", {}).get("checked_by") ==
                "AI visual inspection of original Gazette scan in Trove",
                "OCR correction lacks image observation")
        compact = compact[:a] + edit["image_reading"] + compact[b:]
    return compact


def crosswalk(record, heading):
    x = record.get("identity_crosswalk", {})
    p = urlsplit(x.get("url", ""))
    _, year, number = record["id"].split("-")
    require(x.get("retrieval") == "official_pdf_web_extraction" and
            p.scheme == "https" and p.hostname == "legislation.nsw.gov.au" and
            p.path == f"/view/pdf/asmade/act-{year}-{int(number)}" and
            not p.username and not p.password and not p.query and not p.fragment and
            p.port is None, "Act crosswalk authority or identity")
    text = x.get("text", "")
    require(digest(text.encode()) == x.get("text_sha256") and
            re.fullmatch(heading, normal(text), re.I) is not None,
            "Act crosswalk title or number")


def parse(text, record, *, allow_prepublication=False):
    """Accept one whole-Act section 2 proclamation with exact title/year/number."""
    p = urlsplit(record["url"])
    require(p.scheme == "https" and not p.username and not p.password and
            p.port is None and not p.query, "untrusted source authority")
    if record["retrieval"] == "downloaded_pdf":
        expected_path = f'/gazette/{record["published"][:4]}/{int(record["published"][5:7])}/{record["published"][:4]}-{record["gazette"]}.pdf'
        require(p.hostname == "gazette.nsw.gov.au" and p.path == expected_path,
                "untrusted Gazette authority or identity")
    elif record["retrieval"] == "trove_ocr_with_image_check":
        require(p.hostname == "trove.nla.gov.au" and
                p.path == "/newspaper/article/" + record["article"] and not p.fragment,
                "untrusted Trove authority or identity")
        observed = record.get("image_observation", {})
        require(set(observed.get("fields", [])) >=
                {"Act title", "Act year", "section 2", "appointed day"} and
                observed.get("checked_on") == "2026-12-14",
                "missing Gazette image observation")
    else:
        require(record["retrieval"] == "official_pdf_web_extraction" and
                p.hostname == "legislation.nsw.gov.au" and
                p.path == "/view/pdf/asmade/" + record["instrument"],
                "untrusted legislation authority or identity")
    kind, year, number = record["id"].split("-")
    title = record["title"]
    require(kind == "act" and title.endswith(" Act " + year), "target identity")
    compact = corrected(text, record)
    heading = re.escape(title) + r" No[.]? " + str(int(number)) + r"\b"
    if "identity_crosswalk" in record:
        crosswalk(record, heading)
        require(re.search(re.escape(title), compact, re.I) is not None, "Act heading identity")
    else:
        require(re.search(heading, compact, re.I) is not None, "Act heading identity")
    pattern = (r"in pursuance of section 2 of the " + re.escape(title) +
               r", do, by this my Proclamation, appoint (\d{1,2}(?:st|nd|rd|th)? [A-Z][a-z]+,? \d{4}) "
               r"as the day on which that Act commences\.")
    matches = list(re.finditer(pattern, compact))
    require(len(matches) == 1 and len(re.findall(r"\bappoint\b", compact)) == 1,
            "whole-Act appointment clause absent or ambiguous")
    from datetime import datetime
    day_text = re.sub(r"(\d)(?:st|nd|rd|th)\b",r"\1",matches[0][1]).replace(",", "")
    stamp = datetime.strptime(day_text, "%d %B %Y").date().isoformat()
    require(stamp == record["appointed"], "appointment date differs")
    published = date.fromisoformat(record["published"])
    require(allow_prepublication or published <= date.fromisoformat(stamp), "publication after appointment: legal adjustment required")
    printed_date = f'{published.day} {published.strftime("%B")} {published.year}'
    if record["retrieval"] == "trove_ocr_with_image_check":
        metadata = record["metadata"]
        require(text.startswith(metadata + "\n\n"), "Gazette metadata changed")
        m = re.fullmatch(r"([A-Za-z]{3} \d{1,2} [A-Za-z]{3} \d{4}) \[Issue No\.(\d+)(?: \(SPECIAL SUPPLEMENT\))?\]  Page (\d+)", metadata)
        require(m is not None and int(m[2]) == record["gazette"] and
                int(m[3]) == record["printed_page"] and
                datetime.strptime(m[1], "%a %d %b %Y").date() == published,
                "Gazette metadata identity")
    elif record["retrieval"] == "downloaded_pdf":
        require(printed_date in compact, "publication date absent")
        require("GOVERNMENT GAZETTE No. " + str(record["gazette"]) in compact and
                re.search(r"\b" + str(record["printed_page"]) + r"\b", compact),
                "Gazette page identity")
    else:
        require(printed_date in compact, "publication date absent")
        require(f'Gazette No. {record["gazette"]} of {printed_date}' in compact,
                "Gazette identity")
    a, b = record["clause_span"]
    require(compact[a:b] == matches[0][0] and
            digest(compact[a:b].encode()) == record["clause_sha256"], "clause span changed")
    return stamp


def resolve(records, texts, *, allow_prepublication=False):
    """Reject a conflicting receipt instead of selecting the first or latest date."""
    result = {}
    for record, text in zip(records, texts, strict=True):
        day = parse(text, record, allow_prepublication=allow_prepublication)
        previous = result.get(record["id"])
        require(previous is None or previous[0] == day, "conflicting appointment evidence")
        result[record["id"]] = (day, record["url"], record["notice"])
    return result


def load_receipts(folder=HERE):
    manifest = json.loads((folder/"receipts.json").read_bytes())
    records, texts = manifest["receipts"], []
    require(len({r["id"] for r in records}) == len(records), "duplicate receipt target")
    for r in records:
        raw = (folder/"text"/r["text_file"]).read_bytes()
        require(digest(raw) == r["text_sha256"], "receipt extraction changed")
        texts.append(raw.decode())
    return records, texts


def observed(folder=HERE):
    """Return appointed days as printed, including held prepublication notices."""
    records, texts = load_receipts(folder)
    return resolve(records, texts, allow_prepublication=True)


def checked(folder=HERE):
    """Return only dates at or after their independently observed publication."""
    records, texts = load_receipts(folder)
    all_facts = resolve(records, texts, allow_prepublication=True)
    return {r["id"]: all_facts[r["id"]] for r in records
            if date.fromisoformat(r["published"]) <= date.fromisoformat(all_facts[r["id"]][0])}


def bound(rows, keys):
    """Bind only the exact historical editions recorded with each receipt."""
    receipts = json.loads((HERE/"receipts.json").read_bytes())["receipts"]
    evidence = checked()
    result = {}
    for r in receipts:
        if r["id"] not in evidence:
            continue
        i = r["ordinal"]
        require(i < len(keys) and keys[i] == r["edition"] and
                keys[i].split("/")[-1] == r["id"] and rows[i][1] == "appointment",
                "cross-edition or unsupported appointment binding")
        day, url, _ = evidence[r["id"]]
        result[i] = [("appointment", day, "NSW_original_proclamation", url)]
    return result


def replay_pdf_cache(folder=HERE):
    count = 0
    for r in json.loads((folder/"receipts.json").read_bytes())["receipts"]:
        if r["retrieval"] != "downloaded_pdf":
            continue
        raw = (folder/".cache"/r["pdf_file"]).read_bytes()
        require(digest(raw) == r["pdf_sha256"], "original PDF changed")
        output = subprocess.check_output(["pdftotext", "-layout", "-f", str(r["pdf_page"]),
                 "-l", str(r["pdf_page"]), str(folder/".cache"/r["pdf_file"]), "-"])
        require(digest(output) == r["text_sha256"], "PDF extraction changed")
        count += 1
    return count


def replay_books(books):
    from whole.library import index, read_entry
    records = json.loads((HERE/"receipts.json").read_bytes())["receipts"]
    entries = {e["id"]: e for e in index(books)}
    with (books/"books.dat").open("rb") as stream:
        for r in records:
            e = entries[r["edition"]]
            body = read_entry(stream, e)
            require(digest(body.encode()) == r["archive_sha256"] and
                    e["title"] == r["title"] + " (NSW)", "archive edition changed")
            a, b = r["archive_clause_span"]
            require(body[a:b] == r["archive_clause"], "archive commencement clause changed")
    return len(records)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--books", type=Path)
    p.add_argument("--pdf-cache", action="store_true")
    p.add_argument("--lean", action="store_true")
    a = p.parse_args()
    facts = checked()
    all_facts = observed()
    result = {"checked_appointments": len(facts), "observed_appointments": len(all_facts),
              "held_appointments": {k: v[0] for k,v in all_facts.items() if k not in facts},
              "events": {k: v[0] for k, v in facts.items()},
              "compilation_dates_assigned": 0}
    if a.books:
        result["archive_editions_replayed"] = replay_books(a.books)
    if a.pdf_cache:
        result["complete_pdf_hashes_replayed"] = replay_pdf_cache()
    if a.lean:
        from starts.run import load, lean
        from events.bindings import evaluate
        data, rows, keys = load()
        observations = bound(rows, keys)
        payload, expected = [], []
        for i, items in observations.items():
            for obs in ([], items, items + items, items + [("appointment", "2100-01-01", "test", "test")]):
                day, _ = evaluate(rows[i], obs)
                expected.append(str(day.toordinal()) if day else "?")
                payload.append(" ".join([str(i), "-"] + [f"{i}:{t}:{date.fromisoformat(s).toordinal()}:-" for t,s,_,_ in obs]))
        raw = ("\n".join(payload) + "\n").encode()
        output = lean(data, raw)
        require(output.decode().splitlines() == expected, "Lean appointment replay differs")
        result.update(lean_queries=len(expected), queries_sha256=digest(raw), results_sha256=digest(output))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
