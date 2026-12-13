"""Check Parliament's full assented bill list and recover selected assent observations."""
import argparse
from collections import Counter
from datetime import date, datetime
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import parse_qs, urlsplit

from register.reconcile import history, require, PARL

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
LIST = (PARL + "/_design/rest-assets/funnelback/listing-pages-fb?collection=pon1~sp-bills"
        "&num_ranks=500&profile=bills-assented&start_rank={}&userkeys=5")
BILL = PARL + "/parliamentary-business/bills/bill-details?billId="
PAGE = 500
CHUNK = 2000
PIN = HERE/"receipt.json"
SCAN = ("https://files.parliament.nsw.gov.au/fileapi/ParlFiles/GetArtifact?"
        "serverRelativeUrl=%2Fhistoricbills%2Ffiles%2F17897%2FVarious%20Versions%202.pdf")
TTI = "act-1992-tti"
PRIVATE = {"bill":"17897", "key":TTI, "listing":"1993-12-08", "printed":"1992-12-08",
           "source":SCAN+"#page=3", "sha256":"f351a8900b1fc76838cc75ab95592ae7ae09a9557d696439a6a4cefde27e66c2"}


TERM = "act-1991-070"
SECOND = SCAN.replace("17897","17361").replace("Versions%202.pdf","Versions%201.pdf")
CONSTITUTION = {"bill":"17361", "key":TERM, "listing":"1992-05-18", "printed":"1991-12-17",
                "source":SECOND+"#page=37", "sha256":"9004866a51369bcdb3bbb4dde251ce239f88a04f086fe95ac99790a6cc5240ee"}


def digest(data):
    return sha256(data).hexdigest()


def read_day(s):
    if s == "Assented":
        return "-"
    form = "Assented on %a %d %B %Y"
    stamp = datetime.strptime(s, form)
    require(stamp.strftime(form) == s, "weekday or format")
    return stamp.date().isoformat()


def parse(raw, first):
    src = raw.decode()
    total = int(re.search(r'listing__count" role="status"><strong>([0-9,]+)',src)[1].replace(",",""))
    cards = re.findall(r'class="pims-generic-card [^"]*" href="([^"]+)"(.*?)</a>',src,re.S)
    require(len(cards) == min(PAGE,total-first+1) and cards, "truncated or oversized page")
    rows, labels = [], []
    for rank,(href,body) in enumerate(cards, first):
        query = parse_qs(urlsplit(unescape(href)).query)
        target = urlsplit(query["url"][0])
        bill = parse_qs(target.query)["billId"][0]
        require(target.netloc == "www.parliament.nsw.gov.au" and target.path.endswith("/bills/bill-details")
                and bill.isdecimal() and query["index_url"] == ["https://ponsw/bill/"+bill]
                and query["rank"] == [str(rank)] and query["profile"] == ["bills-assented"], "identity or rank")
        category = re.search(r'class="pims-generic-card__type">([^<]+)',body)[1]
        title = " ".join(unescape(re.search(r'<h2[^>]*>(.*?)</h2>',body,re.S)[1]).split())
        require(category in ("Government","Private") and title, "category or title")
        parts = [(k," ".join(v.split())) for k,v in re.findall(r'<dt>(.*?):</dt><dd>(.*?)</dd>',body,re.S)]
        require([k for k,v in parts] in (["Origin","Status"],["Origin","Status","Act number"]), "fields")
        key = "-"
        if len(parts)==3:
            m = re.fullmatch(r"([1-9][0-9]{0,2}) of ([0-9]{4})",parts[2][1])
            require(m, "unexpected Act number")
            key = f"act-{m[2]}-{int(m[1]):03d}"
        if bill == PRIVATE["bill"]:
            require(title == "Tamworth Tourist Information Centre Bill 1992", "private title")
        if bill == CONSTITUTION["bill"]:
            require(title == "Constitution (Fixed Term Parliaments) Special Provisions Bill 1991", "Act title")
        rows.append((bill,category[0],key,read_day(parts[1][1])))
        labels.append(title)
    links = re.findall(r'hx-get="([^"]*start_rank=[^"]*)"',src)
    nxt = first+len(cards)
    expected = [LIST.format(nxt).removeprefix(PARL)] if nxt <= total else []
    require([unescape(x) for x in links]==expected, "pagination")
    return total,rows,labels


def read(folder, name, url, fetch):
    path = folder/name
    if fetch and not path.exists():
        folder.mkdir(parents=True,exist_ok=True)
        raw = subprocess.check_output(["curl","-fsSL","--proto","=https","--retry","2","--max-time","90",url])
        with path.open("xb") as f:
            f.write(raw)
    return path.read_bytes()


def collect(folder, fetch=False):
    rows, pages, titles = [], {}, []
    total = None
    while total is None or len(rows) < total:
        first = len(rows)+1
        raw = read(folder, "page"+str(first), LIST.format(first), fetch)
        n, entries, names = parse(raw,first)
        require(total is None or n==total, "inconsistent total")
        total = n
        rows.extend(entries)
        titles.extend(names)
        pages[str(first)] = digest(raw)
    scan = read(folder,"tti.pdf",SCAN,fetch)
    require(digest(scan)==PRIVATE["sha256"],"private Act scan changed")
    cmd = ["pdftotext","-layout","-","-"]
    text = subprocess.check_output(cmd,input=scan).decode().split("\f")
    require("TAMWORTH TOURIST INFORMATION CENTRE ACT 1992" in text[2] and
            "[Assented to 8 December 1992]" in " ".join(text[2].split()) and
            "This Act commences on the date of assent." in " ".join(text[3].split()), "printed assent or rule")
    scan = read(folder,"const.pdf",SECOND,fetch)
    require(digest(scan)==CONSTITUTION["sha256"],"fixed term Act scan changed")
    text = subprocess.check_output(cmd,input=scan).decode().split("\f")
    require("CONSTITUTION (FIXED TERM PARLIAMENTS) SPECIAL PROVISIONS ACT 1991 No. 70"
            in " ".join(text[36].split()) and "[Assented to 17 December 1991]" in " ".join(text[36].split())
            and "This Act commences on the date of assent." in " ".join(text[37].split()), "printed assent or rule")
    return rows, pages, digest("\n".join(titles).encode())


