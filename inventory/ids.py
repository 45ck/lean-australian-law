"""Check the published OALC NSW identifier list against the local cached pages."""
from hashlib import sha256
import json
import re

from check import HERE, TOTAL, need


def compact(cache):
    ids = []
    receipt = sha256()
    # A separate byte-level check on the locked page layout. No legislative text is exported.
    pattern = re.compile(rb'"version_id":"nsw_legislation:([0-9a-zA-Z./-]+)"')
    for offset in range(0, TOTAL, 100):
        page = (cache / f"{offset:04d}.json").read_bytes()
        receipt.update(sha256(page).digest())
        found = pattern.findall(page)
        need(len(found) == min(100, TOTAL-offset), "incomplete identifier list")
        ids.extend(found)
    need(len(set(ids)) == TOTAL, "duplicate version")
    return b"".join(key+b"\n" for key in sorted(ids)), receipt.hexdigest()


if __name__ == "__main__":
    result, digest = compact(HERE / ".cache")
    want = json.loads((HERE / "report.json").read_bytes())["page_commitment_sha256"]
    need(digest == want, "changed pages")
    need(result == (HERE / "versions.txt").read_bytes(), "identifier drift")
    print(f"{TOTAL} version identifiers verified")
