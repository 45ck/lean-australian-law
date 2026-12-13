"""Reconcile Parliament instrument references. This measures discovery, not force."""
from collections import Counter
from datetime import datetime
from hashlib import sha256
from html import unescape
import argparse
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import parse_qs, urlsplit

HERE = Path(__file__).resolve().parent
BASE = "https://www.parliament.nsw.gov.au"
INDEX = BASE + "/parliamentary-business/disallowable-instruments?f.Year%7CyearsFilterKey="
COHORTS = ("2023", "2024", "2025", "2026", "Not%20yet%20tabled")
HEAD = "row\ttarget\tLA\tLA_status\tLC\tLC_status"
NOTICE = "Notice of disallowance must be given by"
STATUS = {"To be tabled":"T", "Disallowed":"D", "Disallowance period expired":"E",
          "Notice of disallowance given":"G", NOTICE:"N"}
SL = r"https://legislation\.nsw\.gov\.au/view/pdf/asmade/sl-(\d{4})-(\d+)"
G1 = r"https://gazette\.nsw\.gov\.au/gazette/(\d{4})/(\d+)/\1-\2_(\d+)-gazette\.pdf"
G2 = r"https://gazette\.legislation\.nsw\.gov\.au/so/download\.w3p\?id=Gazette_(\d{4})_\1-(\d+)\.pdf"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(raw):
    return sha256(raw).hexdigest()


def text(value):
    return " ".join(unescape(value).split())


def get(folder, name, url, fetch):
    p = folder/name
    if fetch and not p.exists():
        folder.mkdir(exist_ok=True, parents=True)
        data = subprocess.check_output(["curl","-fsSL","--max-time","50","--proto","=https",url])
        with p.open("xb") as out:
            out.write(data)
    return p.read_bytes()


def target(link):
    if m := re.fullmatch(SL,link):
        return f"sl-{m[1]}-{int(m[2]):04d}"
    if m := re.fullmatch(G1,link):
        return f"gazette-{m[1]}-{m[3]}"
    if m := re.fullmatch(G2,link):
        return f"gazette-{m[1]}-{m[2]}"
    if urlsplit(link).netloc in ("www.nsw.gov.au","content.legislation.vic.gov.au"):
        return "external"
    return "unresolved"


def day(value):
    d = datetime.strptime(value,"%a %d %B %Y")
    require(value == d.strftime("%a %d %B %Y"), "inconsistent calendar day")
    return d.date().isoformat()


def status(label):
    if label in STATUS:
        return STATUS[label]
    require(label.startswith(NOTICE+" "), "unrecognised status")
    return "N"+day(label[len(NOTICE)+1:])


def page(raw, cohort, rank):
    src = raw.decode()
    total = int(re.search(r'listing__count" role="status"><strong>(\d+)',src)[1])
    rows = []
    for href, body in re.findall(r'class="pims-generic-card [^"]*" href="([^"]+)"(.*?)</a>',src,re.S):
        params = parse_qs(urlsplit(unescape(href)).query)
        uid = re.fullmatch(r'https://ponsw/DisallowableInstruments/([a-f0-9]{32})',params['index_url'][0])
        require(uid and int(params['rank'][0]) == rank+len(rows), "card identity or rank")
        label = text(re.search(r'<h2[^>]*>(.*?)</h2>',body,re.S)[1])
        fields = [(k,text(v)) for k,v in re.findall(r'<dt>(.*?):</dt><dd>(.*?)</dd>',body,re.S)]
        expected = ["LA tabled date","LA status","LC tabled date","LC status"]
        if cohort == COHORTS[-1]:
            require(fields == [("LC status","To be tabled")],"unexpected pending fields")
            obs = ["-","-","-","T"]
        else:
            require([k for k,v in fields] == expected,"unexpected Houses")
            obs = [day(v) if i%2==0 else status(v) for i,(k,v) in enumerate(fields)]
            require(obs[0][:4] == obs[2][:4] == cohort, "different years")
        link = params['url'][0]
        rows.append(([uid[1],target(link),*obs],label,link))
    links = re.findall(r'hx-get="([^"]*start_rank=[^"]*)"',src)
    require(len(links)<=1, "ambiguous pagination")
    return total, rows, unescape(links[0]) if links else ""