def select(rows):
    # A second claim on a number defeats uniqueness even when the second row has no date.
    counts = Counter(k for b,c,k,d in rows if k!="-")
    return {k:(d,BILL+b) for b,c,k,d in rows if k!="-" and counts[k]==1 and d!="-" and k[4:8]==d[:4]}


def admissions(rows):
    result = select(rows)
    require((PRIVATE["bill"],"P","-",PRIVATE["listing"]) in rows, "private listing changed")
    require((CONSTITUTION["bill"],"G",TERM,CONSTITUTION["listing"]) in rows and
            sum(k==TERM for b,c,k,d in rows)==1, "fixed term listing changed")
    result[TTI] = PRIVATE["printed"], PRIVATE["source"]
    result[TERM] = CONSTITUTION["printed"], CONSTITUTION["source"]
    return result


def report(rows):
    require(len(rows)==len(set(b for b,c,k,d in rows)), "duplicate bill ID")
    for b,c,k,d in rows:
        require(b.isdecimal() and c in ("P","G") and (k=="-" or re.fullmatch(r"act-\d{4}-\d{3}",k))
                and (d=="-" or date.fromisoformat(d).isoformat()==d), "invalid ledger")
    counts = Counter(k for b,c,k,d in rows if k!="-")
    single = {k for k,n in counts.items() if n==1}
    dated = admissions(rows)
    archive = history()
    twin = set((ROOT/"register/ids.txt").read_text().splitlines())
    recent = [r.split("\t") for r in (ROOT/"register/assents.tsv").read_text().splitlines()[1:]]
    require(all(dated.get(k)==(d,BILL+b) for k,d,b in recent), "recent assent mismatch")
    tabled = {r.split("\t")[1] for r in (ROOT/"statewide/instruments.tsv").read_text().splitlines()[1:]}
    old = archive | twin | {k for k,d,b in recent} | {k for k in tabled if k.startswith("sl-")}
    return dict(records=len(rows), bill_types=dict(Counter(c for _,c,_,_ in rows)),
                no_number=sum(k=="-" for b,c,k,d in rows), no_day=sum(d=="-" for b,c,k,d in rows),
                year_differences=sum(d!="-" and k!="-" and k[4:8]!=d[:4] for b,c,k,d in rows),
                distinct_number_pairs=len(counts), repeated_pairs=len(counts)-len(single),
                unique_pairs=len(single), sourced_assents=len(dated), dated_archive=len(archive & dated.keys()),
                dated_menu=len(twin & dated.keys()), recent_agreements=len(recent), prior_union=len(old),
                new_unique_pairs=len(single-old), discovery_union=len(single|old),
                new_dated_ids=len(dated.keys()-old), dated_discovery_union=len(dated.keys()|old))


def chunks(rows):
    return {f"bills{i//CHUNK}.tsv":"".join("\t".join(r)+"\n" for r in rows[i:i+CHUNK]).encode()
            for i in range(0,len(rows),CHUNK)}


def checked():
    receipt = json.loads(PIN.read_bytes())
    rows = []
    for name,sha in sorted(receipt["ledgers"].items(),key=lambda kv:int(kv[0][5:-4])):
        data = (HERE/name).read_bytes()
        require(digest(data)==sha,"ledger changed")
        rows.extend(tuple(line.split("\t")) for line in data.decode().splitlines())
    require(receipt["private"]==PRIVATE and receipt["constitution"]==CONSTITUTION and receipt["report"]==report(rows),"coverage changed")
    return rows


def verified():
    return {k:d for k,(d,url) in admissions(checked()).items()}


def links():
    return {k:url for k,(d,url) in admissions(checked()).items()}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache",type=Path)
    p.add_argument("--fetch",action="store_true")
    p.add_argument("--record",action="store_true")
    p.add_argument("--id")
    a = p.parse_args()
    require(a.cache or not (a.record or a.fetch), "specify source cache")
    if a.cache:
        rows,pages,titles = collect(a.cache,a.fetch)
        files = chunks(rows)
        receipt = dict(pages=pages,titles_sha256=titles,private=PRIVATE,constitution=CONSTITUTION,
                       ledgers={n:digest(b) for n,b in files.items()},report=report(rows))
        if a.record:
            for name,data in files.items():
                (HERE/name).write_bytes(data)
            PIN.write_text(json.dumps(receipt,indent=2,sort_keys=True)+"\n")
        prior = json.loads(PIN.read_bytes())
        if receipt.pop("pages")!=prior.pop("pages"):
            print("Raw HTML changed. Checking extracted fields and titles.")
        require(receipt==prior, "source observations changed")
    valid = checked()
    if a.id:
        found = admissions(valid).get(a.id)
        print(json.dumps(dict(id=a.id, assent=found[0] if found else None, url=found[1] if found else None,
                              status="unassessed"),indent=2))
    else:
        print(json.dumps(report(valid),sort_keys=True))
