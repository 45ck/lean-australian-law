"""Check the complete pinned NSW mirror and replay exact viewer text matches."""
import argparse
from collections import Counter
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import sys

from check import HERE, LABELS, TOTAL, need, page_rows, validate
from full import validate_slice

DIGEST = "fda8b78a38a3a9d819fb85aa9eeba6b043b0492f9d7b55e68cd51b9a440c7bb7"


def viewer(cache):
    known = {}
    proof = sha256()
    for offset in range(0, TOTAL, 100):
        raw = (cache / f"{offset:04d}.json").read_bytes()
        proof.update(sha256(raw).digest())
        for _, row in page_rows(json.loads(raw), offset):
            known[row["version_id"]] = sha256(row["text"].encode("utf-8")).hexdigest()
    receipt = json.loads((HERE / "report.json").read_bytes())
    need(proof.hexdigest() == receipt["page_commitment_sha256"], "viewer receipt changed")
    need(len(known) == TOTAL, "viewer count mismatch")
    return known


def assess(rows, known, expected_ids):
    seen, observed = set(), set()
    errors, markers, formats, kinds = Counter(), Counter(), Counter(), Counter()
    matching = mismatched = unknown = labelled = future = chars = missing_pdf_dates = 0
    for row in rows:
        key = row["version_id"]
        need(key not in seen and key in expected_ids, "duplicate or unlisted version")
        seen.add(key)
        try:
            version, _, kind, day = validate(row)
        except ValueError as exc:
            # Some PDFs have a dated locator but no document date. Keep that gap visible.
            if str(exc) != "date mismatch" or row["mime"] != "application/pdf" or row["date"] is not None:
                errors["invalid_metadata_or_empty_text"] += 1
                continue
            missing_pdf_dates += 1
            locator_date = key.split(":")[1].split("/")[0]
            version, _, kind, day = validate(dict(row, date=locator_date))
        observed.add(day.isoformat())
        formats[row["mime"]] += 1
        kinds[kind] += 1
        future += int(version != "asmade" and date.fromisoformat(version) > day)
        text = row["text"]
        chars += len(text)
        hits = LABELS.findall("\n" + text)
        markers.update(hits)
        labelled += bool(hits)
        if key not in known:
            unknown += 1
        elif known[key] == sha256(text.encode("utf-8")).hexdigest():
            matching += 1
        else:
            mismatched += 1
    need(seen == expected_ids and set(known) <= seen, "missing version")
    return {"rows": len(seen), "pdf_date_unknown_with_dated_locator": missing_pdf_dates,
            "strict_viewer_checks_passed": len(seen)-sum(errors.values())-missing_pdf_dates, "metadata_or_empty_text_failures": sum(errors.values()),
            "viewer_exact": matching, "viewer_different": mismatched, "mirror_only": unknown,
            "observed_from": min(observed, default=None), "observed_through": max(observed, default=None),
            "dated_after_observation": future, "characters": chars, "heading_candidates": markers,
            "documents_with_heading_candidates": labelled, "formats": formats, "prefixes": kinds}


def analyse(parquet, known):
    import duckdb
    validate_slice(parquet.read_bytes(), 0, 71994628, DIGEST)
    ids = {"nsw_legislation:" + s for f in ("versions.txt", "extra.txt")
           for s in (HERE / f).read_text(encoding="ascii").splitlines()}
    need(len(ids) == 2216 and len(known) == TOTAL, "inventory mismatch")
    with duckdb.connect(config={"threads": 1}) as db:
        result = db.execute("SELECT * FROM read_parquet(?)", [str(parquet)])
        cols = [field[0] for field in result.description]
        rows = (dict(zip(cols, item)) for item in iter(result.fetchone, None))
        return {"parquet_sha256": DIGEST, **assess(rows, known, ids)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parquet", type=Path)
    parser.add_argument("--cache", type=Path, default=HERE / ".cache")
    args = parser.parse_args()
    report = analyse(args.parquet, viewer(args.cache))
    print(json.dumps(report, indent=2, sort_keys=True))
    if (report["metadata_or_empty_text_failures"] or report["viewer_different"]
            or report["viewer_exact"] != TOTAL or report != json.loads((HERE / "texts.json").read_bytes())):
        sys.exit(1)
