"""Replay the NSW admission rules index and the NSW Resources gazettals register."""
import argparse
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import urljoin

from reconcile import HERE, require

BOARD = "https://lpab.nsw.gov.au/publications-resources/legislation-and-rules.html"
RES = "https://www.resources.nsw.gov.au/resources-regulator/safety/advice-and-resources/gazettals/current-and-force"
GAZ = "https://gazette.nsw.gov.au/gazette/"
LOCK = HERE / "agency.json"


def strip_html(markup):
    return " ".join(unescape(re.sub(r"<[^>]*>", "", markup)).split())


def board(markup):
    docs = {}
    for url, label in re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', markup, re.S):
        url = urljoin(BOARD, url)
        if (url.startswith("https://lpab.nsw.gov.au/") and "/documents/rules/" in url
                and url.lower().endswith(".pdf")):
            docs[url] = strip_html(label)
    require(docs, "no Board rules")
    return [{"file": f"{i}.pdf", "url": url, "label": label}
            for i, (url, label) in enumerate(docs.items())]


def register(markup):
    rows = []
    for body in re.findall(r"<tr[^>]*>(.*?)</tr>", markup, re.S):
        if ".pdf" not in body:
            continue
        cells = re.findall(r"<td[^>]*>(.*?)</td>", body, re.S)
        require(len(cells) == 5, "unexpected gazettal record")
        link = re.search(r'href="([^"]+)"', cells[0])
        require(link and link[1].startswith(GAZ), "unexpected gazette source")
        rows.append({"url": link[1], "listing": strip_html(cells[0]), "locator": strip_html(cells[1]),
                     "basis": strip_html(cells[2]), "type": strip_html(cells[4]),
                     "title_sha256": sha256(strip_html(cells[3]).encode()).hexdigest()})
    require(rows, "empty resources register")
    return rows


def pdf_urls(items):
    urls = dict.fromkeys(row["url"].split("#")[0] for row in items if re.search(r"/202[56]/", row["url"]))
    return [{"file":f"g{i}.pdf", "url":u} for i, u in enumerate(urls)]


def inspect(directory, pdfs):
    import fitz
    require(fitz.version[0] == "1.26.6", "requires PyMuPDF 1.26.6")
    records = []
    for item in pdfs:
        path = directory/item["file"]
        with fitz.open(path) as doc:
            pages = [page.get_text() for page in doc]
        records.append(dict(item, bytes=path.stat().st_size, sha256=sha256(path.read_bytes()).hexdigest(),
                            pages=len(pages), blank_pages=sum(not x.strip() for x in pages),
                            extracted_sha256=sha256("\f".join(pages).encode()).hexdigest()))
    return records


def indexes(directory):
    rules = board((directory/"lpab").read_text())
    entries = register((directory/"res").read_text())
    return {"index_urls": [BOARD, RES], "board": rules, "resources": entries, "gazettes": pdf_urls(entries)}


def capture(directory):
    data = indexes(directory)
    data["index_bytes_sha256"] = {k: sha256((directory/k).read_bytes()).hexdigest() for k in ["lpab","res"]}
    data["board"] = inspect(directory/"board",data["board"])
    data["gazettes"] = inspect(directory/"board",data["gazettes"])
    return data


def download(directory):
    def fetch(name, url):
        path = directory/name
        if path.exists():
            return
        data = subprocess.check_output(["curl", "-fsSL", "--max-time", "90", url])
        with path.open("xb") as stream:
            stream.write(data)
    (directory/"board").mkdir(exist_ok=True, parents=True)
    fetch("lpab", BOARD)
    fetch("res", RES)
    data = indexes(directory)
    pinned = json.loads(LOCK.read_bytes())
    for name in ("board", "gazettes"):
        require([item["url"] for item in data[name]] == [item["url"] for item in pinned[name]],
                "index changed, review the current entries")
        for item in data[name]:
            fetch("board/"+item["file"], item["url"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path)
    p.add_argument("--fetch", action="store_true")
    args = p.parse_args()
    if args.fetch:
        download(args.directory)
    result = capture(args.directory)
    expected = json.loads(LOCK.read_bytes())
    if result.pop("index_bytes_sha256") != expected.pop("index_bytes_sha256"):
        print("Index page bytes changed. Checking parsed fields against the snapshot.")
    require(result == expected, "agency register or PDF drift")
    print(len(result["board"]), "Board PDFs,", len(result["resources"]), "resources records,",
          len(result["gazettes"]), "recent Gazette PDFs matched")
