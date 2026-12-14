"""Fetch only the four fully hashed PDFs; stop on a changed or inaccessible source."""
import json
import urllib.request

from appointments.check import HERE,digest,require


def main():
    from appointments.check import observed
    from appointments.publications import checked
    observed()
    checked()
    records=[]
    for name in ("receipts.json","publication_receipts.json"):
        records.extend(r for r in json.loads((HERE/name).read_bytes())["receipts"] if "pdf_sha256" in r)
    (HERE/".cache").mkdir(exist_ok=True)
    for r in records:
        target=HERE/".cache"/r["pdf_file"]
        if target.exists():
            raw=target.read_bytes()
        else:
            with urllib.request.urlopen(r["url"].split("#")[0],timeout=30) as response:
                raw=response.read()
        require(raw.startswith(b"%PDF") and digest(raw)==r["pdf_sha256"],"PDF changed: "+r["id"])
        if not target.exists():
            with target.open("xb") as out:
                out.write(raw)
        print(r["id"],len(raw),r["pdf_sha256"])


if __name__=="__main__":
    main()
