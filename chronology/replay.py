"""Reconcile NSW Board amendments against five snapshots. The report records disagreements."""
import argparse
from collections import Counter
from difflib import SequenceMatcher
import json
import re

from .data import HERE, VERSIONS, load, hash_text, dates_and_pages, need, compare_notices, snapshots
from .amendments import january, july, october, parts, span, once, amount_list


def words(s):
    return "".join(s.split())


def check67(gazetted, compiled):
    need(gazetted.startswith("67 ") and gazetted.count(" (4) ")==1,"missing fourth paragraph")
    without = once(gazetted," (4) "," ")
    need(without == compiled,"difference beyond the label")
    return {"gazetted":hash_text(gazetted),"compiled":hash_text(compiled),
            "label":4, "body_equal_after_label_removal":True}


def variant(expected,actual):
    if expected == actual:
        return "match"
    if words(expected)==words(actual):
        return "spacing"
    if expected+"."==actual:
        return "final_point"
    return "review"


def patch_report(proposed, snapshot):
    rows = {}
    for name,value in proposed.items():
        page,observed = snapshot[name]
        rows[name] = [page,variant(value,observed),hash_text(value),hash_text(observed)]
    return rows


def compare_amounts(predicted,recorded):
    ops = SequenceMatcher(None,predicted,recorded,autojunk=False).get_opcodes()
    return [{"expected_at":a+1,"expected":predicted[a:b],"seen_at":c+1,"seen":recorded[c:d]}
            for op,a,b,c,d in ops if op!="equal"]


def fees(ss,docs,t):
    day,pages,extra = dates_and_pages(docs["2025-305"],("2025","305","1"))
    need("commences on 25 July 2025" in extra and day=="2025-07-25","second fees notice")
    before = span(extra,"Omit the Schedule. Insert instead:")
    anchor = span(t[9],"after the row “","” Application")
    addition = span(t[9],anchor+"”")
    # Reattach the value in the right hand column before the row insertion.
    after = once(before,anchor,anchor+" "+addition)
    tables = {"jul":span(t[35],"Omit the Schedule. Insert instead:"),
              "jan":after, 0:span(t[10],"Omit the Schedule. Insert instead:")}
    changes = {}
    for k,expected in tables.items():
        predicted,observed = amount_list(expected),amount_list(ss[k]["SchThird"][1])
        changes[VERSIONS[k]] = {"predicted":len(predicted),"observed":len(observed),
                                "edits":compare_amounts(predicted,observed)}
    return {"extra_notice":{"id":"NSWGG-2025-305-1","day":day,"pages":pages,"sha256":hash_text(extra)},
            "series":changes,"october_2026":october(t)}


def timeline(ss):
    out = {}
    previous = {}
    for k,rows in ss.items():
        need(set(previous)<=set(rows), "unexpected missing unit")
        out[VERSIONS[k]] = {}
        for name,(page,text) in rows.items():
            if name not in previous:
                state = "added" if previous else "base"
            else:
                state = variant(previous[name][1],text)
            out[VERSIONS[k]][name]=[page,state,hash_text(text)]
        previous = rows
    return out


def targets(t):
    statements={k:span(t[25],"Insert instead: "+k+" (1) ",end) for k,end in
                [("59","(2) Rule 60"),("60","(3) Rule 61"),("61","(4) Rule 97")]}
    for k in statements:
        statements[k]=k+" (1) "+statements[k]
    statements["23A"]=span(t[26],"Insert the following rule:")
    statements["66A"]=span(t[24],"Insert after Rule 66 the following:","(2) Rule 67")
    statements["67"]=span(t[24],"including Note:")
    return statements


def run(docs):
    notices = compare_notices(docs)
    series = snapshots(docs)
    order=list(series[0])
    for key,rows in series.items():
        expected=[k for k in order if not ((key in (22,23) and k=="23B") or (key==22 and k=="66A"))]
        need(list(rows)==expected and len(order)==103, f"rule sequence {key}")
    t = parts(docs)
    july_edits = july(series[23],t)
    jan_edits = january(series["jul"],t)
    # Substitution of 97(8) in January and its June typographical correction.
    revised = span(t[5],"should have read as follows:", "This notice")
    need(revised == span(t[4],"Omit the subrule. Insert instead:"),"97(8) correction")
    need(revised in series[0]["97"][1], "97(8) does not match")
    targets24 = targets(t)
    sections = {k:series[23][k] for k in targets24}
    for k in ("59","60"):
        n,text = sections[k]
        sections[k]=(n,text.split(" (2) ")[0])
    n,text = sections["67"]
    sections["67"]=(n,"(3) "+span(text,"(omitted) (3) "))
    trials = {"2024-08-08":patch_report(targets24,sections),
              "2025-07-01":patch_report(july_edits,series["jul"]),
              "2026-01-30":patch_report(jan_edits,series["jan"])}
    check67(jan_edits["67"],series["jan"]["67"][1])
    r67 = check67(jan_edits["67"],series[0]["67"][1])
    need(series["jul"]["67"][1].endswith(".") and
         july_edits["67"]+"."==series["jul"]["67"][1],"earlier r 67 chain")
    need(" (4) " in july_edits["67"], "earlier label")
    # The erratum itself refers to NSWGG-2026-11-2 but specifies the Tenth Amendment on pp 8-9.
    need("[NSWGG-2026-11-2] page 8 and 9" in t[8] and notices[7]["pages"]==[8,9]
         and notices[7]["notice"]=="NSWGG-2026-11-4","erratum pin changed")
    matrix = timeline(series)
    return {"documents":len(docs),"paired_notices":notices,
            "snapshot_counts":{d:dict(Counter(r[1] for r in records.values())) for d,records in matrix.items()},
            "trial_counts":dict(Counter(r[1] for block in trials.values() for r in block.values())),
            "trials":trials,"rule67":r67,"fees":fees(series,docs,t)}, matrix


def encode(d):
    return json.dumps(d,ensure_ascii=False,indent=2,sort_keys=True)+"\n"


def main():
    opts = argparse.ArgumentParser(description=__doc__)
    opts.add_argument("--fetch",action="store_true")
    opts.add_argument("--record",action="store_true")
    opts.add_argument("--rule")
    args=opts.parse_args()
    report,matrix=run(load(args.fetch))
    table="edition\tunit\tpage\tcomparison\tsha256\n"+"".join(
        f"{d}\t{k}\t{page}\t{state}\t{digest}\n" for d,rows in matrix.items()
        for k,(page,state,digest) in rows.items())
    for name,body in [("history.tsv",table),("report.json",encode(report))]:
        path=HERE/name
        if args.record:
            path.write_text(body,encoding="utf-8")
        need(path.read_text(encoding="utf-8")==body,"changed "+name)
    if args.rule:
        need(args.rule in matrix[VERSIONS[0]],"unknown unit")
        for day,rows in matrix.items():
            print(day,args.rule,rows.get(args.rule,"absent"))
    print(report["documents"],"documents",len(report["paired_notices"]),"paired notices",
          sum(len(r) for r in matrix.values()),"unit observations",report["trial_counts"])


if __name__=="__main__":
    main()
