"""Re-extract NSW PDFs and kernel-check their text separately from the legislation archive."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from whole.pack import HERE, require

ROOT = HERE.parent
REGISTER = ROOT / "register"
TAGS = ["bill-passed-heading", "bill-passed-listing", "bill-second-print", "board", "gazette"]


def digest(data):
    return sha256(data).hexdigest()


def bill_tag(stage, heading):
    if stage == "Passed by both Houses":
        return TAGS[0 if heading else 1]
    require(stage == "Second Print" and not heading, "inconsistent bill stage")
    return TAGS[2]


def entries(cache, metadata):
    pages = metadata["pages"]
    bills = metadata["recent"]
    require(set(pages) == {b["bill"] for b in bills}, "bill metadata mismatch")
    for bill in bills:
        key = bill["bill"]
        require(key.isdigit(), "bad bill number")
        info = pages[key]
        tag = bill_tag(bill["listing_stage"], info["passed_heading"])
        yield tag, "bill:" + key, cache / "bills" / (key + ".pdf"), bill | info
    for category, group in [("board", "board"), ("gazette", "gazettes")]:
        for item in metadata["agency"][group]:
            name = item["file"]
            require(Path(name).name == name and name.endswith(".pdf"), "invalid filename")
            yield category, category + ":" + name, cache / "board" / name, item


def frame(tag, key, raw, info):
    import fitz
    require(fitz.version[0] == "1.26.6", "requires PyMuPDF 1.26.6")
    require(len(raw) == info["bytes"] and digest(raw) == info["sha256"], "PDF drift " + key)
    with fitz.open(stream=raw, filetype="pdf") as doc:
        pages = [page.get_text() for page in doc]
    require(len(pages) == info["pages"], "page count " + key)
    if tag.startswith("bill-"):
        heading = "Passed by both Houses" in " ".join(pages[0].split())
        require(bill_tag(info["listing_stage"], heading) == tag, "heading drift " + key)
    data = "\f".join(pages).encode()
    require(data.strip() and digest(data) == info["extracted_sha256"], "text drift " + key)
    return f"{tag} {key} {info['sha256']} {len(data)}\n".encode("ascii") + data, len(data)


def run(cache):
    source = {k: (REGISTER / (k+".json")).read_bytes() for k in ("pages", "recent", "agency")}
    metadata = {k: json.loads(v) for k, v in source.items()}
    counts = Counter()
    seen = set()
    total = page_count = pdf_bytes = 0
    with TemporaryDirectory() as tmp:
        archive = Path(tmp) / "sources.bin"
        with archive.open("wb") as f:
            for tag, key, path, info in entries(cache, metadata):
                require(key not in seen, "duplicate source " + key)
                seen.add(key)
                counts[tag] += 1
                packet, n = frame(tag, key, path.read_bytes(), info)
                f.write(packet)
                total += n
                page_count += info["pages"]
                pdf_bytes += info["bytes"]
        expected = f"verified {len(seen)} #{[counts[t] for t in TAGS]} {total} wrong-type-rejected"
        subprocess.run(["lake", "build", "LexAustralis.Supplement"], cwd=ROOT, check=True)
        result = subprocess.run(["lake", "env", "lean", "--run", "NSWSources.lean", str(archive)],
                                capture_output=True, cwd=ROOT)
        require(result.returncode == 0 and expected in result.stderr.decode().splitlines(),
                "kernel receipt missing " + result.stderr.decode()[-500:])
        require(result.stdout == archive.read_bytes(), "archive round trip changed")
        return {"metadata_sha256": {k: digest(v) for k, v in source.items()},
                "definitions":len(seen), "by_stage_and_category":dict(counts),
                "pdf_bytes":pdf_bytes, "pages":page_count, "utf8_bytes":total,
                "framed_sha256":digest(result.stdout), "kernel_receipt":expected}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path, default=REGISTER / ".cache")
    p.add_argument("--record", action="store_true")
    a = p.parse_args()
    output = json.dumps(run(a.cache), sort_keys=True, indent=2) + "\n"
    receipt = HERE / "supplement.json"
    if a.record:
        receipt.write_text(output)
    require(receipt.read_text() == output, "source receipt changed")
    print(output, end="")