def collect(read):
    records = []
    fingerprints = {}
    for cohort in COHORTS:
        batch, url, count = [], INDEX+cohort, None
        while url:
            rank = len(batch)+1
            name = f"d{cohort}-{rank}"
            raw = read(name,url)
            fingerprints[name] = digest(raw)
            n, block, link = page(raw,cohort,rank)
            if count is None:
                count = n
            require(n==count and block and len(batch)+len(block)<=count,"changed page")
            batch.extend(block)
            if not link:
                break
            require(link.startswith("/_design/rest-assets/funnelback/listing-pages-fb-default-f.yearyears?") and
                    parse_qs(urlsplit(link).query)["start_rank"] == [str(len(batch)+1)], "invalid next page")
            url = BASE+link
        require(len(batch)==count, "truncated cohort")
        records.extend(batch)
    return records, fingerprints


def report(rows):
    require(len({r[0] for r in rows}) == len(rows),"duplicate parliamentary ID")
    for uid,key,a,sa,b,sb in rows:
        require(re.fullmatch("[a-f0-9]{32}",uid),"malformed ID")
        require(re.fullmatch(r"sl-\d{4}-\d{4}|gazette-\d{4}-\d+|external|unresolved",key),"bad target")
        require((a,sa,b,sb)==("-","-","-","T") or
                (a[:4]==b[:4] and a[:4] in COHORTS and sa!="-" and sb!="-"), "bad cohort")
    s = Counter(r[1] for r in rows if r[1].startswith("sl-"))
    reg = HERE.parent/"register"
    h = {k.split("/")[1] for f in ["versions.txt","extra.txt"]
         for k in (HERE.parent/"inventory"/f).read_text().splitlines()}
    t = set((reg/"ids.txt").read_text().splitlines())
    p = {k.split("\t")[0] for k in (reg/"assents.tsv").read_text().splitlines()[1:]}
    old = h|t|p
    return dict(rows=len(rows), cohorts=dict(Counter(r[2][:4] for r in rows)),
                target_groups=dict(Counter(r[1].split("-")[0] for r in rows)),
                as_made_ids=len(s), duplicate_targets={k:v for k,v in s.items() if v>1},
                overlap_archive=len(h & s.keys()), overlap_menu=len(t & s.keys()),
                added=len(s.keys()-old), discovery_union=len(old|s.keys()),
                chamber_disallowed_labels=sum(r[3:6:2].count("D") for r in rows),
                disallowed_rows=[r[1] for r in rows if "D" in r[3:6:2]],
                undated_notices=sum(r[3:6:2].count("N") for r in rows),
                dated_with_pending=[r[1] for r in rows if r[2]!="-" and "T" in r[3:6:2]])


def run(args):
    path, lock = HERE/"instruments.tsv", HERE/"instruments.json"
    if args.cache:
        records, hashes = collect(lambda f,u:get(args.cache,f,u,args.fetch))
        rows = [r for r,_,_ in records]
        data = (HEAD+"\n"+"".join("\t".join(r)+"\n" for r in rows)).encode()
        details = json.dumps(records,separators=(",",":"),ensure_ascii=False).encode()
        pin = dict(pages=hashes, row_sha256=digest(data), details_sha256=digest(details), results=report(rows))
        if args.record:
            path.write_bytes(data)
            lock.write_text(json.dumps(pin,sort_keys=True,indent=2)+"\n")
        old = json.loads(lock.read_bytes())
        if pin["pages"] != old["pages"]:
            print("Source HTML changed. Comparing all decoded data.")
        require(pin["details_sha256"] == old["details_sha256"], "titles or links changed")
        require(path.read_bytes()==data,"ledger mismatch")
        if args.detail:
            for r,title,link in records:
                if args.detail in ("all",r[0],r[1]):
                    print(json.dumps([r,title,link],ensure_ascii=False))
            return
    data = path.read_bytes()
    pin = json.loads(lock.read_bytes())
    require(digest(data)==pin["row_sha256"],"ledger changed")
    head, *lines = data.decode().splitlines()
    require(head==HEAD,"wrong header")
    result = report([x.split("\t") for x in lines])
    require(result==pin["results"],"discovery comparison changed")
    print(json.dumps(result,sort_keys=True))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache",type=Path)
    p.add_argument("--fetch",action="store_true")
    p.add_argument("--record",action="store_true")
    p.add_argument("--detail")
    args = p.parse_args()
    require(args.cache or not (args.record or args.fetch or args.detail),"set --cache")
    run(args)
